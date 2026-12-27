#!/usr/bin/env python3 -I
"""Tests for report_window_replay.py. Each check can fail: a planted edge must be found, a planted null must not, lookahead must be impossible."""
import inspect, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import report_window_replay as m

R = 1_800_000_000.0
def row(t, cond, ask, asks=None, ev='E1', oi=0): return dict(t=t, cond=cond, event=ev, title='x', oi=oi, best_ask=ask, asks=asks if asks is not None else ([[ask, 1000.0]] if ask is not None else []))
def oc(final, rate=0.01, end=R, ev='E1', cond='c1'): return {ev: dict(end=dt_iso(end), markets={cond: dict(final=final, closed=True, rate=rate, delay_s=0)})}
def dt_iso(t):
    import datetime as d; return d.datetime.fromtimestamp(t, d.timezone.utc).isoformat().replace('+00:00', 'Z')
RUN = lambda rows, outc, **k: m.run(rows, outc, lambda ev: m.release_time(ev, outc, None), k.get('delta', 300), lambda mk: k.get('hold', 0), k.get('cap', 200.), k.get('p2l', 1.0), k.get('shift', 0.0))
passed = 0
def check(name, cond):
    global passed
    if not cond: print('FAIL', name); sys.exit(1)
    passed += 1; print('ok  ', name)

# 1 no outcome argument in the entry function (lookahead impossible by signature)
check('pick_entry takes no outcome', not any(w in inspect.signature(m.pick_entry).parameters for w in ('win', 'final', 'outcome', 'outcomes', 'm')))
# 2 flipping the outcome does not change which trades are taken
rows = [row(R + 300 + i, 'c1', 0.30) for i in range(3)]
a, _ = RUN(rows, oc(['1', '0'])); b, _ = RUN(rows, oc(['0', '1']))
check('outcome flip keeps same entry', len(a) == len(b) == 1 and a[0]['t'] == b[0]['t'] and a[0]['avg'] == b[0]['avg'] and a[0]['net'] > 0 > b[0]['net'])
# 3 cheap ask BEFORE R+delta must not be used (pre-report / early prints are not the rule)
rows = [row(R - 600, 'c1', 0.20), row(R + 100, 'c1', 0.20), row(R + 300, 'c1', 0.70)]
t, sk = RUN(rows, oc(['1', '0']))
check('cheap rows before R+delta ignored, ask at R+delta is 0.70 -> no trade', t == [] and sk.get('ask outside band') == 1)
# 4 stale decision row rejected
t, sk = RUN([row(R + 300 + 600, 'c1', 0.30)], oc(['1', '0']))
check('row 10 min after R+delta is too stale', t == [] and sk.get('row too stale') == 1)
# 5 hold: fill against a LATER row, whose ask can differ
rows = [row(R + 300, 'c1', 0.30), row(R + 360, 'c1', 0.45, [[0.45, 1000.0]])]
t, _ = RUN(rows, oc(['1', '0']), hold=60)
check('hold 60s fills at the next row price', len(t) == 1 and abs(t[0]['avg'] - 0.45) < 1e-9)
rows = [row(R + 300, 'c1', 0.30), row(R + 360, 'c1', 0.55, [[0.55, 1000.0]])]
t, sk = RUN(rows, oc(['1', '0']), hold=60)
check('ask moved out of band during hold -> no fill', t == [] and sk.get('ask gone at fill') == 1)
# 6 fee per level, haircut, cap
rows = [row(R + 300, 'c1', 0.30, [[0.30, 100.0], [0.40, 100.0], [0.60, 500.0]])]
t, _ = RUN(rows, oc(['1', '0'], rate=0.01), cap=1000.)
exp_fee = 0.01 * 0.3 * 0.7 * 100 + 0.01 * 0.4 * 0.6 * 100
check('walk stops at 0.50, per-level fee', len(t) == 1 and abs(t[0]['shares'] - 200) < 1e-9 and abs(t[0]['fee'] - exp_fee) < 1e-9 and abs(t[0]['cost'] - 70) < 1e-9)
t2, _ = RUN(rows, oc(['1', '0'], rate=0.01), cap=1000., p2l=1.4)
check('paper-to-live 1.4 divides size', abs(t2[0]['shares'] - 200 / 1.4) < 1e-9 and abs(t2[0]['cost'] - 70 / 1.4) < 1e-9 and abs(t2[0]['net'] - t[0]['net'] / 1.4) < 1e-9)
t3, _ = RUN(rows, oc(['1', '0']), cap=20.)
check('cap respected', abs(t3[0]['cost'] - 20) < 1e-9)
check('band floor LO: ask 0.02 not bought', RUN([row(R + 300, 'c1', 0.02)], oc(['1', '0']))[0] == [])
# 7 unresolved market skipped
o = oc(['0.5', '0.5']); check('unresolved skipped', RUN([row(R + 300, 'c1', 0.30)], o)[1].get('unresolved/no outcome') == 1)
# 8 NO-token rows never used
check('NO-token row ignored', RUN([row(R + 300, 'c1', 0.30, oi=1)], oc(['1', '0']))[0] == [])
# 9 exact release overrides endDate
check('exact release wins', m.release_time('E1', oc(['1', '0']), {'E1': R + 5}) == R + 5 and m.release_time('E1', oc(['1', '0']), None) == R)
# 10 planted edge found, planted null not found (n=300 events)
def world(edge, n=300, seed=7):
    rng = random.Random(seed); rows, outc = [], {}
    for i in range(n):
        ev, c = 'E%d' % i, 'c%d' % i; p = rng.choice([0.2, 0.3, 0.4]); win = (rng.random() < p + edge)
        end = R + i * 86400 * 0.1
        outc[ev] = dict(end=dt_iso(end), markets={c: dict(final=['1', '0'] if win else ['0', '1'], closed=True, rate=0.01, delay_s=0)})
        rows += [row(end + 300, c, p, ev=ev), row(end - 86400 + 300, c, p, ev=ev)]
    return rows, outc
