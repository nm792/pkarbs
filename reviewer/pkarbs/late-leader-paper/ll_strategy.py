"""Nautilus strategy for the LATE-RESOLVING paper node (rule in ll_core, spec 0cf2f7d98b). One strategy per event; every arm decides once at
end - lead from the own books in the Nautilus cache; marketable limit BUY, IOC, at ask + 0.02. Nautilus fills it (250 ms latency, fee model,
liquidity consumption). The $2,000/day cap (spec s.3) is ONE cap for the node, counted from Nautilus fills, as the spec states it."""
import json, datetime as dt
from decimal import Decimal
from nautilus_trader.config import StrategyConfig
from nautilus_trader.model.enums import OrderSide, TimeInForce
from nautilus_trader.model.identifiers import InstrumentId
from nautilus_trader.trading.strategy import Strategy
import ll_core as L

DAY_SPENT = {}      # UTC day -> $ filled, one cap for the whole node (spec s.3)
ORDER_ARM = {}      # client_order_id -> arm
PENDING = {}        # 4 Dec: client_order_id -> (release_s, reserved $ = limit x shares) until the IOC closes
HELD = []           # 4 Dec: (release_s, $ filled) per fill; counts against the wallet until the market ends
WALLET = [None]     # 4 Dec: $ of open cost allowed (None = off, as before); set by the runner (--wallet)
RECORDER = [None]   # set by the runner: callable(token_id_str, ts_ns, bids, asks); recording only, never read by the rule
RESEND = [False]    # X5 (Nick card 7 Dec 05:35:25Z): resend the SAME order once when the venue REJECTS it (never on a zero fill or a local deny)
RESENT = set()      # client_order_ids that are resends (never resent again)


def _levels(book, side, n=5):
    lv = book.asks() if side == 'a' else book.bids()
    return [(float(x.price), float(x.size())) for x in lv[:n]]


class LateConfig(StrategyConfig, frozen=True):
    event_json: str     # {slug, cond, end_s, arms: [[name, lead_s], ...], tokens: [{id, outcome}]}
    timer_s: int = 1
    exact_time: bool = False   # D1 (Nick card 7 Dec 05:35:25Z, paper variant only): decide at exactly end - lead (time alerts) instead of the 1 s timer


