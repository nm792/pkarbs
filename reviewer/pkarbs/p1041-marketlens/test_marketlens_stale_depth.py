#!/usr/bin/env python3 -I
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marketlens_stale_depth as m
n = 0
def ok(c, msg):
    global n
    assert c, msg; n += 1
R = 1000.0
def row(t, asset, asks): return m.norm({'recv_ms': int(t * 1000), 'asset': asset, 'asks': asks})
books = {'Y': sorted([row(R - 1, 'Y', [[0.40, 100]]), row(R + 0.3, 'Y', [[0.40, 100], [0.90, 200]]), row(R + 3, 'Y', [[0.97, 500]])], key=lambda r: r['t']),
         'N': [row(R - 1, 'N', [[0.60, 100]]), row(R + 0.3, 'N', [{'price': 0.20, 'size': 50}])]}
mk = [{'cond': 'c', 'title': 't', 'tokens': ['Y', 'N'], 'outcomes': ['Yes', 'No'], 'seconds_delay': 1, 'rate': 0.1}]
rows = m.measure(mk, books, R, {'c': 'Yes'}, ds=(0.5, 5.0))
y05 = [r for r in rows if r['token'] == 'Yes' and r['d_s'] == 0.5][0]
ok(abs(y05['stale_depth_usd'] - (40 + 180)) < 1e-9, 'depth sums price*size below maxp')
ok(abs(y05['cost'] - 200) < 1e-9 and abs(y05['shares'] - (100 + 160 / 0.9)) < 1e-9, 'walk spends $200 across levels')
fee = 0.1 * (0.4 * 0.6 * 100 + 0.9 * 0.1 * (160 / 0.9)); ok(abs(y05['fee'] - fee) < 1e-9, 'fee per level rate*p*(1-p)')
ok(abs(y05['pnl'] - (y05['shares'] - 200 - fee)) < 1e-9, 'winner pnl')
ok(y05['age_ms'] == 200, 'uses last row at or before R+d, not a later one')
ok(abs(y05['held_depth_usd'] - 220) < 1e-9, 'row at R+0.3 still current at R+1.5: levels survive the 1 s hold')
y5 = [r for r in rows if r['token'] == 'Yes' and r['d_s'] == 5.0][0]
ok(y5['stale_depth_usd'] == 0 and y5['shares'] == 0, 'ask 0.97 >= maxp: nothing takeable (stale price is gone)')
ok(y5['pnl'] == 0, 'zero fill zero pnl')
nn = [r for r in rows if r['token'] == 'No' and r['d_s'] == 0.5][0]
ok(nn['best_ask'] == 0.20 and nn['pnl'] < 0, 'loser token on its OWN book, loses; not priced from YES')
ok(m.norm({'t_ms': 5, 'token': 'x', 'asks': [{'price': '0.3', 'size': '2'}]})['asks'] == [(0.3, 2.0)], 'tolerant shapes')
mk2 = [dict(mk[0], seconds_delay=None)]
ok(m.measure(mk2, books, R, {'c': 'Yes'}, ds=(0.5,))[0]['held_result'].startswith('REFUSED'), 'null delay refused')
ok(m.measure(mk, books, R, {}, ds=(0.5,))[0]['result'].startswith('skip'), 'no winner -> skip')
# held view: level must still be shown at same price after the market's own delay
b2 = {'Y': [row(R + 0.1, 'Y', [[0.40, 100]]), row(R + 0.9, 'Y', [[0.40, 30]])], 'N': []}
r = m.measure(mk, b2, R, {'c': 'Yes'}, ds=(0.5,))[0]
ok(abs(r['held_depth_usd'] - 12.0) < 1e-9, 'held depth capped at size surviving the hold')
# source check: measure() has no outcome/settlement argument
ok('settle' not in m.measure.__code__.co_varnames, 'no settlement input')
s = m.summarize(rows); ok(s[0.5]['n_markets'] == 1 and s[5.0]['n_with_depth'] == 0, 'summary counts')
print('%d checks passed' % n)
