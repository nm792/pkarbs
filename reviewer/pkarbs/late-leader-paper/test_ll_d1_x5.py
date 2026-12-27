"""D1 (exact-time decisions) and X5 (resend once on a venue reject), Nick card 7 Dec 05:35:25Z. Planted cases. PASS or FAIL list."""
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
import types
from nautilus_trader.model.enums import TimeInForce


def run(exact):
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId("T-001"), logging=LoggingConfig(log_level="ERROR")))
    eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)], book_type=BookType.L2_MBP,
                  fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False, latency_model=LatencyModel(base_latency_nanos=150_000_000), liquidity_consumption=True)
    U, D = inst("eU", "Up"), inst("eD", "Down")
    for x in (U, D): eng.add_instrument(x)
    t0 = END - 720 * NS + NS // 2          # engine (and the 1 s timer) start at x.5 s, so the timer reaches the arm 0.5 s late
    data = [book(U.id, t0, [(0.62, 100)], [(0.60, 100)]), book(D.id, t0, [(0.40, 50)], [(0.37, 50)])]
    # planted: 0.2 s AFTER the arm time (end - 600 s) the Up book jumps to bid .91, which the rule skips
    data += [book(U.id, END - 600 * NS + 200_000_000, [(0.93, 100)], [(0.91, 100)])]
    data += [book(D.id, END - 600 * NS + 160_000_000, [(0.40, 50)], [(0.37, 50)])]   # an event after the 150 ms hold so the backtest matches the order
    for s in range(719, 500, -1):
        data.append(book(D.id, END - s * NS + NS // 2 + 1, [(0.40, 50)], [(0.37, 50)]))
    data.sort(key=lambda d: d.ts_event); eng.add_data(data)
    ev = dict(slug="wti-x", cond="e", end_s=END / 1e9, arms=[["X", 600]], tokens=[dict(id=str(U.id), outcome="Up"), dict(id=str(D.id), outcome="Down")])
    S.DAY_SPENT.clear(); S.PENDING.clear(); S.HELD.clear()
    eng.add_strategy(S.LateLeaderStrategy(S.LateConfig(strategy_id="LATE-000", event_json=json.dumps(ev), exact_time=exact)))
    eng.run()
    st = eng.trader.strategies()[0]
    f = eng.trader.generate_order_fills_report()
    got = [] if f is None else [(str(r["instrument_id"]).split(".")[0], float(r["filled_qty"])) for _, r in f.iterrows()]
    return st.log_rows, got


rows, got = run(False)
ck(len(rows) == 1 and rows[0]["action"] == "leader bid >= 0.90" and abs(rows[0]["t"] - (END / 1e9 - 600) - 0.5) < 1e-6, "parent (1 s timer): decides 0.5 s late on the jumped book and skips: %s" % rows)
ck(not got, "parent: no fill: %s" % got)
rows, got = run(True)
ck(len(rows) == 1 and rows[0]["action"] == "buy" and abs(rows[0]["t"] - (END / 1e9 - 600)) < 1e-6, "D1 exact time: decides at exactly end-600 on the earlier book and buys: %s" % rows)
ck(("eU", 50.0) in got, "D1: Up 50 sh (50%% of 100) filled: %s" % got)

# X5: unit test on the strategy method with a stand-in strategy (no venue can be made to reject inside BacktestEngine)
def fake(resend):
    sent = []
    o = types.SimpleNamespace(instrument_id="I", side="BUY", quantity=Quantity.from_int(20), price=Price.from_str("0.64"), filled_qty=0)
    n = [0]
    def limit(**kw):
        n[0] += 1; return types.SimpleNamespace(client_order_id="R-%d" % n[0], **kw)
    f = types.SimpleNamespace(cache=types.SimpleNamespace(order=lambda cid: o), order_factory=types.SimpleNamespace(limit=limit),
                              submit_order=sent.append, ev=dict(slug="s", end_s=1e9), log_rows=[], clock=types.SimpleNamespace(timestamp_ns=lambda: 0))
    S.RESEND[0] = resend; S.RESENT.clear(); S.ORDER_ARM.clear(); S.PENDING.clear()
    S.ORDER_ARM["O-1"] = "B"; S.PENDING["O-1"] = (1e9, 12.8)
    return f, sent, o
f, sent, o = fake(True)
S.LateLeaderStrategy.on_order_rejected(f, types.SimpleNamespace(client_order_id="O-1", reason="HTTP 425"))
ck(len(sent) == 1 and sent[0].price == o.price and sent[0].quantity == o.quantity and sent[0].time_in_force == TimeInForce.IOC, "X5: a rejected order is resent once with the same price, size and IOC: %s" % sent)
ck(S.PENDING.get("R-1") == (1e9, 12.8) and "O-1" not in S.PENDING and S.ORDER_ARM.get("R-1") == "B", "X5: the cap reservation moves to the resend: %s" % S.PENDING)
S.LateLeaderStrategy.on_order_rejected(f, types.SimpleNamespace(client_order_id="R-1", reason="HTTP 425"))
ck(len(sent) == 1, "X5: a rejected resend is not resent again")
f, sent, o = fake(False)
S.LateLeaderStrategy.on_order_rejected(f, types.SimpleNamespace(client_order_id="O-1", reason="x"))
ck(not sent and "O-1" not in S.PENDING, "X5 off (default): no resend, reservation released as before")
f, sent, o = fake(True); o.filled_qty = 5
S.LateLeaderStrategy.on_order_rejected(f, types.SimpleNamespace(client_order_id="O-1", reason="x"))
ck(not sent, "X5: an order with any fill is never resent")
S.RESEND[0] = False
print("FAIL: " + "; ".join(bad) if bad else "PASS (9 checks: D1 planted 0.5 s timer lag changes the decision; X5 resend once on reject)"); sys.exit(1 if bad else 0)