class LateLeaderStrategy(Strategy):
    def __init__(self, config):
        super().__init__(config)
        self.ev = json.loads(config.event_json)
        self.arms = [tuple(a) for a in self.ev['arms']]
        self.iid = {t['id']: InstrumentId.from_str(t['id']) for t in self.ev['tokens']}
        self.outcome = {t['id']: t['outcome'] for t in self.ev['tokens']}
        self.done, self.log_rows = set(), []

    def on_start(self):
        for i in self.iid.values():
            self.subscribe_order_book_deltas(i)
        if self.config.exact_time:
            now_ns = self.clock.timestamp_ns()
            for name, lead in self.arms:
                t_ns = int((self.ev['end_s'] - lead) * 1e9)
                if t_ns > now_ns:
                    self.clock.set_time_alert_ns('late-%s-%s' % (self.ev['slug'], name), t_ns, callback=self.on_tick)
            self.on_tick()      # arms already due at start: decide now or log MISSED, as the timer would
        else:
            self.clock.set_timer('late-' + self.ev['slug'], dt.timedelta(seconds=self.config.timer_s), callback=self.on_tick)

    def on_order_book_deltas(self, deltas):
        # 3 Dec: record own book (top 5 levels, on change) from 60 s before the earliest arm to the end; recording only
        if RECORDER[0] is None:
            return
        now = self.clock.timestamp_ns()
        if now / 1e9 < self.ev['end_s'] - max(l for _, l in self.arms) - 60 or now / 1e9 > self.ev['end_s'] + 5:
            return
        b = self.cache.order_book(deltas.instrument_id)
        if b is not None:
            try:
                RECORDER[0](str(deltas.instrument_id), now, _levels(b, 'b'), _levels(b, 'a'))
            except Exception as e:       # recording must never stop the node
                self.log.warning('recorder: %r' % (e,))

    def on_order_filled(self, event):
        arm = ORDER_ARM.get(str(event.client_order_id))
        day = int(event.ts_event // 86_400_000_000_000)
        DAY_SPENT[day] = DAY_SPENT.get(day, 0.0) + float(event.last_qty) * float(event.last_px)
        HELD.append((self.ev['end_s'], float(event.last_qty) * float(event.last_px)))
        o = self.cache.order(event.client_order_id)
        if o is None or o.is_closed:
            PENDING.pop(str(event.client_order_id), None)

    def _closed(self, event):
        PENDING.pop(str(event.client_order_id), None)

    on_order_canceled = on_order_expired = on_order_denied = _closed

    def on_order_rejected(self, event):
        cid = str(event.client_order_id)
        res = PENDING.pop(cid, None)
        if not RESEND[0] or cid in RESENT or cid not in ORDER_ARM:
            return
        o = self.cache.order(event.client_order_id)
        if o is None or float(o.filled_qty) > 0:
            return
        n = self.order_factory.limit(instrument_id=o.instrument_id, order_side=o.side, quantity=o.quantity, price=o.price, time_in_force=TimeInForce.IOC)
        nid = str(n.client_order_id)
        RESENT.add(nid); ORDER_ARM[nid] = ORDER_ARM[cid]
        PENDING[nid] = res if res is not None else (self.ev['end_s'], float(o.price) * float(o.quantity))
        self.submit_order(n)
        self.log_rows.append(dict(t=self.clock.timestamp_ns() / 1e9, slug=self.ev['slug'], arm=ORDER_ARM[cid], action='resend after reject',
                                  reason=str(getattr(event, 'reason', '')), order=nid, first=cid))

    def books(self):
        out = {}
        for t, i in self.iid.items():
            b = self.cache.order_book(i)
            if b is None:
                out[t] = (None, None, []); continue
            bb, ba = b.best_bid_price(), b.best_ask_price()
            out[t] = (None if bb is None else float(bb), None if ba is None else float(ba), [(float(x.price), float(x.size())) for x in b.asks()[:20]])
        return out

    def on_tick(self, _ev=None):
        now = self.clock.timestamp_ns() / 1e9
        go, miss = L.due(self.ev['end_s'], self.arms, now, self.done)
        for a in miss:
            self.done.add(a); self.log_rows.append(dict(t=now, slug=self.ev['slug'], arm=a, action='MISSED'))
        for a in go:
            self.done.add(a); self.decide(a, now)
        if len(self.done) == len(self.arms) and not self.config.exact_time:
            self.clock.cancel_timer('late-' + self.ev['slug'])

    def decide(self, arm, now):
        bk = self.books()
        tok, sh, limit, why = L.decide(bk)
        row = dict(t=now, slug=self.ev['slug'], arm=arm, leader=self.outcome.get(tok), books={self.outcome[k]: v[:2] for k, v in bk.items()}, action=why)
        day = int(now // 86400)
        pend = sum(v for _, v in PENDING.values())
        # 4 Dec: orders sent in the same second used to pass the cap before any fill arrived (3 Dec: $2,194 vs $2,000); count them while pending
        if sh and DAY_SPENT.get(day, 0.0) + pend + limit * sh > L.DAYCAP + 1e-9:
            row['action'] = 'daily cap'; sh = 0
        if sh and WALLET[0] is not None and sum(v for r, v in HELD if r > now) + pend + limit * sh > WALLET[0] + 1e-9:
            row['action'] = 'wallet cap'; sh = 0
        if sh:
            inst = self.cache.instrument(self.iid[tok])
            o = self.order_factory.limit(instrument_id=self.iid[tok], order_side=OrderSide.BUY, quantity=inst.make_qty(Decimal(sh)),
                                         price=inst.make_price(limit), time_in_force=TimeInForce.IOC)
            ORDER_ARM[str(o.client_order_id)] = arm
            PENDING[str(o.client_order_id)] = (self.ev['end_s'], limit * sh)
            self.submit_order(o)
            row.update(shares=sh, limit=limit, order=str(o.client_order_id))
        self.log_rows.append(row)
