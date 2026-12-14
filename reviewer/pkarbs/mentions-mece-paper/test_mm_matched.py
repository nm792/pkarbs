"""Planted checks for mm_matched and mm_fill_rate (each can fail). Run: python3 test_mm_matched.py"""
import sys, gzip, json, os, tempfile
import mm_core as M, mm_matched as X, mm_fill_rate as R
bad = []; N = [0]
def ck(c, m):
    N[0] += 1
    if not c: bad.append(m)
L = [(0.80, 40, 0.0), (0.60, 40, 0.0), (0.50, 40, 0.0)]          # sum 1.90 < 2
# sizing: margin 2 halves the thinnest leg; margin 1 equals the parent rule
ck(X.matched_fire(L, margin=2.0)[0] == 20, 'margin 2 -> 20 of 40: %s' % (X.matched_fire(L, margin=2.0),))
ck(X.matched_fire(L, margin=1.0)[0] == M.mece_fire(L)[0] == 40, 'margin 1 equals parent size')
ck(X.matched_fire([(0.8, 40, 0), (0.6, 9, 0), (0.5, 40, 0)], margin=2.0) is None, 'thin leg 9/2=4 < 5 sh -> no fire')
ck(X.matched_fire([(0.8, 400, 0), (0.6, 400, 0), (0.5, 400, 0)], margin=2.0)[0] == 105, '$200 cap still binds (105)')
ck(X.matched_fire([(0.9, 40, 0), (0.6, 40, 0), (0.5, 40, 0)]) is None, 'sum 2.00 -> no edge -> no fire')
ck(X.matched_fire(L[:2]) is None, 'two legs -> None')
ck(X.matched_fire([(0.8, 40, 0), (None, None, 0), (0.5, 40, 0)]) is None, 'missing ask -> None')
ck(X.matched_fire(L, margin=0.5) is None, 'margin < 1 refused')
# classification and excess
ck(X.classify([20, 20, 20], 20) == 'balanced' and X.classify([20, 20, 12], 20) == 'short' and X.classify([0, 0, 0], 20) == 'zero', 'classify')
ck(X.excess([20, 20, 12]) == [8, 8, 0] and X.excess([0, 20, 20]) == [0, 20, 20], 'excess = fill - min fill')
# order type: IOC fills partially, FOK all or nothing
ck(X.leg_fill('IOC', 20, 12) == 12 and X.leg_fill('FOK', 20, 12) == 0 and X.leg_fill('FOK', 20, 20) == 20 and X.leg_fill('IOC', 20, 99) == 20, 'leg_fill IOC vs FOK')
# replay on planted books: one set, book of leg c shrinks 40 -> 18 inside the hold
d = tempfile.mkdtemp()
def rec(asset, ms, ask_px, ask_sz):
    return dict(recv_ms=ms, asset=asset, cond='c' + asset, bids=[dict(price=0.01, size=100)], asks=[dict(price=ask_px, size=ask_sz)])
rows = [rec('A', 1000, 0.80, 40), rec('B', 1000, 0.60, 40), rec('C', 1000, 0.50, 40), rec('C', 1100, 0.50, 18),
        rec('A', 5000, 0.80, 40), rec('B', 5000, 0.60, 40), rec('C', 5000, 0.50, 40)]
with gzip.open(os.path.join(d, 'books-2026121405.jsonl.gz'), 'wt') as g:
    for r in rows: g.write(json.dumps(r) + '\n')
sets = [dict(slug='s', legs=[dict(no_id='c%s-%s.POLYMARKET' % (x, x), fee=0.0) for x in 'ABC'])]
res = {(r['margin'], r['order']): r for r in R.replay(sets, R.load_books(d), 250, (1.0, 2.0))}
ck(res[(1.0, 'IOC')]['short'] == 1 and res[(1.0, 'IOC')]['balanced'] == 0, 'margin 1 IOC: leg c shrinks to 18 -> short: %s' % (res[(1.0, 'IOC')],))
ck(res[(1.0, 'FOK')]['zero'] == 0 and res[(1.0, 'FOK')]['short'] == 1, 'margin 1 FOK: c fills 0, a,b fill 40 -> short, not zero: %s' % (res[(1.0, 'FOK')],))
ck(res[(2.0, 'FOK')]['short'] == 1, 'margin 2: sh 20 > 18 left on c -> FOK short (margin too small is detected): %s' % (res[(2.0, 'FOK')],))
res3 = {(r['margin'], r['order']): r for r in R.replay(sets, R.load_books(d), 250, (3.0,))}
ck(res3[(3.0, 'FOK')]['balanced'] == 1 and res3[(3.0, 'FOK')]['balanced_share'] == 1.0, 'margin 3: sh 13 <= 18 -> balanced: %s' % (res3[(3.0, 'FOK')],))
ck(res3[(3.0, 'IOC')]['balanced'] == 1, 'margin 3 IOC balanced too')
# hold shorter than the book move (50 ms < 100 ms): nothing changed yet -> margin 1 balanced
r50 = R.replay(sets, R.load_books(d), 50, (1.0,))
ck([x for x in r50 if x['order'] == 'FOK'][0]['balanced'] == 1, 'hold 50 ms sees the old book -> balanced')
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (%d checks)' % N[0]); sys.exit(1 if bad else 0)
