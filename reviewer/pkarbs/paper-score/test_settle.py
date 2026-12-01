import csv, os, tempfile, settle as S
bad = []
mk = {'c1': dict(closed=True, clobTokenIds='["t1","t2"]', outcomePrices='["1","0"]'), 'c2': dict(closed=False, clobTokenIds='["u1","u2"]', outcomePrices='["0.5","0.5"]')}
S.gamma_market = lambda c: mk[c]
d = tempfile.mkdtemp(); p = os.path.join(d, 'f.csv')
w = csv.writer(open(p, 'w', newline='')); w.writerow(['strategy_id', 'instrument_id', 'filled_qty', 'avg_px', 'commissions'])
w.writerow(['LATE-000', 'c1-t1.POLYMARKET', '100', '0.60', "['0.24 USDC']"]); w.writerow(['LATE-001', 'c1-t2.POLYMARKET', '50', '0.30', "['0.10 USDC']"])
w.writerow(['MECE-003', 'c2-u2.POLYMARKET', '10', '0.80', '[]']); del w
import io, contextlib
o = io.StringIO()
with contextlib.redirect_stdout(o): S.main(p, 'x')
import json
r = {j['family']: j for j in map(json.loads, o.getvalue().split('\n')[:-1])}
if abs(r['LATE']['pnl'] - (100 * 0.4 - 0.24 + 50 * -0.3 - 0.10)) > 1e-6: bad.append('LATE pnl %s' % r['LATE'])
if r['LATE']['settled'] != 2 or r['LATE']['wins'] != 1: bad.append('LATE counts')
if r['MECE']['open'] != 1 or r['MECE']['settled'] != 0 or r['MECE']['pnl'] != 0: bad.append('open market not scored')
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (3 checks)')
