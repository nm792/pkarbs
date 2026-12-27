"""Tests for market_hold.py. Run with the nautilus venv: python3 test_market_hold.py -> PASS or FAIL list. Every check can fail."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import market_hold as H
bad = []
def ck(c, m):
    if not c: bad.append(m)

# 1. the sourced rule
ck(H.hold_ms({'sd': 1}) == 1000, 'sd 1 must be 1000 ms')
ck(H.hold_ms({}) == 0, 'no flag must be 0 ms')
ck(H.hold_ms({'itode': True}) == 150, 'itode must be 150 ms')
ck(H.hold_ms({'itode': True, 'sd': 1}) == 150, 'itode wins over sd (rule order)')
ck(H.hold_ms({'itode': False}) == 0 and H.hold_ms({'sd': 0}) == 0 and H.hold_ms({'sd': None}) == 0, 'false/0/None flags must be 0 ms')
ck(H.hold_ms({'sd': True}) == 0, 'bool sd is not seconds')
ck(H.hold_ms({'sd': 2}) == 2000, 'sd 2 must be 2000 ms')

# 2. table: per-market, fallback visible
docs = {'0xs': {'sd': 1}, '0xn': {}, '0xi': {'itode': True}}
def fetch(c):
    if c == '0xerr': raise RuntimeError('boom')
    return docs[c]
t = H.HoldTable(250, fetch); t.preload(['0xs', '0xn', '0xi', '0xerr'])
ck(t.get('0xs-111.POLYMARKET') == (1000, 'clob-markets'), 'sports leg must get 1000: %s' % (t.get('0xs-111.POLYMARKET'),))
ck(t.get('0xn-222.POLYMARKET') == (0, 'clob-markets'), 'no-flag leg must get 0: %s' % (t.get('0xn-222.POLYMARKET'),))
ck(t.get('0xi-333.POLYMARKET') == (150, 'clob-markets'), 'itode leg must get 150')
ck(t.get('0xerr-4.POLYMARKET') == (250, 'fallback'), 'failed read must use the fallback and say so: %s' % (t.get('0xerr-4.POLYMARKET'),))
ck(t.get('0xunknown-5.POLYMARKET') == (250, 'fallback-unloaded'), 'unloaded market must be flagged')

# 3. END TO END in a real Nautilus exchange: per-order insert latency from the table decides when the fill happens
import pandas as pd
from decimal import Decimal
from nautilus_trader.config import LoggingConfig, StrategyConfig
from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
from nautilus_trader.backtest.models import LatencyModel
from nautilus_trader.model.currencies import USDC
from nautilus_trader.model.data import BookOrder, OrderBookDelta, OrderBookDeltas
from nautilus_trader.model.enums import AccountType, AssetClass, BookAction, BookType, OmsType, OrderSide, TimeInForce
from nautilus_trader.model.identifiers import InstrumentId, Symbol, Venue, TraderId
from nautilus_trader.model.instruments import BinaryOption
from nautilus_trader.model.objects import Money, Price, Quantity
from nautilus_trader.trading.strategy import Strategy
V = Venue('POLYMARKET'); NS = 1_000_000_000; T0 = pd.Timestamp('2026-12-07 15:00:00', tz='UTC').value
def inst(sym):
    return BinaryOption(instrument_id=InstrumentId(Symbol(sym), V), raw_symbol=Symbol(sym), outcome='Yes', description=sym, asset_class=AssetClass.ALTERNATIVE, currency=USDC,
        price_increment=Price.from_str('0.001'), price_precision=3, size_increment=Quantity.from_str('0.01'), size_precision=2, activation_ns=0,
        expiration_ns=T0 + 30 * 86400 * NS, max_quantity=None, min_quantity=Quantity.from_int(5), maker_fee=Decimal(0), taker_fee=Decimal('0.04'), ts_event=0, ts_init=0)
def book(i, ts, ask):
    ds = [OrderBookDelta.clear(i, 0, ts, ts), OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.SELL, Price.from_str('%.3f' % ask), Quantity.from_str('1000.00'), 100), 0, 0, ts, ts),
          OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.BUY, Price.from_str('0.010'), Quantity.from_str('100.00'), 200), 128, 0, ts, ts)]
    return OrderBookDeltas(i, ds)
SPORT, FREE = '0xs-111', '0xn-222'     # leg 1 sd 1 => 1000 ms; leg 2 no flag => 0 ms
I = {k: inst(k) for k in (SPORT, FREE)}

SEEN = set()
def run(table, global_ms=None):
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId('T-001'), logging=LoggingConfig(log_level='ERROR')))
    eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)], book_type=BookType.L2_MBP,
                  bar_execution=False, trade_execution=False, latency_model=LatencyModel(base_latency_nanos=0), liquidity_consumption=True, use_message_queue=True)
    for x in I.values(): eng.add_instrument(x)
    import gc
    ex = [o for o in gc.get_objects() if type(o).__name__ == 'SimulatedExchange' and id(o) not in SEEN][-1]; SEEN.add(id(ex)); models = {}   # BacktestEngine does not expose its exchange to Python
    sub = {}
    class S(Strategy):
        def __init__(s): super().__init__(StrategyConfig(strategy_id='S-001'))
        def on_start(s):
            for i in I.values(): s.subscribe_order_book_deltas(i.id)
        def on_order_book_deltas(s, d):
            if str(d.instrument_id.symbol) in sub: return
            sub[str(d.instrument_id.symbol)] = s.clock.timestamp_ns()
            if global_ms is None:
                H.apply_hold(ex, table, str(d.instrument_id.symbol), 0, models, LatencyModel)       # the hook the paper client runs before every submit
            else:
                ex.set_latency_model(LatencyModel(base_latency_nanos=0, insert_latency_nanos=global_ms * 1_000_000))
            o = s.order_factory.limit(d.instrument_id, OrderSide.BUY, Quantity.from_str('10.00'), Price.from_str('0.600'), time_in_force=TimeInForce.GTC)
            s.submit_order(o)
    eng.add_strategy(S())
    data = []
    for k, i in I.items():
        data.append(book(i.id, T0, 0.40))
        for dt_ in (250_000_000, 1_000_000_000, 5 * NS):      # data steps at +250 ms, +1.0 s, +5 s: Nautilus delivers a delayed order at the first step at or after its landing time
            data.append(book(i.id, T0 + dt_, 0.40))
    eng.add_data(sorted(data, key=lambda d: d.ts_init))
    eng.run()
    fills = {}
    rep = eng.trader.generate_order_fills_report()
    for f in rep.to_dict('records'):
        fills[str(f['instrument_id']).split('.')[0]] = pd.Timestamp(f['ts_last']).value
    return fills, sub
t2 = H.HoldTable(250, lambda c: {'0xs': {'sd': 1}, '0xn': {}}[c]); t2.preload(['0xs', '0xn'])
fills, sub = run(t2)
ck(set(fills) == {SPORT, FREE}, 'both legs must fill: %s' % (fills,))
if set(fills) == {SPORT, FREE}:
    ds = (fills[SPORT] - sub[SPORT]) / 1e6; df = (fills[FREE] - sub[FREE]) / 1e6
    ck(abs(ds - 1000) < 1, 'sports leg fill delay %.1f ms, wanted 1000' % ds)
    ck(abs(df - 0) < 1, 'no-flag leg fill delay %.1f ms, wanted 0' % df)
# mutation proof: one global 250 ms hold must FAIL the two delay checks above (it gives 250/250)
fills_g, sub_g = run(t2, global_ms=250)
if set(fills_g) == {SPORT, FREE}:
    ds_g = (fills_g[SPORT] - sub_g[SPORT]) / 1e6; df_g = (fills_g[FREE] - sub_g[FREE]) / 1e6
    ck(abs(ds_g - 1000) >= 1 or abs(df_g - 0) >= 1, 'mutation (global 250 ms) was not detected: %.1f / %.1f' % (ds_g, df_g))
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (checks incl. real Nautilus exchange, global-hold mutation detected)'); sys.exit(1 if bad else 0)
