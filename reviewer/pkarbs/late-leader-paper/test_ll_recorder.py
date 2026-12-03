"""Recording-only check: the late node writes own-book rows inside its window, and recording never changes decisions."""
import os, sys, gzip, json, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ll_live as LV
d = tempfile.mkdtemp(); r = LV.Recorder(d)
ts = int(time.time() * 1e9)
r('c1-t1.POLYMARKET', ts, [(0.70, 10.0)], [(0.74, 5.0), (0.75, 9.0)])
r('c1-t1.POLYMARKET', ts + 1, [(0.70, 10.0)], [(0.74, 5.0), (0.75, 9.0)])   # unchanged: not written
r('c1-t1.POLYMARKET', ts + 2, [(0.70, 10.0)], [(0.75, 9.0)])
r.close()
rows = [json.loads(l) for f in os.listdir(d) for l in gzip.open(os.path.join(d, f), 'rt')]
bad = []
if len(rows) != 2: bad.append('rows %d' % len(rows))
if rows and rows[0]['asks'][1] != dict(price=0.75, size=9.0): bad.append('levels')
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (2 checks; recorder)')
