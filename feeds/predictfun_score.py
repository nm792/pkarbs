#!/usr/bin/env python3
"""Score a predictfun_capture.py output dir. Read-only. Usage: predictfun_score.py OUTDIR [--out result.json]
Measures (all from own books: YES and NO priced separately, predict NO derived from its single book per docs):
 1 depth: $200 walk on predict YES ask and NO ask, share of snapshots that fill $200 fully; spreads.
 2 mapping check: predict YES mid vs PM token0 mid (flip if inverted, UNMATCHED if neither within 0.05).
 3 stale-quote test: when PM mid moved >= GAP away from predict mid, take on predict in that direction after the
   market's speedBump delay + LAT, exit H seconds later at predict bid, taker fee both legs. Placebo = same test with
   another market's PM series. $/day = min(trades/day*200, 2000) * mean net per $ notional.
Cross-venue lock gap is reported as INFO only (holds to resolution)."""
import argparse, bisect, gzip, json, os, random, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predictfun_lib as L

USD, GAP, H, LAT, COOL = 200.0, 0.03, 60.0, 0.5, 60.0

def load(outdir):
    meta = json.load(open(os.path.join(outdir, "markets.json")))
    pf = {}
    for line in gzip.open(os.path.join(outdir, "pf_books.jsonl.gz"), "rt"):
        r = json.loads(line); pf.setdefault(r["id"], []).append(r)
    pm = {}
    for line in gzip.open(os.path.join(outdir, "pm_books.jsonl.gz"), "rt"):
        r = json.loads(line); pm.setdefault(r["tok"], []).append(r)
    for d in (pf, pm):
        for v in d.values():
            v.sort(key=lambda r: r["ts"])
    return meta, pf, pm

def pf_top(r):
    v = L.predict_views(r)
    return v

def pm_mid(r):
    bids = L.parse_levels(r.get("bids")); asks = L.parse_levels(r.get("asks"))
    if not bids or not asks:
        return None
    return (max(bids)[0] + min(asks)[0]) / 2

def delay_s(m):
    sb = m.get("speedBump") or {}
    return max(sb.get("delayMs") or 0, sb.get("liveDelayMs") or 0) / 1000.0

def at(series_ts, series, t):
    """first snapshot with ts >= t (ms)."""
    i = bisect.bisect_left(series_ts, t)
    return series[i] if i < len(series) else None

def trades_for(pf_rows, pm_rows, flip, delay, bps):
    """pf_rows predict snapshots; pm_rows PM token0 snapshots. Returns list of per-trade dicts."""
    pf_ts = [r["ts"] for r in pf_rows]
    out, last = [], -1e18
    for r in pm_rows:
        pmm = pm_mid(r)
        if pmm is None:
            continue
        if flip:
            pmm = 1 - pmm
        cur = at(pf_ts, pf_rows, r["ts"] - 1)   # predict state as of the PM observation (first at/after ts-1ms)
        if cur is None or cur["ts"] > r["ts"] + 1500:
            continue
        v = L.predict_views(cur)
        if v["yes_ask"] is None or v["yes_bid"] is None:
            continue
        pfm = (v["yes_ask"][0] + v["yes_bid"][0]) / 2
        gap = pmm - pfm
        if abs(gap) < GAP or r["ts"] - last < COOL * 1000:
            continue
        side = "yes" if gap > 0 else "no"
        ent = at(pf_ts, pf_rows, r["ts"] + int((delay + LAT) * 1000))
        ext = at(pf_ts, pf_rows, r["ts"] + int((delay + LAT + H) * 1000))
        if ent is None or ext is None or ext["ts"] - ent["ts"] < (H - 5) * 1000:
            continue
        ve, vx = L.predict_views(ent), L.predict_views(ext)
        asks = ve["yes_asks"] if side == "yes" else ve["no_asks"]
        sh, cost, avg, full = L.walk(asks, USD)
        if not sh:
            continue
        xb = vx["yes_bid"] if side == "yes" else vx["no_bid"]
        if xb is None:
            continue
        fee_in = L.taker_fee(avg, sh, bps); fee_out = L.taker_fee(xb[0], sh, bps)
        proceeds = sh * xb[0]
        net = proceeds - cost - fee_in - fee_out
        out.append({"ts": r["ts"], "side": side, "gap": gap, "cost": cost, "net": net, "net_per_usd": net / cost,
                    "gross_per_usd": (proceeds - cost) / cost, "filled_full": full, "exit_size_ok": xb[1] >= sh})
        last = r["ts"]
    return out

