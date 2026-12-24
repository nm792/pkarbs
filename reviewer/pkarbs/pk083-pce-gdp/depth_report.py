#!/usr/bin/env python3 -I
"""PK-083 add-on: per-fill table for the US PCE release from out_ts.json, plus depth flags. Reads own_pickoff.py output; adds ask levels used per fill.
Depth flag: DEPTH-LIMITED = top-3 asks below 0.95 exhausted before $200 was spent (a deeper book could have filled more);
ALL-3-LEVELS = fill consumed all 3 recorded ask levels (a 4th level at a worse price could exist but would not change $200 fills unless limited)."""
import sys, os, json, gzip, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_pickoff as P
data, spec_i, out = sys.argv[1], sys.argv[2], sys.argv[3]
spec = json.load(open(spec_i)); d = json.load(open(out))
e = spec[0]; R = e['release_ms']; folder = os.path.join(data, e['folder'])
rows = P.load_rows(folder); ba = P.by_asset(rows, 'ts')
mk = {m['cond']: m for m in map(json.loads, open(os.path.join(folder, 'markets.jsonl')))}
res = []
for r in d['rows']:
    if not r['event'].startswith('US') or r.get('result') != 'SCORED': continue
    m = mk[r['cond']]; tok = m['tokens'][0 if r['winner'] == 'Yes' else 1]; s = ba[tok]
    rec = {'market': m['q'], 'winner': r['winner']}
    for L in (100, 500, 1000):
        asks = P.levels(P.state_at(s, R + L), 'asks'); used = []; left = 200.0
        for p, sz in asks:
            if p >= P.MAXP or left <= 1e-12: break
            t = min(sz, left / p); left -= t * p; used.append((p, round(t, 2), sz))
        c, sh, f = P.walk(asks, 200.0)
        rec[L] = {'shares': sh, 'cost': c, 'fee': f, 'pnl': sh - c - f, 'levels_used': len(used), 'asks_below_maxp': len([1 for p, _ in asks if p < P.MAXP]), 'depth_limited': left > 1e-6, 'levels': used}
    res.append(rec)
json.dump(res, open('fills_us_pce.json', 'w'), indent=1)
for x in res:
    print(x['market'], x['winner'])
    for L in (100, 500, 1000):
        y = x[L]; print('  L', L, 'sh %.1f cost %.2f fee %.2f pnl %.2f levels_used %d/%d depth_limited %s' % (y['shares'], y['cost'], y['fee'], y['pnl'], y['levels_used'], y['asks_below_maxp'], y['depth_limited']), y['levels'])
