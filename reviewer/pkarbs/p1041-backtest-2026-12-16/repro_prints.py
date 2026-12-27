#!/usr/bin/env python3
"""Input check: reproduce the 5 Dec print-based table (rework-20261205/README.md section 1) from the SAME 1,610 markets using the v2 trade tapes pulled 16 Dec. usage: python3 -I repro_prints.py CLOSED_JSON TAPEDIR
Rule as in eb2.py: last print (YES-equivalent: NO-token trades converted to 1-p) in [T-24h, T), 0.03<p<0.97, buy YES if p<0.5, equal $ per trade, fee rate x p(1-p). Halves split at the median trade by T."""
import sys, os, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eb_backtest as B
closed = json.load(open(sys.argv[1])); out = {}
for name, h in (("D-1 20Z", -4.0), ("D 00Z", 0.0), ("D 08Z", 8.0), ("D 11Z", 11.0)):
    rows = []
    for m in closed:
        p = os.path.join(sys.argv[2], m["cid"] + ".json")
        if not os.path.exists(p): continue
        T = B.cut_time(m, h)
        if T is None: continue
        tape = json.load(open(p)); pre = [r for r in tape if T - 86400 <= r[0] < T]
        if not pre: continue
        r = pre[-1]; px = r[4] if r[2] == 1 else 1 - r[4]
        if not (0.03 < px < 0.97 and px < 0.5): continue
        y = 1 if m["final"] == ["1", "0"] else 0
        rows.append((T, (y - px - B.fee_of(m, px)) / px))
    rows.sort(); n = len(rows); hh = n // 2
    f = lambda xs: round(100 * st.mean(v for _, v in xs), 1) if xs else None
    out[name] = dict(n=n, all=f(rows), early=f(rows[:hh]), later=f(rows[hh:]))
print(json.dumps(out))
