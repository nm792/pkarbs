#!/usr/bin/env python3
"""No-bid fill test for the PK paper sandbox (pickoff_live.PaperSandboxClient, shared by the pickoff, late-leader/late-WTI and
mentions/MECE nodes). Nick 9 Dec 13:49Z/13:50Z: a paper buy fills against ASK depth even when the book has no bids; nobid_prime.py.
Live TradingNode, PK's OWN exec client factory (build_factories, 250 ms taker hold), planted Polymarket data client, minimal sender.
  K0 PLANTED fix OFF: asks 50@0.940 only, never a bid; IOC BUY 10 @0.940 -> 0 filled (Nautilus 1.231 engine.pyx:6773).
  K1 fix ON: same -> 10 filled at 0.940 TAKER, >= 250 ms after submit (taker hold kept).
  K2 fix ON with a bid 0.900: same fills as fix OFF with that bid.
  K3 asks 6@0.940 only, IOC BUY 10: the taker fill is exactly the 6 shown (same as with a bid). NOTE K3x reports a separate,
     pre-existing PK sandbox fault: the IOC remainder rests and fills as MAKER on the next book refresh (no sync event wiring).
  K4 mirror: SELL IOC 10 @0.900 into bids 50@0.900 when the book never showed an ask: 0 with fix OFF (planted), 10 with fix ON.
Usage: test_nobid_pk.py (about 40 s)"""
import os, sys, time, asyncio
from decimal import Decimal
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pickoff_live as PL
import nobid_prime as NBP
from nautilus_trader.live.data_client import LiveMarketDataClient
from nautilus_trader.live.factories import LiveDataClientFactory
from nautilus_trader.common.providers import InstrumentProvider
from nautilus_trader.config import TradingNodeConfig, LoggingConfig, LiveDataClientConfig, LiveRiskEngineConfig, LiveExecEngineConfig, StrategyConfig
from nautilus_trader.live.node import TradingNode
from nautilus_trader.adapters.sandbox.config import SandboxExecutionClientConfig
from nautilus_trader.trading.strategy import Strategy
from nautilus_trader.model.instruments import BinaryOption
from nautilus_trader.model.identifiers import ClientId, Venue, InstrumentId, Symbol
from nautilus_trader.model.enums import AssetClass, OrderSide, BookAction, RecordFlag, TimeInForce, BookType
from nautilus_trader.model.objects import Price, Quantity
from nautilus_trader.model.currencies import pUSD
from nautilus_trader.model.data import OrderBookDelta, OrderBookDeltas, BookOrder
NS = 1_000_000_000
SYM = Symbol('0xpk-701')
INST = BinaryOption(instrument_id=InstrumentId(SYM, Venue('POLYMARKET')), raw_symbol=SYM, outcome='Yes', description='planted', asset_class=AssetClass.ALTERNATIVE,
                    currency=pUSD, price_precision=3, price_increment=Price.from_str('0.001'), size_precision=6, size_increment=Quantity.from_str('0.000001'),
                    activation_ns=0, expiration_ns=int((time.time() + 86400) * NS), max_quantity=None, min_quantity=Quantity.from_int(5),
                    maker_fee=Decimal(0), taker_fee=Decimal('0.05'), ts_event=0, ts_init=0)


def book(ts, bids, asks):
    out = [OrderBookDelta.clear(INST.id, 0, ts, ts)]
    lv = [(OrderSide.BUY, p, q) for p, q in bids] + [(OrderSide.SELL, p, q) for p, q in asks]
    for i, (sd, p, q) in enumerate(lv):
        out.append(OrderBookDelta(INST.id, BookAction.ADD, BookOrder(sd, Price(p, 3), Quantity(q, 6), 0), RecordFlag.F_LAST if i == len(lv) - 1 else 0, 0, ts, ts))
    return OrderBookDeltas(INST.id, out)


class Planted(LiveMarketDataClient):
    def __init__(s, loop, msgbus, cache, clock, config, bids, asks):
        super().__init__(loop=loop, client_id=ClientId('POLYMARKET'), venue=Venue('POLYMARKET'), msgbus=msgbus, cache=cache, clock=clock,
                         instrument_provider=InstrumentProvider(), config=config)
        s.bids, s.asks, s.started = bids, asks, False
    async def _connect(s): s._cache.add_instrument(INST); s._handle_data(INST)
    async def _disconnect(s): pass
    async def _subscribe_order_book_deltas(s, command):
        if not s.started: s.started = True; s._loop.create_task(s.run())
    async def _unsubscribe_order_book_deltas(s, command): pass
    async def run(s):
        t0 = time.time()
        while time.time() - t0 < 3.0:
            s._handle_data(book(s._clock.timestamp_ns(), s.bids, s.asks)); await asyncio.sleep(0.02)


