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
RECORDER = [None]   # set by the runner: callable(token_id_str, ts_ns, bids, asks); recording only, never read by the rule


def _levels(book, side, n=5):
    lv = book.asks() if side == 'a' else book.bids()
    return [(float(x.price), float(x.size())) for x in lv[:n]]


class LateConfig(StrategyConfig, frozen=True):
    event_json: str     # {slug, cond, end_s, arms: [[name, lead_s], ...], tokens: [{id, outcome}]}
    timer_s: int = 1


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
        if len(self.done) == len(self.arms):
            self.clock.cancel_timer('late-' + self.ev['slug'])

    def decide(self, arm, now):
        bk = self.books()
        tok, sh, limit, why = L.decide(bk)
        row = dict(t=now, slug=self.ev['slug'], arm=arm, leader=self.outcome.get(tok), books={self.outcome[k]: v[:2] for k, v in bk.items()}, action=why)
        day = int(now // 86400)
        if sh and DAY_SPENT.get(day, 0.0) + limit * sh > L.DAYCAP + 1e-9:
            row['action'] = 'daily cap'; sh = 0
        if sh:
            inst = self.cache.instrument(self.iid[tok])
            o = self.order_factory.limit(instrument_id=self.iid[tok], order_side=OrderSide.BUY, quantity=inst.make_qty(Decimal(sh)),
                                         price=inst.make_price(limit), time_in_force=TimeInForce.IOC)
            ORDER_ARM[str(o.client_order_id)] = arm
            self.submit_order(o)
            row.update(shares=sh, limit=limit, order=str(o.client_order_id))
        self.log_rows.append(row)
