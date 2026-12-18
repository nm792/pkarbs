"""Nautilus strategies for the mentions + MECE PAPER node (decision logic in mm_core). Both record each own book on change (top 5 levels) through `recorder`.
Orders: marketable limit BUY, IOC. Nautilus matches against the live own-token book (L2), applies 250 ms insert latency and PolymarketFeeModel."""
import json
from decimal import Decimal
from nautilus_trader.config import StrategyConfig
from nautilus_trader.model.enums import OrderSide, TimeInForce
from nautilus_trader.model.identifiers import InstrumentId
from nautilus_trader.trading.strategy import Strategy
import mm_core as M
import mm_matched as MX

RECORDER = [None]       # set by the runner: callable(token_id_str, ts_ns, bids, asks)
DAY_SPENT = {}          # shared $ FILLED per UTC day across all mentions strategies (one process); counted from Nautilus fills, not submissions


def _levels(book, side, n=5):
    lv = book.asks() if side == 'a' else book.bids()
    return [(float(x.price), float(x.size())) for x in lv[:n]]


class MentionsConfig(StrategyConfig, frozen=True):
    event_json: str        # {id, slug, t0, T, markets: [{cond, label, q, yes_id, no_id}]}
    timer_s: int = 5
    event_gate: bool = False    # I-57 fix: buy only before the event start (mm_event_time); default False = registered behaviour
    fair_mode: str = 'frozen'   # 'frozen' = the registered rule (live default); 'time_left' = DRAFT FIX for window markets, needs Nick's yes


