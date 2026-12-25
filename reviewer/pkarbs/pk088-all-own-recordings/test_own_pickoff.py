#!/usr/bin/env python3 -I
"""Tests: each one can fail. Run: python3 -I test_own_pickoff.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_pickoff as P
R = 10_000_000

def row(t, asks, bids, asset='W'):
    return (t, t, {'ts': t, 'recv_ms': t, 'asset': asset, 'asks': [{'price': p, 'size': s} for p, s in asks], 'bids': [{'price': p, 'size': s} for p, s in bids]})

def series(rows): return sorted(rows, key=lambda x: x[0])

# planted edge: stale ask 0.50 x 1000 until R+700, then repriced to 0.99
S = series([row(R - 5000, [(0.5, 1000)], [(0.4, 100)]), row(R + 700, [(0.99, 10)], [(0.98, 5000)]), row(R + 200000, [(0.99, 10)], [(0.98, 5000)])])
o = P.score(S, R)
assert o['result'] == 'SCORED' and o['pre_stale_usd'] == 500.0
a = o['lat']['100']; assert abs(a['cost_200'] - 200) < 1e-9 and abs(a['shares_200'] - 400) < 1e-9
assert abs(a['fee_200'] - 0.05 * 0.25 * 400) < 1e-9, a['fee_200']          # 0.05*p*(1-p) per share
assert abs(a['pnl_settle_200'] - (400 - 200 - 5.0)) < 1e-9
assert o['lat']['500']['pnl_settle_200'] > 0
assert o['lat']['1000']['pnl_settle_200'] == 0 and o['lat']['1000']['shares_200'] == 0   # edge gone by +1 s: must score 0
assert o['stale_gone_ms'] == 700
# exit 10 s after: bids 0.98 x 5000, we hold 400 -> sold all
assert abs(a['exit']['10000']['sold'] - 400) < 1e-9
# look-ahead guard: a row at exactly R+100 counts at L=100 but a row at R+101 must not
S2 = series([row(R - 5000, [(0.5, 1000)], []), row(R + 101, [(0.99, 10)], []), row(R + 200000, [(0.99, 10)], [])])
assert P.score(S2, R)['lat']['100']['shares_200'] == 400
S3 = series([row(R - 5000, [(0.5, 1000)], []), row(R + 100, [(0.99, 10)], []), row(R + 200000, [(0.99, 10)], [])])
assert P.score(S3, R)['lat']['100']['shares_200'] == 0
# window miss must be reported as NOT COVERED, never scored 0
S4 = series([row(R - 5000, [(0.5, 1000)], []), row(R - 1000, [(0.5, 1000)], [])])
assert P.score(S4, R)['result'].startswith('NOT COVERED')
# asks at or above MAXP are not stale
S5 = series([row(R - 5000, [(0.95, 1000)], []), row(R + 200000, [(0.95, 1000)], [])])
assert P.score(S5, R)['pre_stale_levels'] == 0 and P.score(S5, R)['lat']['100']['shares_200'] == 0
# winner from settled book reads the right token, and refuses unclear books
y = series([row(1, [], [(0.999, 5)], 'Y')]); n = series([row(1, [(0.001, 5)], [(0.001, 5)], 'N')])
assert P.winner_from_book(y, n, 10) == 'Yes' and P.winner_from_book(n, y, 10) == 'No'
u = series([row(1, [], [(0.6, 5)], 'Y')]); assert P.winner_from_book(u, n, 10) is None
# sell fee and walk limit
net, sold = P.sell([(0.9, 10)], 20); assert sold == 10 and abs(net - (9 - 0.05 * 0.9 * 0.1 * 10)) < 1e-9
# resolved market ends with an empty book: winner still read from last non-empty row
e = series([row(1, [], [(0.999, 5)], 'Y'), row(5, [], [], 'Y')]); assert P.winner_from_book(e, n, 10) == 'Yes'
print('all tests pass')
