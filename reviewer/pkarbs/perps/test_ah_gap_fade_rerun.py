"""Can-fail tests for the rerun wrapper: threshold actually gates trades; gap_table reads no Monday outcome; planted 30 bp recovered at 0.125%."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ah_gap_fade as A, ah_gap_fade_rerun as R
from test_ah_gap_fade import synth

def main():
    ok = True
    for gap, expect_trade in ((0.0005, False), (0.002, True)):  # 5 bp gap below 12.5 bp; 20 bp above
        candles, funding, daily = synth(n_weekends=20, gap=gap)
        rows, v = A.run(candles, funding, daily, R.THR, (9, 35), 2.0)
        got = len(v) > 0
        print("gap", gap, "trades", len(v), "OK" if got == expect_trade else "FAIL"); ok &= got == expect_trade
    candles, funding, daily = synth(n_weekends=20, gap=0.002)
    gt = R.gap_table(candles, daily)
    ok &= len(gt) == 20 and all(abs(abs(g) - 0.2) < 0.01 for _, g in gt); print("gap_table", len(gt), "OK" if ok else "FAIL")
    _, v30 = A.run(candles, funding, daily, R.THR, (9, 35), 2.0, plant_bp=30)
    m = A.boot(v30)["mean"]; k = abs(m - 30) <= 5; ok &= k; print("planted 30bp mean", round(m, 2), "OK" if k else "FAIL")
    _, v0 = A.run(candles, funding, daily, R.THR, (9, 35), 2.0, plant_bp=0)
    vd, _ = A.verdict(v0, A.placebo(candles, funding, daily, 2.0, n=500)); k = vd != "PASS"; ok &= k; print("planted 0 verdict", vd, "OK" if k else "FAIL")
    print("ALL OK" if ok else "SOME FAILED"); sys.exit(0 if ok else 1)
main()
