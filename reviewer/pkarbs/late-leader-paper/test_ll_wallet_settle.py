"""Planted Nautilus test for the 5 Dec parity build: $500 sandbox cash binds, and InstrumentClose at the outcome (settlement inside
Nautilus, settlement_prices) credits the cash so a later trade can go. Control run without settlement: the later trade is refused.
Latency as M62/M63: 150 ms hold + 29 ms network on insert. PASS or FAIL."""
import json, sys, os
from decimal import Decimal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NS = 1_000_000_000

def run(settle):
    from nautilus_trader.config import LoggingConfig
    from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
    from nautilus_trader.backtest.models import LatencyModel
    from nautilus_trader.model.currencies import USDC
    from nautilus_trader.model.data import BookOrder, OrderBookDelta, OrderBookDeltas, InstrumentClose
    from nautilus_trader.model.enums import AccountType, AssetClass, BookAction, BookType, OmsType, OrderSide, InstrumentCloseType
    from nautilus_trader.model.identifiers import InstrumentId, Symbol, Venue, TraderId
    from nautilus_trader.model.instruments import BinaryOption
    from nautilus_trader.model.objects import Money, Price, Quantity
    from nautilus_trader.adapters.polymarket.fee_model import PolymarketFeeModel
    import ll_core as L, ll_strategy as S
    L.USD_TRADE = 290.0; S.WALLET[0] = None
    for d in (S.DAY_SPENT, S.PENDING, S.ORDER_ARM): d.clear()
    S.HELD.clear()
    V = Venue('POLYMARKET'); T0 = 1796400000
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId('W-001'), logging=LoggingConfig(log_level='ERROR')))
    insts = {}
    def mk(sym, oc, end):
        return BinaryOption(instrument_id=InstrumentId(Symbol(sym), V), raw_symbol=Symbol(sym), outcome=oc, description=sym, asset_class=AssetClass.ALTERNATIVE,
            currency=USDC, price_increment=Price.from_str('0.01'), price_precision=2, size_increment=Quantity.from_str('0.01'), size_precision=2, activation_ns=0,
            expiration_ns=(end + 86400) * NS, max_quantity=None, min_quantity=Quantity.from_int(5), maker_fee=Decimal(0), taker_fee=Decimal('0.01'), ts_event=0, ts_init=0)
    evs = []
    for k, end in (('e1', T0 + 600), ('e2', T0 + 700), ('e3', T0 + 2000)):
        u, d = mk(k + 'U', 'Up', end), mk(k + 'D', 'Down', end); insts[k] = (u, d)
        evs.append(dict(slug=k, cond=k, end_s=end, arms=[['A', 300]], tokens=[dict(id=str(u.id), outcome='Up'), dict(id=str(d.id), outcome='Down')]))
    sp = {insts['e1'][0].id: 0.0} if settle else None
    kw = dict(settlement_prices=sp) if settle else {}
    eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(500, USDC)], book_type=BookType.L2_MBP,
                  fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False, liquidity_consumption=True,
                  latency_model=LatencyModel(base_latency_nanos=0, insert_latency_nanos=179_000_000, update_latency_nanos=29_000_000, cancel_latency_nanos=29_000_000), **kw)
    for u, d in insts.values(): eng.add_instrument(u); eng.add_instrument(d)
    data = []
    def book(i, ts, ask, bid):
        ds = [OrderBookDelta.clear(i, 0, ts, ts), OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.SELL, Price.from_str('%.2f' % ask), Quantity.from_str('5000.00'), 1), 0, 0, ts, ts),
              OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.BUY, Price.from_str('%.2f' % bid), Quantity.from_str('5000.00'), 2), 128, 0, ts, ts)]
        return OrderBookDeltas(i, ds)
    for k, (u, d) in insts.items():
        end = [e for e in evs if e['slug'] == k][0]['end_s']
        for s in range(end - 330, end, 2):
            data += [book(u.id, s * NS, 0.60, 0.58), book(d.id, s * NS + 1, 0.42, 0.40)]
    data.sort(key=lambda x: x.ts_event)
    eng.add_data(data)
    if settle:   # e1 resolves Up at T0+700 (before e3 decides at T0+1700)
        u, d = insts['e1']; sp[u.id] = 1.0; sp[d.id] = 0.0
        ts = (T0 + 900) * NS
        eng.add_data([InstrumentClose(u.id, Price.from_str('1.00'), InstrumentCloseType.CONTRACT_EXPIRED, ts, ts), InstrumentClose(d.id, Price.from_str('0.00'), InstrumentCloseType.CONTRACT_EXPIRED, ts, ts)])
    st = [S.LateLeaderStrategy(S.LateConfig(strategy_id='LATE-%03d' % i, event_json=json.dumps(e))) for i, e in enumerate(evs)]
    for x in st: eng.add_strategy(x)
    eng.run()
    f = eng.trader.generate_order_fills_report()
    got = {} if f is None else {str(r['instrument_id']).split('.')[0][:2]: float(r['filled_qty']) for _, r in f.iterrows()}
    acct = eng.trader.generate_account_report(V)
    bal = float(acct['total'].iloc[-1]) if acct is not None and len(acct) else None
    return got, bal

bad = []
g1, b1 = run(True)
g0, b0 = run(False)
if not g1.get('e1'): bad.append('e1 must fill: %s' % g1)
if g1.get('e2'): bad.append('e2 must be refused for cash (wallet binds): %s' % g1)
if not g1.get('e3'): bad.append('with settlement, e3 must fill after e1 credits cash: %s bal %s' % (g1, b1))
if g0.get('e3'): bad.append('control without settlement: e3 must be refused: %s' % g0)
print('runs', dict(settle=(g1, b1), control=(g0, b0)))
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (4 checks: $500 cash binds; settlement inside Nautilus refills it; control refuses)'); sys.exit(1 if bad else 0)
