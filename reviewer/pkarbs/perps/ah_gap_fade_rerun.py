"""Rerun of the NVDA weekend after-hours gap fade (spec SPEC-weekend-ah-gap-fade-NVDA-2026-12-14-rerun.md).
Only change vs ah_gap_fade.py a7532b10ec: entry threshold |G| >= THR (default 0.125%) instead of 1.0%, and a gap-count
precheck that prints |G| per weekend BEFORE any return is computed. Everything else is imported unchanged from ah_gap_fade.
Inputs/flags as ah_gap_fade.py (--candles --funding --daily), plus --thr (fraction, default 0.00125)."""
import argparse, json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ah_gap_fade as A

THR = 0.00125

def gap_table(candles, daily):
    """per weekend (friday, G_pct) from entry price and Friday close only; no Monday price is read."""
    out = []
    for f, m in A.weekends(daily):
        p = A.price_at(candles, A.et(f["date"], 20, 0))
        if p is None or A.price_at(candles, A.et(m["date"], 9, 35)) is None: continue
        out.append((str(f["date"]), (p / f["close"] - 1) * 100))
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--candles"); ap.add_argument("--funding"); ap.add_argument("--daily")
    ap.add_argument("--thr", type=float, default=THR); a = ap.parse_args()
    candles, funding, daily = A.load(a)
    gt = gap_table(candles, daily)
    ab = sorted(abs(g) for _, g in gt)
    print(json.dumps(dict(precheck_gap_counts=dict(weekends_with_both_prices=len(gt), thr_pct=a.thr * 100,
          qualifying=sum(x >= a.thr * 100 - 1e-12 for x in ab), at_1pct=sum(x >= 1 for x in ab), at_0p5pct=sum(x >= .5 for x in ab)),
          gaps_pct=gt), indent=1), flush=True)
    out = {}
    for h in (2.0, 5.0, 10.0):
        rows, v = A.run(candles, funding, daily, a.thr, (9, 35), h)
        plc = A.placebo(candles, funding, daily, h)
        vd, b = A.verdict(v, plc)
        _, v30 = A.run(candles, funding, daily, a.thr, (9, 35), h, plant_bp=30)
        _, v0 = A.run(candles, funding, daily, a.thr, (9, 35), h, plant_bp=0)
        sec = {f"thr{t}_exit{e[0]}{e[1]:02d}": A.boot(A.run(candles, funding, daily, t, e, h)[1])
               for t, e in [(a.thr, (16, 0)), (0.005, (9, 35)), (0.01, (9, 35)), (0.02, (9, 35))]}
        out[f"half_spread_{h:g}bp"] = dict(weekends=len(rows), qualifying=len(v), verdict=vd, primary=b, placebo_mc_type1=plc,
            planted_30bp_mc_type2=A.boot(v30), planted_0bp=A.boot(v0), secondary=sec, rows=rows)
    print(json.dumps(out, indent=1, default=str))

if __name__ == "__main__": main()
