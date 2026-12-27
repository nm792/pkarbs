#!/usr/bin/env python3 -I
"""Checks for all_report.py that can fail. Run: python3 -I test_all_report.py"""
import sys, os, json, gzip, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_pickoff as P, all_report as A

# 1 fill_levels: $200 inside the first two levels is NOT depth-limited and uses 2 of 3
u, n, lim = A.fill_levels([(0.5, 100, ), (0.6, 400), (0.7, 50)][0:0] or [(0.5, 100), (0.6, 400), (0.7, 50)])
assert (len(u), n, lim) == (2, 3, False), (u, n, lim)
assert abs(sum(p * t for p, t, _ in u) - 200) < 0.01
# 2 all levels taken before $200: depth-limited
u, n, lim = A.fill_levels([(0.5, 10), (0.6, 10)]); assert lim and len(u) == 2
# 3 asks at or above 0.95 are never taken and never counted
u, n, lim = A.fill_levels([(0.95, 1000), (0.96, 1000)]); assert u == [] and n == 0 and lim
# 4 budget: negative when the stale ask dies before the ack
assert A.budget(810) == {'at_ack_median': 604, 'at_ack_p90': -471} and A.budget(None) is None


def mk(folder, R, win_stale=True):
    os.makedirs(folder); ty, tn = 'Y', 'N'
    json.dump({'cond': 'c', 'q': 'q?', 'tokens': [ty, tn], 'fee': {'rate': 0.01}, 'seconds_delay': 0}, open(os.path.join(folder, 'markets.jsonl'), 'w'))
    rows = []
    def row(t, a, out, bids, asks): rows.append({'recv_ms': t + 40, 'ts': t, 'asset': a, 'outcome': out, 'cond': 'c', 'bids': [{'price': p, 'size': s} for p, s in bids], 'asks': [{'price': p, 'size': s} for p, s in asks], 'ev': 'book'})
    row(R - 5000, ty, 'Yes', [(0.48, 100)], [(0.5, 100), (0.6, 400)] if win_stale else [(0.99, 100)]); row(R - 5000, tn, 'No', [(0.4, 100)], [(0.52, 100)])
    row(R + 3000, ty, 'Yes', [(0.98, 500)], [(0.99, 100)]); row(R + 3000, tn, 'No', [(0.01, 100)], [(0.02, 100)])
    row(R + 90000, ty, 'Yes', [(0.99, 500)], []); row(R + 90000, tn, 'No', [(0.01, 100)], [(0.02, 100)])
    with gzip.open(os.path.join(folder, 'books-x.jsonl.gz'), 'wt') as f:
        for r in rows: f.write(json.dumps(r) + '\n')


with tempfile.TemporaryDirectory() as d:
    R = 1_800_000_000_000
    mk(os.path.join(d, 'a'), R, True); mk(os.path.join(d, 'b'), R, False); mk(os.path.join(d, 'c'), R, True)
    spec = [{'folder': 'a', 'event': 'A', 'event_class': 'US macro', 'release_ms': R, 'source': 't'},
            {'folder': 'b', 'event': 'B', 'event_class': 'intl macro', 'release_ms': R, 'source': 't'},
            {'folder': 'c', 'event': 'C', 'event_class': 'intl macro', 'release_ms': R, 'source': 't', 'invalid_reason': 'planted invalid'}]
    rows = []; bases = []
    for e in spec:
        b, r = P.run_event(os.path.join(d, e['folder']), e['release_ms'], e['event'], e['event_class'], e['source']); bases.append(b); rows += r
    rep = A.build(d, spec, {'params': {'basis': 'ts'}, 'events': bases, 'rows': rows})
    t = rep['total']
    # 5 planted stale ask pays exactly: $200 = 100 sh at 0.5 + 250 sh at 0.6 -> 350 sh, fee 0.05*(0.25*100+0.24*250)=4.25, pnl 145.75
    assert abs(t['pnl']['100'] - 145.75) < 1e-6, t
    # 6 a release whose winner was already repriced pays 0 and is scored, not dropped
    assert rep['events']['B']['scored'] == 1 and rep['events']['B']['paying'] == 0
    # 7 an invalid release adds NO dollars and is not counted as scored, even though its book would pay
    assert rep['events']['C']['scored'] == 0 and rep['events']['C']['pnl']['100'] == 0 and t['releases_scored'] == 2 and t['releases_paying'] == 1
    # 8 stale_gone and budget carried on the fill
    f = rep['fills'][0]; assert f['stale_gone_ms'] == 3000 and f['budget_ms'] == {'at_ack_median': 2794, 'at_ack_p90': 1719} and not f['lat']['100']['depth_limited']
    # 9 at +1000 ms the fill is still there; had the ask died before +100 ms the pnl would be 0 (mutant: remove stale levels)
    assert abs(f['lat']['1000']['pnl'] - 145.75) < 1e-6
print('all_report: 9 checks pass')
