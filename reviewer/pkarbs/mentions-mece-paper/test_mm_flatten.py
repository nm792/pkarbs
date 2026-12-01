"""Nautilus BacktestEngine test: MECE leftover legs are sold after a partial fill (Nick 1 Dec 06:46:54Z) (fills and fees from Nautilus; recorder called). PASS or FAIL list."""
import json, sys, os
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
import mm_strategy as S
V = Venue("POLYMARKET"); NS = 1_000_000_000
T0 = pd.Timestamp("2026-12-01 15:00:00", tz="UTC").value
bad = []
def ck(c, m):
    if not c: bad.append(m)
def inst(sym, oc):
    return BinaryOption(instrument_id=InstrumentId(Symbol(sym), V), raw_symbol=Symbol(sym), outcome=oc, description=sym, asset_class=AssetClass.ALTERNATIVE, currency=USDC,
        price_increment=Price.from_str("0.001"), price_precision=3, size_increment=Quantity.from_str("0.01"), size_precision=2, activation_ns=0,
        expiration_ns=T0 + 30 * 86400 * NS, max_quantity=None, min_quantity=Quantity.from_int(5), maker_fee=Decimal(0), taker_fee=Decimal("0.04"), ts_event=0, ts_init=0)
def book(i, ts, asks, bids=((0.01, 100),)):
    ds = [OrderBookDelta.clear(i, 0, ts, ts)]
    for k, (p, s) in enumerate(list(asks)):
        ds.append(OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.SELL, Price.from_str("%.3f" % p), Quantity.from_str("%.2f" % s), 100 + k), 0, 0, ts, ts))
    for k, (p, s) in enumerate(list(bids)):
        ds.append(OrderBookDelta(i, BookAction.ADD, BookOrder(OrderSide.BUY, Price.from_str("%.3f" % p), Quantity.from_str("%.2f" % s), 200 + k), 0, 0, ts, ts))
    ds[-1] = OrderBookDelta(ds[-1].instrument_id, ds[-1].action, ds[-1].order, 128, 0, ts, ts)
    return OrderBookDeltas(i, ds)
eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId("T-001"), logging=LoggingConfig(log_level="ERROR")))
eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)], book_type=BookType.L2_MBP,
              fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False, latency_model=LatencyModel(base_latency_nanos=250_000_000), liquidity_consumption=True)
I = {k: inst(k, "Yes" if k.endswith("Y") else "No") for k in ["aY", "aN", "bY", "bN", "cY", "cN"]}
for x in I.values(): eng.add_instrument(x)
data = []
# MECE set a,b,c: NO asks 0.80/0.60/0.50 x 40 (sum 1.90 < 2 -> fire 40 per leg) at t0+10s; bids .75/.55/.45.
for k, p, bd in (("aN", 0.80, 0.75), ("bN", 0.60, 0.55), ("cN", 0.50, 0.45)):
    data.append(book(I[k].id, T0 + 10 * NS, [(p, 40)], [(bd, 100)]))
for k in ("aY", "bY", "cY"):
    data.append(book(I[k].id, T0 + 10 * NS, [(0.5, 40)]))
# 100 ms later, inside the 250 ms delay, leg c's ask shrinks to 20: c fills 20, a and b fill 40 -> 20 excess on a and b, sold at their bids.
data.append(book(I["cN"].id, T0 + 10 * NS + 100_000_000, [(0.50, 20)], [(0.45, 100)]))
for s in range(11, 60):
    data.append(book(I["aY"].id, T0 + s * NS, [(0.5, 40)]))
data.sort(key=lambda d: d.ts_event)
eng.add_data(data)
st = dict(slug="m", legs=[dict(cond=c, title=c, yes_id=str(I[c + "Y"].id), no_id=str(I[c + "N"].id), fee=0.0) for c in "abc"])
eng.add_strategy(S.MeceStrategy(S.MeceConfig(strategy_id="MECE-000", set_json=json.dumps(st))))
eng.run()
f = eng.trader.generate_order_fills_report()
net = {}
for _, r in f.iterrows():
    k = str(r["instrument_id"]).split(".")[0]; q = float(r["filled_qty"]) * (1 if r["side"] == "BUY" else -1)
    net[k] = net.get(k, 0) + q
ck(all(abs(net.get(k, 0) - 20) < 1e-9 for k in ("aN", "bN", "cN")), "after flatten every leg holds 20 = complete sets only: %s" % net)
sells = f[f["side"] == "SELL"]
ck(len(sells) == 2 and set(str(x).split(".")[0] for x in sells["instrument_id"]) == {"aN", "bN"}, "excess sold on a and b only: %s" % list(sells["instrument_id"]))
ms = eng.trader.strategies()[0]
fl = [r for r in ms.log_rows if r.get("action") == "flatten"]
ck(fl and fl[0]["complete_sets"] == 20 and fl[0]["filled"] == [40, 40, 20], "flatten row logs fills and complete sets: %s" % fl)
print("FAIL: " + "; ".join(bad) if bad else "PASS (3 checks; flatten leftovers, Nautilus fills)"); sys.exit(1 if bad else 0)
