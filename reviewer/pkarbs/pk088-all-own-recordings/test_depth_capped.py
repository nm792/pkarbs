#!/usr/bin/env python3 -I
"""Checks for depth_capped.py that can fail. Run: python3 -I test_depth_capped.py"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import depth_capped as D

# 1 thin book: 10 shares at 0.5 only -> fill is 10 shares, $5, NOT $200 worth (no extrapolation)
f = D.capped_fill([(0.5, 10)]); assert abs(f['shares'] - 10) < 1e-9 and abs(f['cost'] - 5) < 1e-9 and abs(f['unspent'] - 195) < 1e-9
assert abs(f['pnl'] - (10 - 5 - 0.05 * 0.25 * 10)) < 1e-9
# 2 deep book: stops at $200, takes cheapest first
f = D.capped_fill([(0.6, 1000), (0.5, 100)]); assert abs(f['cost'] - 200) < 1e-9 and f['levels'][0][0] == 0.5 and abs(f['shares'] - 350) < 1e-9
# 3 asks at or above 0.95 never fill
f = D.capped_fill([(0.95, 1000)]); assert f['shares'] == 0 and f['pnl'] == 0
# 4 empty book -> nothing
assert D.capped_fill([])['shares'] == 0
# 5 the guard fails on an over-fill, an over-spend and a capped price
for bad in ({'levels': [(0.5, 11, 10)], 'cost': 5.5, 'shares': 11, 'recorded_shares_below_maxp': 10},
            {'levels': [(0.5, 500, 1000)], 'cost': 250, 'shares': 500, 'recorded_shares_below_maxp': 1000},
            {'levels': [(0.96, 1, 10)], 'cost': 0.96, 'shares': 1, 'recorded_shares_below_maxp': 0}):
    try: D.check(bad)
    except AssertionError: pass
    else: raise SystemExit('guard did not fail on %s' % bad)
# 6 book_at: last row at or before T, per asset, later-in-file wins ties
rows = [{'asset': 'a', 'ts': 1, 'x': 1}, {'asset': 'a', 'ts': 5, 'x': 2}, {'asset': 'a', 'ts': 5, 'x': 3}, {'asset': 'b', 'ts': 4, 'x': 9}, {'asset': 'a', 'ts': 9, 'x': 4}]
assert D.book_at(rows, 'a', 5)['x'] == 3 and D.book_at(rows, 'a', 0) is None and D.book_at(rows, 'a', 8)['x'] == 3
# 7 a losing fill is counted as a loss (a wrong winner would show up negative, not $0): price 0.94 fee makes pnl small but positive; cost side checked
f = D.capped_fill([(0.94, 100)]); assert 0 < f['pnl'] < 6
print('depth_capped: 7 checks pass')
