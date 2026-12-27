"""Nautilus BacktestEngine test: MECE --no-inplay guard (Nick card 7 Dec 00:47:59Z): no buys at/after game start; pre-game, unknown start and flag-off unchanged. PASS or FAIL list."""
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
def run(no_inplay, start):
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId("T-001"), logging=LoggingConfig(log_level="ERROR")))
    eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)], book_type=BookType.L2_MBP,
                  fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False, latency_model=LatencyModel(base_latency_nanos=250_000_000), liquidity_consumption=True)
    I = {k: inst(k, "Yes" if k.endswith("Y") else "No") for k in ["aY", "aN", "bY", "bN", "cY", "cN"]}
    for x in I.values(): eng.add_instrument(x)
    data = []
    for k, p, bd in (("aN", 0.80, 0.75), ("bN", 0.60, 0.55), ("cN", 0.50, 0.45)):
        data.append(book(I[k].id, T0 + 10 * NS, [(p, 40)], [(bd, 100)]))
    for k in ("aY", "bY", "cY"):
        data.append(book(I[k].id, T0 + 10 * NS, [(0.5, 40)]))
    for s in range(11, 60):
        data.append(book(I["aY"].id, T0 + s * NS, [(0.5, 40)]))
    data.sort(key=lambda d: d.ts_event)
    eng.add_data(data)
    st = dict(slug="m", legs=[dict(cond=c, title=c, yes_id=str(I[c + "Y"].id), no_id=str(I[c + "N"].id), fee=0.0) for c in "abc"], start=start)
    eng.add_strategy(S.MeceStrategy(S.MeceConfig(strategy_id="MECE-000", set_json=json.dumps(st), no_inplay=no_inplay)))
    eng.run()
    f = eng.trader.generate_order_fills_report()
    buys = 0 if f is None or len(f) == 0 else int((f["side"] == "BUY").sum())
    return buys, eng.trader.strategies()[0].log_rows
T = T0 / NS
b, rows = run(True, T + 5)            # game started 5 s before the arb appears -> no buys, one log row
ck(b == 0 and any(r.get("action") == "in-play, no buys" for r in rows), "in-play blocked: buys %d rows %s" % (b, rows))
b, _ = run(True, T + 3600)            # start in 1 h -> pre-game, fires all 3 legs
ck(b == 3, "pre-game fires: buys %d" % b)
b, _ = run(True, None)                # unknown start -> trades (card covers started games only)
ck(b == 3, "unknown start trades: buys %d" % b)
b, _ = run(False, T + 5)              # flag off (default) -> unchanged behaviour, fires in play
ck(b == 3, "default unchanged: buys %d" % b)
print("FAIL: " + "; ".join(bad) if bad else "PASS (4 checks; in-play guard, Nautilus fills)"); sys.exit(1 if bad else 0)
