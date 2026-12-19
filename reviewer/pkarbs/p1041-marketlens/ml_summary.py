#!/usr/bin/env python3 -I
"""Summary of ml_out.json: print-implied WINNING token per market only (YES if Gamma final Yes, else NO derived from YES bids). Plus first-reprice timing from raw events."""
import json, sys, gzip, csv, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ml_replay as M
rows = json.load(open(sys.argv[1])); root = sys.argv[2]
win = [r for r in rows if r.get('wins') is True and 'stale_depth_usd' in r]
by = collections.defaultdict(list)
for r in win: by[(r['event'], r['d_s'])].append(r)
print('release | d_s | winning token(s) | best ask | $ depth <0.95 | $ at or below pre-release ask | spend $ | pnl $ after fee at $200 | held pnl (own seconds_delay)')
for (ev, d), L in sorted(by.items()):
    for r in L:
        print(ev[:34], d, r['outcome'][:14], r['token'], 'pre %s' % r['pre_best_ask'], 'ask %s' % r['best_ask'], 'depth %.0f' % r['stale_depth_usd'], 'atpre %.0f' % r['depth_at_or_below_pre_ask_usd'], 'spend %.0f' % r['cost'], 'pnl %.1f' % r['pnl'], 'held %s' % (None if r.get('held_pnl') is None else round(r['held_pnl'], 1)), 'delay', r['seconds_delay'], 'covR+10' if r['covers_R_plus_10s'] else 'NO-COVER')
# timing: first >=0.05 move of best bid or ask after R, per market
man = list(csv.DictReader(open(root + '/MANIFEST.csv')))
print('\nfirst repricing after R (best bid or ask moves by >=0.05 from its R-1 s value), ms after R:')
for m in man:
    if 'PROXY' in m['release_time_source']: continue
    R = M.ts(m['release_time']); evs = [json.loads(l) for l in gzip.open(os.path.dirname(root.rstrip('/')) + '/' + m['path'], 'rt')]
    ts_ = sorted({e['t'] for e in evs if e.get('type') in ('delta', 'snapshot') and R * 1000 <= e['t'] <= (R + 30) * 1000})
    if not ts_: print(m['event'][:30], m['outcome'], 'no events in R..R+30 s'); continue
    st = M.replay(evs, set(ts_) | {int((R - 1) * 1000)}); b0, a0 = st[int((R - 1) * 1000)]
    mid0 = (b0[0][0] if b0 else None, a0[0][0] if a0 else None); hit = None
    for t in ts_:
        b, a = st[t + 1] if (t + 1) in st else st[t]
    # st keyed by query time = state BEFORE events at t; use next-ms replay
    st2 = M.replay(evs, {t + 1 for t in ts_})
    for t in ts_:
        b, a = st2[t + 1]; bb = b[0][0] if b else None; aa = a[0][0] if a else None
        if (bb is not None and mid0[0] is not None and abs(bb - mid0[0]) >= .05) or (aa is not None and mid0[1] is not None and abs(aa - mid0[1]) >= .05):
            hit = t - R * 1000; break
    print(m['event'][:30], m['outcome'][:14], 'R-1 bid/ask', mid0, 'first >=0.05 move at +%s ms' % (None if hit is None else int(hit)))