rows, outc = world(0.25); main, _ = RUN(rows, outc); ctrl, _ = RUN(rows, outc, shift=-86400)
check('planted +25pt edge: per-$ > 0.3 and MC2 p < 0.01', m.per_dollar(main) > 0.3 and m.mc2(main, 3000) < 0.01)
g = dict((x[0], x[2]) for x in m.gates(main, ctrl))
check('planted edge in both clocks: G1,G2,G3 pass, G4 (beats control) FAILS', g['G1'] == 'PASS' and g['G2'] == 'PASS' and g['G3'] == 'PASS' and g['G4'].startswith('FAIL'))
rows, outc = world(0.0); main, _ = RUN(rows, outc)
check('planted null: not significant (MC2 p > 0.05 or CI spans 0)', m.mc2(main, 3000) > 0.05 or m.boot_event(main)[0] <= 0)
g = dict((x[0], x[2]) for x in m.gates(main, main))
check('null fails at least one of G2/G3/G6', any(g[k].startswith('FAIL') for k in ('G2', 'G3', 'G6')))
# 11 no control trades -> G4 reported as not evaluable, never silently passed
rng = random.Random(9); rows, outc = [], {}
for i in range(300):
    ev, c = 'E%d' % i, 'c%d' % i; end = R + i * 8640; p = 0.3; win = rng.random() < 0.55
    outc[ev] = dict(end=dt_iso(end), markets={c: dict(final=['1', '0'] if win else ['0', '1'], closed=True, rate=0.01, delay_s=0)})
    rows += [row(end + 300, c, p, ev=ev), row(end - 86400 + 300, c, p, ev=ev)]
main, _ = RUN(rows, outc); g = dict((x[0], x[2]) for x in m.gates(main, []))
check('G4 NOT EVALUABLE without control pairs', g['G4'].startswith('NOT EVALUABLE'))
# 12 day cap
t4 = [dict(t=R + i, cost=200.0, shares=500., fee=0., net=10.0, event='e%d' % i, win=True) for i in range(15)]
check('day cap $2,000 scales to <= 2000', abs(sum(x['cost'] for x in m.apply_daycap(t4, 2000.)) - 2000) < 1e-9)
# 13 halves scored separately and ordered by time
tr = [dict(t=i, cost=1., net=(1. if i < 5 else -1.), shares=1., fee=0., event='e%d' % i, win=True) for i in range(10)]
e, l = m.split_halves(tr); check('halves split by time', m.per_dollar(e) == 1. and m.per_dollar(l) == -1.)
print('%d checks passed' % passed)
