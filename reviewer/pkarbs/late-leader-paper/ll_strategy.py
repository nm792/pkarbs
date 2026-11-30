"""Nautilus strategy for the LATE-RESOLVING paper node (rule in ll_core, spec 0cf2f7d98b). One strategy per event; every arm decides once at
end - lead from the own books in the Nautilus cache; marketable limit BUY, IOC, at ask + 0.02. Nautilus fills it (250 ms latency, fee model,
liquidity consumption). The $2,000/day cap is counted per arm from Nautilus fills, so each pre-registered arm is scored on its own."""
import json, datetime as dt
from decimal import Decimal
from nautilus_trader.config import StrategyConfig
from nautilus_trader.model.enums import OrderSide, TimeInForce
from nautilus_trader.model.identifiers import InstrumentId
from nautilus_trader.trading.strategy import Strategy
import ll_core as L

DAY_SPENT = {}      # (arm, UTC day) -> $ filled, shared by all events in the process
ORDER_ARM = {}      # client_order_id -> arm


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
        pass

    def on_order_filled(self, event):
        arm = ORDER_ARM.get(str(event.client_order_id))
        day = int(event.ts_event // 86_400_000_000_000)
        DAY_SPENT[(arm, day)] = DAY_SPENT.get((arm, day), 0.0) + float(event.last_qty) * float(event.last_px)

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
        if sh and DAY_SPENT.get((arm, day), 0.0) + limit * sh > L.DAYCAP + 1e-9:
            row['action'] = 'daily cap'; sh = 0
        if sh:
            inst = self.cache.instrument(self.iid[tok])
            o = self.order_factory.limit(instrument_id=self.iid[tok], order_side=OrderSide.BUY, quantity=inst.make_qty(Decimal(sh)),
                                         price=inst.make_price(limit), time_in_force=TimeInForce.IOC)
            ORDER_ARM[str(o.client_order_id)] = arm
            self.submit_order(o)
            row.update(shares=sh, limit=limit, order=str(o.client_order_id))
        self.log_rows.append(row)
