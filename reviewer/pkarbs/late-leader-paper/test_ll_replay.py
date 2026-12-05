"""Planted check for ll_replay.py: (1) replay of a planted recorded run reproduces the known decisions/fills (PASS expected);
(2) a live log that disagrees with the books must FAIL (planted mismatch). PASS or FAIL."""
import json, gzip, os, sys, tempfile, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ll_replay as R
d = tempfile.mkdtemp()
END = 1796400000
U, D = '0xe-111.POLYMARKET', '0xe-222.POLYMARKET'
json.dump([dict(slug='wti-x', cond='0xe', end_s=END, arms=[['B', 600], ['A', 300], ['C', 120]], tokens=[dict(id=U, outcome='Up'), dict(id=D, outcome='Down')])], open(os.path.join(d, 'universe.json'), 'w'))
rows = []
def bk(t, a, asks, bids): rows.append(dict(recv_ms=int(t * 1000), asset=a, cond='0xe', asks=[dict(price=p, size=s) for p, s in asks], bids=[dict(price=p, size=s) for p, s in bids]))
bk(END - 650, '111', [(0.62, 100), (0.63, 300)], [(0.60, 100)]); bk(END - 650, '222', [(0.40, 50)], [(0.37, 50)])
bk(END - 420, '111', [(0.93, 100)], [(0.91, 100)])
bk(END - 180, '111', [(0.29, 100)], [(0.27, 100)]); bk(END - 180, '222', [(0.72, 40)], [(0.70, 40)])
for s in range(650, 0, -5): bk(END - s + 0.001, '222', [(0.40, 50)] if s > 180 else [(0.72, 40)], [(0.37, 50)] if s > 180 else [(0.70, 40)])
with gzip.open(os.path.join(d, 'books-2026120500.jsonl.gz'), 'wt') as f:
    for r in rows: f.write(json.dumps(r) + '\n')
evs, rr = R.load(d)
rep = R.replay(evs, rr)
bad = []
if rep[('wti-x', 'B')]['action'] != 'buy' or abs(rep[('wti-x', 'B')]['qty'] - 200) > 0.01: bad.append('B should buy 200 Up: %s' % rep[('wti-x', 'B')])
if rep[('wti-x', 'A')]['action'] != 'leader bid >= 0.90': bad.append('A should skip: %s' % rep[('wti-x', 'A')])
if rep[('wti-x', 'C')]['action'] != 'buy' or abs(rep[('wti-x', 'C')]['qty'] - 20) > 0.01: bad.append('C should buy 20 Down: %s' % rep[('wti-x', 'C')])
live_ok = {k: dict(v) for k, v in rep.items()}
if R.compare(live_ok, rep): bad.append('identical live must PASS')
live_bad = {k: dict(v) for k, v in rep.items()}; live_bad[('wti-x', 'A')]['action'] = 'buy'; live_bad[('wti-x', 'A')]['leader'] = 'Up'
live_bad[('wti-x', 'C')]['qty'] = 35.0
b = R.compare(live_bad, rep)
if len(b) != 2: bad.append('planted mismatches must FAIL (2 expected): %s' % b)
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (5 checks: replay reproduces planted decisions/fills; parity catches a decision and a fill mismatch)'); sys.exit(1 if bad else 0)
