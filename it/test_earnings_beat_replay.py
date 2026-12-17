import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import earnings_beat_replay as E
n = [0]
def ok(c, m):
    n[0] += 1
    if not c: print('FAIL', m); sys.exit(1)
def row(t, ask, asks, oi=0, cond='c1'): return dict(t=t, oi=oi, best_ask=ask, asks=asks, cond=cond, event='e', title='x')
# walk: strictly below thr, cap respected, 0.50 level excluded
c, s = E.walk([[0.40, 1000], [0.50, 1000]], 200); ok(abs(c - 200) < 1e-9 and abs(s - 500) < 1e-9, 'walk cap')
c, s = E.walk([[0.40, 100], [0.45, 100], [0.50, 100]], 200); ok(abs(c - 85) < 1e-9, 'walk excludes 0.50')
# NO book never used
rs = [row(0, 0.3, [[0.3, 10]], oi=1), row(60, 0.6, [[0.6, 10]], oi=0)]; ok(E.pick_entry(rs) is None, 'NO book ignored, YES at 0.6 no entry')
# hold: price vanishes after delay -> no fill (can fail)
rs = [row(0, 0.3, [[0.3, 10]]), row(60, 0.7, [[0.7, 10]])]; ok(E.pick_entry(rs, 'first', 0)['t'] == 0 and E.pick_entry(rs, 'first', 60) is None, 'hold kills vanished ask')
# pre_report uses end cutoff
rs = [row(0, 0.3, [[0.3, 10]]), row(100, 0.2, [[0.2, 10]])]; ok(E.pick_entry(rs, 'first', 0, end=50)['t'] == 0 and E.pick_entry(rs, 'first', 0)['t'] == 0, 'end cutoff')
# pnl: win +, loss -cost
t = E.trade(row(0, 0.4, [[0.4, 1000]]), True, 0, 200); ok(abs(t['net'] - 300) < 1e-6, 'win pnl')
t = E.trade(row(0, 0.4, [[0.4, 1000]]), False, 0, 200); ok(abs(t['net'] + 200) < 1e-6, 'loss pnl')
t = E.trade(row(0, 0.4, [[0.4, 1000]]), False, 0.05, 200); ok(t['fee'] > 0 and t['net'] < -200, 'fee')
# daycap scales
tr = [dict(t=i, cost=200., shares=500., fee=0., net=10., avg=.4, win=True) for i in range(15)]
cp = E.apply_daycap(tr, 2000); ok(abs(sum(x['cost'] for x in cp) - 2000) < 1e-6, 'daycap')
# PLANTED edge/no-edge: fair prices -> MC2 p not tiny; planted 90% wins at 0.4 -> p tiny
rng = random.Random(3)
edge = [dict(t=i, cost=40., shares=100., fee=0., net=(60. if rng.random() < .9 else -40.), avg=.4, win=True) for i in range(300)]
ok(E.mc2(edge) < 0.01, 'planted edge detected'); ok(E.mc2([dict(t=i, cost=40., shares=100., fee=0., net=-40., avg=.4, win=False) for i in range(300)]) > 0.99, 'planted loser not significant')
print('%d of %d pass' % (n[0], n[0]))

import earnings_beat_replay as E
_rows=[dict(t=1000+60*i,oi=0,best_ask=a,asks=[(a,100)]) for i,a in enumerate([0.6,0.4,0.7,0.45,0.3])]
_end=1000+60*4
print('ok  ' if E.pick_entry(_rows,'cut0.03',0,_end)['t']==1180 else 'FAIL','cut mode: first qualifying row at/after end-0.03h (108 s) = t1180, not the earlier row 1060')
try: E.pick_entry(_rows,'pre_report',0,_end); print('FAIL pre_report not refused')
except ValueError: print('ok   pre_report refused (G1)')
print('ok  ' if E.pick_entry(_rows,'first',0,_end)['t']==1060 else 'FAIL','first mode unchanged')
