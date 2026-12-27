"""4 Dec planted replay for the caps (Nautilus BacktestEngine, 250 ms latency, fee model, liquidity consumption).
N events end at the same second (like the P3 15-minute families); each leader ask .60 x 400 -> 200 sh, limit .62 ($124 reserved).
Case W: 9 events, --wallet 500 -> at most 4 orders, filled cost <= $500. Case D: 20 events, no wallet -> filled cost <= $2,000 daily cap
(before the fix every same-second order passed: 20 x ~$120 = ~$2,400). Case OFF: 9 events, no wallet -> all 9 fill (default unchanged). PASS or FAIL."""
import json, subprocess, sys
def run(n, wallet):
    from decimal import Decimal
    import pandas as pd
    from nautilus_trader.config import LoggingConfig
    from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
    from nautilus_trader.model.currencies import USDC
    from nautilus_trader.model.enums import AccountType, OmsType, BookType
    from nautilus_trader.model.identifiers import TraderId
    from nautilus_trader.model.objects import Money
    from nautilus_trader.adapters.polymarket.fee_model import PolymarketFeeModel
    from nautilus_trader.backtest.models import LatencyModel
    src = open('test_ll_nautilus.py').read().split('eng = BacktestEngine(')[0]   # helpers only (inst, book, V, NS, END); the module's own run is not executed
    T = type('T', (), {})(); g = {}; exec(src, g)
    for k in ('inst', 'book', 'V', 'NS', 'END'): setattr(T, k, g[k])
    import ll_strategy as S, ll_core as L
    S.WALLET[0] = wallet
    NS, END = T.NS, T.END
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId("T-002"), logging=LoggingConfig(log_level="ERROR")))
    eng.add_venue(venue=T.V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)], book_type=BookType.L2_MBP,
                  fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False, latency_model=LatencyModel(base_latency_nanos=250_000_000), liquidity_consumption=True)
    data = []
    for k in range(n):
        U, D = T.inst("u%d" % k, "Up"), T.inst("d%d" % k, "Down")
        eng.add_instrument(U); eng.add_instrument(D)
        for s in range(720, 0, -5):
            data += [T.book(U.id, END - s * NS + k, [(0.60, 400)], [(0.58, 400)]), T.book(D.id, END - s * NS + k, [(0.42, 400)], [(0.40, 400)])]
        ev = dict(slug="e%d" % k, cond="c%d" % k, end_s=END / 1e9, arms=[["B", 600]], tokens=[dict(id=str(U.id), outcome="Up"), dict(id=str(D.id), outcome="Down")])
        eng.add_strategy(S.LateLeaderStrategy(S.LateConfig(strategy_id="LATE-%03d" % (100 + k), event_json=json.dumps(ev))))
    data.sort(key=lambda d: d.ts_event); eng.add_data(data); eng.run()
    f = eng.trader.generate_order_fills_report()
    fills = [] if f is None else [float(r["filled_qty"]) * float(r["avg_px"]) for _, r in f.iterrows() if float(r["filled_qty"]) > 0]
    acts = [r["action"] for st in eng.trader.strategies() for r in st.log_rows]
    print(json.dumps(dict(n_fills=len(fills), cost=round(sum(fills), 2), actions=sorted(set(acts)), wallet_cap=acts.count("wallet cap"), daily_cap=acts.count("daily cap"))))
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "case":
    run(int(sys.argv[2]), None if sys.argv[3] == "none" else float(sys.argv[3])); sys.exit(0)
bad = []
def case(n, w):
    out = subprocess.run([sys.executable, __file__, "case", str(n), w], capture_output=True, text=True)
    line = [l for l in out.stdout.splitlines() if l.startswith("{")]
    if not line: bad.append("case %s %s crashed: %s" % (n, w, out.stderr[-400:])); return {}
    return json.loads(line[-1])
W = case(9, "500"); D = case(20, "none"); O = case(9, "none")
print("W", W); print("D", D); print("OFF", O)
if W and not (W["n_fills"] <= 4 and W["cost"] <= 500 and W["wallet_cap"] >= 5): bad.append("wallet 500: %s" % W)
if D and not (D["cost"] <= 2000 and D["daily_cap"] >= 1): bad.append("daily cap with same-second orders: %s" % D)
if O and not (O["n_fills"] == 9 and O["wallet_cap"] == 0): bad.append("default (no wallet) changed: %s" % O)
print("PASS (3 checks)" if not bad else "FAIL: " + "; ".join(bad))