def summarize(trs, days):
    n = len(trs)
    if not n:
        return {"n": 0}
    pu = [t["net_per_usd"] for t in trs]
    mean = statistics.mean(pu)
    sd = statistics.pstdev(pu) if n > 1 else 0.0
    se = sd / (n ** 0.5) if n > 1 else None
    per_day = n / max(days, 1e-9)
    return {"n": n, "mean_net_per_usd": mean, "mean_gross_per_usd": statistics.mean(t["gross_per_usd"] for t in trs),
            "ci95_net_per_usd": [mean - 1.96 * se, mean + 1.96 * se] if se is not None else None,
            "trades_per_day": per_day, "usd_per_day_cap2000": min(per_day * USD, 2000.0) * mean,
            "share_filled_full": sum(t["filled_full"] for t in trs) / n,
            "share_exit_size_ok": sum(t["exit_size_ok"] for t in trs) / n}

def main(outdir, outfile=None, seed=7):
    meta, pf, pm = load(outdir)
    rng = random.Random(seed)
    span = max([r[-1]["ts"] - r[0]["ts"] for r in pf.values() if r] + [1]) / 86400000.0
    per, real, plac, unmatched = [], [], [], []
    mk_rows = []
    for m in meta["markets"]:
        rows = pf.get(m["id"])
        cond = next((c for c in m["polymarketConditionIds"] if c in meta["pm"]), None)
        if not rows or not cond:
            unmatched.append((m["id"], "no rows or no PM cond")); continue
        tok0 = meta["pm"][cond]["tokens"][0]
        prow = pm.get(tok0)
        if not prow:
            unmatched.append((m["id"], "no PM rows")); continue
        pf_ts = [r["ts"] for r in rows]
        diffs, diffs_f = [], []
        for r in prow[::5]:
            c = at(pf_ts, rows, r["ts"]); pmm = pm_mid(r)
            if c is None or pmm is None or abs(c["ts"] - r["ts"]) > 3000:
                continue
            v = L.predict_views(c)
            if v["yes_ask"] and v["yes_bid"]:
                pfm = (v["yes_ask"][0] + v["yes_bid"][0]) / 2
                diffs.append(abs(pfm - pmm)); diffs_f.append(abs(pfm - (1 - pmm)))
        if len(diffs) < 10:
            unmatched.append((m["id"], "too few overlaps")); continue
        d, df = statistics.median(diffs), statistics.median(diffs_f)
        flip = df < d
        if min(d, df) > 0.05:
            unmatched.append((m["id"], f"mapping unclear median gap {min(d,df):.3f}")); continue
        sp, fill = [], 0
        for c in rows[::10]:
            v = L.predict_views(c)
            if v["yes_ask"] and v["yes_bid"]:
                sp.append(v["yes_ask"][0] - v["yes_bid"][0])
                fill += L.walk(v["yes_asks"], USD)[3] + L.walk(v["no_asks"], USD)[3]
        bps = m.get("feeRateBps")
        trs = trades_for(rows, prow, flip, delay_s(m), bps)
        real += trs
        mk_rows.append((m, rows, prow, flip, bps))
        per.append({"id": m["id"], "title": m["title"], "flip": flip, "median_abs_mid_gap": min(d, df),
                    "median_spread": statistics.median(sp) if sp else None,
                    "share_snapshots_fill_200_yes_and_no": fill / (2 * len(sp)) if sp else None,
                    "delay_s": delay_s(m), "trades": len(trs)})
    for i, (m, rows, prow, flip, bps) in enumerate(mk_rows):
        if len(mk_rows) < 2:
            break
        j = rng.choice([k for k in range(len(mk_rows)) if k != i])
        plac += trades_for(rows, mk_rows[j][2], mk_rows[j][3], delay_s(m), bps)
    res = {"inputs": outdir, "days": span, "markets_matched": len(per), "unmatched": unmatched[:50], "n_unmatched": len(unmatched),
           "params": {"usd": USD, "gap": GAP, "hold_s": H, "lat_s": LAT, "cooldown_s": COOL},
           "real": summarize(real, span), "placebo": summarize(plac, span), "per_market": per}
    s = json.dumps(res, indent=1, default=str)
    print(s)
    if outfile:
        open(outfile, "w").write(s)
    return res

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("outdir"); ap.add_argument("--out")
    a = ap.parse_args(); main(a.outdir, a.out)
