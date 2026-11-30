"""Nautilus BacktestEngine test for LateLeaderStrategy: fills from Nautilus (250 ms latency, fee model, liquidity consumption). PASS or FAIL list."""
import json, sys
from decimal import Decimal
import pandas as pd
from nautilus_trader.config import LoggingConfig
from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
from nautilus_trader.model.currencies import USDC
from nautilus_trader.model.data import BookOrder, OrderBookDelta, OrderBookDeltas
from nautilus_trader.model.enums import AccountType, AssetClass, BookAction, BookType, OmsType, OrderSide
from nautilus_trader.model.identifiers import InstrumentId, Symbol, Venue, TraderId
from nautilus_trader.model.instruments import BinaryOption
from nautilus_trader.model.objects import Money, Price, Quantity
from nautilus_trader.adapters.polymarket.fee_model import PolymarketFeeModel
from nautilus_trader.backtest.models import LatencyModel
import ll_strategy as S, ll_core as L
V = Venue("POLYMARKET"); NS = 1_000_000_000
END = pd.Timestamp("2026-12-01 15:15:00", tz="UTC").value
bad = []
def ck(c, m):
    if not c: bad.append(m)
def inst(sym, oc):
    return BinaryOption(instrument_id=InstrumentId(Symbol(sym), V), raw_symbol=Symbol(sym), outcome=oc, description=sym, asset_class=AssetClass.ALTERNATIVE, currency=USDC,
        price_increment=Price.from_str("0.01"), price_precision=2, size_increment=Quantity.from_str("0.01"), size_precision=2, activation_ns=0,
        expiration_ns=END + 86400 * NS, max_quantity=None, min_quantity=Quantity.from_int(5), maker_fee=Decimal(0), taker_fee=Decimal("0.01"), ts_event=0, ts_init=0)
def book(i, ts, asks, bids):
    ds = [OrderBookDelta.clear(i, 0, ts, ts)]
    for k, (p, s) in enumerate(asks):
        ds.append(OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.SELL, Price.from_str("%.2f" % p), Quantity.from_str("%.2f" % s), 100 + k), 0, 0, ts, ts))
    for k, (p, s) in enumerate(bids):
        ds.append(OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.BUY, Price.from_str("%.2f" % p), Quantity.from_str("%.2f" % s), 200 + k), 0, 0, ts, ts))
    ds[-1] = OrderBookDelta(ds[-1].instrument_id, ds[-1].action, ds[-1].order, 128, 0, ts, ts)
    return OrderBookDeltas(i, ds)
eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId("T-001"), logging=LoggingConfig(log_level="ERROR")))
eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)], book_type=BookType.L2_MBP,
              fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False, latency_model=LatencyModel(base_latency_nanos=250_000_000), liquidity_consumption=True)
U, D = inst("eU", "Up"), inst("eD", "Down")
for x in (U, D): eng.add_instrument(x)
data = []
# -12 min: Up leads (bid .60, ask .62 x 100 + .63 x 300); Down bid .37 ask .40.
data += [book(U.id, END - 720 * NS, [(0.62, 100), (0.63, 300)], [(0.60, 100)]), book(D.id, END - 720 * NS, [(0.40, 50)], [(0.37, 50)])]
# -7 min: Up book moves to bid .91 (arm A at -5 min must skip: leader bid >= 0.90).
data += [book(U.id, END - 420 * NS, [(0.93, 100)], [(0.91, 100)])]
# -3 min: Down leads (bid .70 ask .72 x 40): arm C at -2 min buys 20 sh (50% of 40).
data += [book(U.id, END - 180 * NS, [(0.29, 100)], [(0.27, 100)]), book(D.id, END - 180 * NS, [(0.72, 40)], [(0.70, 40)])]
for s in range(720, 0, -5):
    data.append(book(D.id, END - s * NS + 1, [(0.40, 50)], [(0.37, 50)]) if s > 180 else book(D.id, END - s * NS + 1, [(0.72, 40)], [(0.70, 40)]))
data.sort(key=lambda d: d.ts_event)
eng.add_data(data)
ev = dict(slug="wti-x", cond="e", end_s=END / 1e9, arms=[list(a) for a in L.ARMS_15M], tokens=[dict(id=str(U.id), outcome="Up"), dict(id=str(D.id), outcome="Down")])
eng.add_strategy(S.LateLeaderStrategy(S.LateConfig(strategy_id="LATE-000", event_json=json.dumps(ev))))
eng.run()
f = eng.trader.generate_order_fills_report()
got = [] if f is None else [(str(r["instrument_id"]).split(".")[0], float(r["filled_qty"]), float(r["avg_px"])) for _, r in f.iterrows()]
st = eng.trader.strategies()[0]
acts = {r["arm"]: r["action"] for r in st.log_rows}
ck(("eU", 200.0) in [(a, b) for a, b, _ in got], "arm B at -10 min: Up 200 sh (50%% of 400 within +2c): %s" % got)
ck(acts.get("A") == "leader bid >= 0.90", "arm A skips (leader bid .91): %s" % acts)
ck(("eD", 20.0) in [(a, b) for a, b, _ in got], "arm C at -2 min: Down 20 sh at .72: %s" % got)
ub = [p for a, _, p in got if a == "eU"]
ck(ub and 0.62 <= ub[0] <= 0.63, "Up fill walks .62/.63 inside limit .64: %s" % ub)
ck(sum(v for (a, _), v in S.DAY_SPENT.items() if a == "B") > 0 and sum(v for (a, _), v in S.DAY_SPENT.items() if a == "C") > 0, "daily $ counted per arm from fills: %s" % S.DAY_SPENT)
print("FAIL: " + "; ".join(bad) if bad else "PASS (5 checks; Nautilus fills)"); sys.exit(1 if bad else 0)