class MentionsStrategy(Strategy):
    def __init__(self, config):
        super().__init__(config)
        self.ev = json.loads(config.event_json)
        self.slots = [tuple(s) for s in M.slots(self.ev['t0'], self.ev['T'])]
        self.done = set()
        self.ids = {}
        for m in self.ev['markets']:
            self.ids[m['yes_id']] = (m, 'YES', m['q']); self.ids[m['no_id']] = (m, 'NO', 1 - m['q'])
        self.iid = {t: InstrumentId.from_str(t) for t in self.ids}
        self.log_rows = []

    def on_start(self):
        for i in self.iid.values():
            self.subscribe_order_book_deltas(i)
        import datetime as dt
        self.clock.set_timer('mentions-slots-' + str(self.ev['id']), dt.timedelta(seconds=self.config.timer_s), callback=self.on_tick)

    def on_order_filled(self, event):
        day = int(event.ts_event // 86_400_000_000_000)
        DAY_SPENT[day] = DAY_SPENT.get(day, 0.0) + float(event.last_qty) * float(event.last_px)

    def on_order_book_deltas(self, deltas):
        if RECORDER[0]:
            b = self.cache.order_book(deltas.instrument_id)
            if b is not None:
                RECORDER[0](str(deltas.instrument_id), self.clock.timestamp_ns(), _levels(b, 'b'), _levels(b, 'a'))

    def on_tick(self, _ev=None):
        now = self.clock.timestamp_ns() / 1e9
        go, miss = M.due(self.slots, now, self.done)
        for s in miss:
            self.done.add(s); self.log_rows.append(dict(t=now, slot=s, action='MISSED'))
        for s in go:
            self.done.add(s); self.decide(s, now)

    def gate_ok(self, now):
        """I-57: True when buys are allowed now. Off = always True. On = only before the parsed event start; sched None = blocked."""
        if not self.config.event_gate:
            return True
        import mm_event_time as E
        s = self.ev.get('sched')
        return s is not None and E.gate(E.Schedule(s['kind'], s['start'], None, s['time_known'], ''), now)

    def decide(self, slot, now):
        day = int(now // 86400)
        if not self.gate_ok(now):
            self.log_rows.append(dict(t=now, slot=slot, action='BLOCKED event-gate')); return
        window = self.config.fair_mode == 'time_left' and M.is_window_event(self.ev.get('slug'))
        for tok, (m, side, fair) in self.ids.items():
            if window:
                fy = M.time_left_fair(m['q'], self.ev['t0'], self.ev['T'], now)
                fair = fy if side == 'YES' else 1.0 - fy
            b = self.cache.order_book(self.iid[tok])
            ask = None if b is None or b.best_ask_price() is None else float(b.best_ask_price())
            o = M.mention_order(fair, ask)
            if o is None:
                continue
            limit, sh = o
            if DAY_SPENT.get(day, 0.0) + limit * sh > M.DAYCAP + 1e-9:
                self.log_rows.append(dict(t=now, slot=slot, cond=m['cond'], side=side, action='daily cap')); continue
            inst = self.cache.instrument(self.iid[tok])
            self.submit_order(self.order_factory.limit(instrument_id=self.iid[tok], order_side=OrderSide.BUY, quantity=inst.make_qty(Decimal(sh)),
                                                       price=inst.make_price(limit), time_in_force=TimeInForce.IOC))
            self.log_rows.append(dict(t=now, slot=slot, cond=m['cond'], label=m['label'], side=side, fair=round(fair, 4), ask=ask, limit=limit, shares=sh))


class MeceConfig(StrategyConfig, frozen=True):
    set_json: str          # {slug, legs: [{cond, title, no_id, yes_id, fee}], start: unix s or None}
    no_inplay: bool = False  # True: no MECE buys at or after the set's game start (Nick card 7 Dec 00:47:59Z); start None = unknown, still trades
    matched_only: bool = False  # DRAFT (Nick yes 14 Dec 05:25Z to draft): size = min top size / matched_margin and every leg FOK (mm_matched.py); default off = parent rule
    matched_margin: float = 2.0  # GUESS until mm_fill_rate.py is run on box books; 1.0 = parent sizing
    depth_walk: bool = False  # D2 (Nick card 7 Dec 05:35:25Z, paper variant only): walk deeper own NO asks (mm_core.mece_fire_walk); default = parent rule


class MeceStrategy(Strategy):
    def __init__(self, config):
        super().__init__(config)
        self.st = json.loads(config.set_json)
        self.no = [InstrumentId.from_str(l['no_id']) for l in self.st['legs']]
        self.rec = [InstrumentId.from_str(l['yes_id']) for l in self.st['legs']]
        self.last_fire = -1e18
        self.log_rows = []
        self.fires = {}          # fire id -> {client_order_id: leg index}; flattened once every order of the fire is closed

    def on_start(self):
        for i in self.no + self.rec:
            self.subscribe_order_book_deltas(i)

    def on_order_book_deltas(self, deltas):
        b = self.cache.order_book(deltas.instrument_id)
        if RECORDER[0] and b is not None:
            RECORDER[0](str(deltas.instrument_id), self.clock.timestamp_ns(), _levels(b, 'b'), _levels(b, 'a'))
        if deltas.instrument_id not in self.no:
            return
        now = self.clock.timestamp_ns() / 1e9
        if now - self.last_fire < M.MECE_COOLDOWN_S:
            return
        st0 = self.st.get('start')
        if self.config.no_inplay and st0 is not None and now >= st0:
            if not getattr(self, '_inplay_logged', False):
                self._inplay_logged = True
                self.log_rows.append(dict(t=now, slug=self.st['slug'], action='in-play, no buys', start=st0))
            return
        legs = []
        if self.config.matched_only and self.config.depth_walk:
            return                     # the two paper variants are exclusive; mm_live refuses the combination
        if self.config.depth_walk:
            for l, i in zip(self.st['legs'], self.no):
                bk = self.cache.order_book(i)
                legs.append(([] if bk is None else [(float(x.price), float(x.size())) for x in bk.asks()[:10]], float(l.get('fee') or 0)))
            f = M.mece_fire_walk(legs)
            if f is None:
                return
            sh, lims, cost, edge = f
        else:
            for l, i in zip(self.st['legs'], self.no):
                bk = self.cache.order_book(i)
                a = None if bk is None or bk.best_ask_price() is None else (float(bk.best_ask_price()), float(bk.best_ask_size()), float(l.get('fee') or 0))
                legs.append(a if a else (None, None, 0))
            f = MX.matched_fire(legs, margin=self.config.matched_margin) if self.config.matched_only else M.mece_fire(legs)
            if f is None:
                return
            sh, cost, edge = f
            lims = [a for a, _, _ in legs]
        self.last_fire = now
        orders = []
        for a, i in zip(lims, self.no):
            inst = self.cache.instrument(i)
            orders.append(self.order_factory.limit(instrument_id=i, order_side=OrderSide.BUY, quantity=inst.make_qty(Decimal(sh)), price=inst.make_price(a), time_in_force=TimeInForce.FOK if self.config.matched_only else TimeInForce.IOC))
        self.fires[len(self.fires)] = {o.client_order_id: k for k, o in enumerate(orders)}
        self.submit_order_list(self.order_factory.create_list(orders))     # all legs in one batch (Nick 1 Dec 06:46:54Z "OK then")
        self.log_rows.append(dict(t=now, slug=self.st['slug'], legs=len(legs), shares=sh, cost_per_set=round(cost, 4), edge_per_set=round(edge, 4), asks=list(lims), walk=bool(self.config.depth_walk), matched=bool(self.config.matched_only)))

    # Leftover one-sided shares are sold straight away (Nick 1 Dec 06:46:54Z "OK then"): when every leg order of a fire is closed,
    # complete sets = the smallest leg fill; each leg's excess over that is sold IOC at its own best bid.
    def on_order_filled(self, event):
        self._check()

    def on_order_canceled(self, event):
        self._check()

    def on_order_expired(self, event):
        self._check()

    def on_order_rejected(self, event):
        self._check()

    def _check(self):
        for fid, legs in list(self.fires.items()):
            ords = {c: self.cache.order(c) for c in legs}
            if any(o is None or not o.is_closed for o in ords.values()):
                continue
            del self.fires[fid]
            filled = [0.0] * len(self.no)
            for c, k in legs.items():
                filled[k] += float(ords[c].filled_qty)
            m = min(filled)
            now = self.clock.timestamp_ns() / 1e9
            row = dict(t=now, slug=self.st['slug'], fire=fid, action='flatten', filled=filled, complete_sets=m, sold=[])
            for k, q in enumerate(filled):
                x = q - m
                if x <= 1e-9:
                    continue
                inst = self.cache.instrument(self.no[k])
                b = self.cache.order_book(self.no[k])
                bid = None if b is None or b.best_bid_price() is None else float(b.best_bid_price())
                if bid is None or x < float(inst.min_quantity or 0):
                    row['sold'].append(dict(leg=k, excess=x, unsold='no bid' if bid is None else 'below min size')); continue
                self.submit_order(self.order_factory.limit(instrument_id=self.no[k], order_side=OrderSide.SELL, quantity=inst.make_qty(Decimal(str(x))),
                                                           price=inst.make_price(bid), time_in_force=TimeInForce.IOC))
                row['sold'].append(dict(leg=k, excess=x, bid=bid))
            self.log_rows.append(row)