FILLS = []; SENT = []
class Sender(Strategy):
    def __init__(s, side, px):
        super().__init__(StrategyConfig(strategy_id='NOBID-PK-001')); s.side, s.px = side, px
    def on_start(s):
        s.subscribe_order_book_deltas(INST.id, book_type=BookType.L2_MBP, client_id=ClientId('POLYMARKET'))
        s.clock.set_time_alert_ns('go', s.clock.timestamp_ns() + 1_000_000_000, s.go)
    def go(s, _):
        SENT.append(time.time())
        s.submit_order(s.order_factory.limit(INST.id, s.side, INST.make_qty(10), INST.make_price(s.px), time_in_force=TimeInForce.IOC))
    def on_order_filled(s, e):
        FILLS.append((float(e.last_px), float(e.last_qty), e.liquidity_side.name, round(time.time() - SENT[0], 3)))


def run(fix, bids, asks, side=OrderSide.BUY, px=0.94):
    FILLS.clear(); SENT.clear(); NBP.PRIMED.clear(); NBP.PRIMED_ASK.clear(); NBP.SKIPPED.clear(); PL.NOBID_FIX = fix
    DF, XF = PL.build_factories()
    class F(LiveDataClientFactory):
        @staticmethod
        def create(loop, name, config, msgbus, cache, clock): return Planted(loop, msgbus, cache, clock, config, bids, asks)
    asyncio.set_event_loop(asyncio.new_event_loop())
    node = TradingNode(config=TradingNodeConfig(trader_id='PK-NOBID', data_clients=dict(POLYMARKET=LiveDataClientConfig()),
        exec_clients=dict(POLYMARKET=SandboxExecutionClientConfig(venue='POLYMARKET', starting_balances=['1000 pUSD'], base_currency='pUSD', oms_type='NETTING',
                                                               account_type='CASH', book_type='L2_MBP', trade_execution=False)),
        risk_engine=LiveRiskEngineConfig(max_order_submit_rate='1000/00:00:01'), exec_engine=LiveExecEngineConfig(reconciliation=False),
        logging=LoggingConfig(log_level='ERROR')))
    node.add_data_client_factory('POLYMARKET', F); node.add_exec_client_factory('POLYMARKET', XF)
    node.trader.add_strategy(Sender(side, px)); node.build()
    loop = node.get_event_loop(); loop.call_later(4.0, lambda: loop.create_task(node.stop_async()))
    try: node.run()
    finally: node.dispose()
    return list(FILLS)


OK = []
SEPARATE = []
def check(name, cond, info=''):
    print(('PASS ' if cond else 'FAIL ') + name + (f'  [{info}]' if info else '')); sys.stdout.flush(); OK.append(bool(cond))


def main():
    A = [(0.94, 50)]
    k0 = run(False, [], A); k1 = run(True, [], A)
    check('K0 PLANTED fix OFF, asks only: IOC BUY 10 @0.940 -> 0 filled', k0 == [], f'{k0}')
    check('K1 fix ON, asks only: 10 filled at 0.940 TAKER, >= 250 ms after submit', [(p, q, l) for p, q, l, _ in k1] == [(0.94, 10.0, 'TAKER')] and k1[0][3] >= 0.25, f'{k1}')
    k2a = run(False, [(0.90, 50)], A); k2b = run(True, [(0.90, 50)], A)
    check('K2 with a bid: fix ON fills == fix OFF fills', [x[:3] for x in k2a] == [x[:3] for x in k2b] == [(0.94, 10.0, 'TAKER')], f'off {k2a} on {k2b}')
    k3 = run(True, [], [(0.94, 6)]); k3b = run(False, [(0.90, 50)], [(0.94, 6)])
    check('K3 no-bid fix fills the shown ask depth as TAKER: 6 @0.940 taker (same as the with-bid run, fix OFF)',
          [x[:3] for x in k3 if x[2] == 'TAKER'] == [x[:3] for x in k3b if x[2] == 'TAKER'] == [(0.94, 6.0, 'TAKER')], f'fix on, no bid {k3} | fix off, bid {k3b}')
    SEPARATE.append(('K3x SEPARATE PRE-EXISTING PK FAULT (not this fix): the IOC remainder rests and fills as MAKER when the book refreshes '
                     '(no sync event wiring in pickoff_live); present with fix OFF and a bid too', [x for x in k3b if x[2] == 'MAKER']))
    k4a = run(False, [(0.90, 50)], [], OrderSide.SELL, 0.90); k4b = run(True, [(0.90, 50)], [], OrderSide.SELL, 0.90)
    check('K4 mirror: SELL IOC 10 @0.900 into bids, book never showed an ask: 0 with fix OFF (planted), 10 with fix ON', k4a == [] and [x[:2] for x in k4b] == [(0.90, 10.0)], f'off {k4a} on {k4b}')
    for name, v in SEPARATE: print(f'NOTE {name}: {v}')
    print(f'{sum(OK)}/{len(OK)} PASS'); return 0 if all(OK) else 1


if __name__ == '__main__':
    sys.exit(main())
