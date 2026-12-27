"""Planted test for mece_rescore.py. Expected P&L is derived independently by cash accounting. Prints PASS or FAIL list (each check can fail)."""
import csv, gzip, json, os, tempfile
import mece_rescore as R
bad = []
def ck(c, m):
    if not c: bad.append(m)
def gm(cond, tok_yes, v_no_tok, start):
    return dict(closed=True, clobTokenIds=json.dumps([cond + 'Y', cond + 'N']), outcomePrices=json.dumps(['0' if v_no_tok else '1', '1' if v_no_tok else '0']), gameStartTime=start)
SETTLE = {'a': 1, 'b': 0, 'c': 1, 'd': 1, 'e': 1, 'f': 0}      # NO value per leg market
BASE = 1_764_000_000
START = __import__('datetime').datetime.fromtimestamp(BASE + 1000, __import__('datetime').timezone.utc).strftime('%Y-%m-%d %H:%M:%S+00')
def stub(c):
    s = None if c in ('d', 'e', 'f') else START                   # set 2 (d,e,f) has no start time -> UNKNOWN
    return gm(c, None, SETTLE[c], s) if s else {k: v for k, v in gm(c, None, SETTLE[c], 'x').items() if k != 'gameStartTime'}
d = tempfile.mkdtemp(); p = os.path.join(d, 'f.csv')
rows = [  # sid, cond, q, px, side, ts(s)
    ('MECE-000', 'a', 10, .6, 'BUY', 900), ('MECE-000', 'b', 10, .6, 'BUY', 900.1), ('MECE-000', 'c', 10, .6, 'BUY', 900.2),            # pregame, balanced
    ('MECE-001', 'a', 10, .6, 'BUY', 1100), ('MECE-001', 'b', 10, .6, 'BUY', 1100.1), ('MECE-001', 'c', 4, .6, 'BUY', 1100.2),              # in-play, uneven
    ('MECE-001', 'a', 6, .5, 'SELL', 1101), ('MECE-001', 'b', 6, .1, 'SELL', 1101.1),
    ('MECE-002', 'd', 5, .7, 'BUY', 1200), ('MECE-002', 'e', 5, .7, 'BUY', 1200.1), ('MECE-002', 'f', 5, .7, 'BUY', 1200.2)]               # no start time
w = csv.writer(open(p, 'w', newline='')); w.writerow(['strategy_id', 'instrument_id', 'filled_qty', 'avg_px', 'commissions', 'side', 'ts_last'])
for sid, c, q, px, sd, t in rows:
    w.writerow([sid, '%s-%sN.POLYMARKET' % (c, c), q, px, "['0.00 USDC']", sd, int((BASE + t) * 1e9)])
del w
def stub2(c):
    m = stub(c); m['clobTokenIds'] = json.dumps([c + 'Y', c + 'N']); return m
import settle as S
S.settle_value = lambda m, tok: (float(json.loads(m['outcomePrices'])[json.loads(m['clobTokenIds']).index(tok)]) if m else None)
fires = R.score(R.make_fires(R.load_fills([p])), gamma=stub2)
by = {f['sid']: f for f in fires}
def cash(sid):
    f = by[sid]; tot = 0.0; net = {}
    for r in f['buys']: tot -= r['q'] * r['px']; net[r['cond']] = net.get(r['cond'], 0) + r['q']
    for r in f['sells']: tot += r['q'] * r['px']; net[r['cond']] = net.get(r['cond'], 0) - r['q']
    return tot + sum(q * SETTLE[c] for c, q in net.items())
ck(len(fires) == 3, 'three fires %d' % len(fires))
for sid in ('MECE-000', 'MECE-001', 'MECE-002'):
    ck(abs(by[sid]['pnl'] - cash(sid)) < 1e-9, 'pnl %s %s vs %s' % (sid, by[sid]['pnl'], cash(sid)))
ck(by['MECE-000']['phase'] == 'PREGAME' and by['MECE-001']['phase'] == 'INPLAY' and by['MECE-002']['phase'] == 'UNKNOWN', 'phases %s' % {k: v['phase'] for k, v in by.items()})
ck(by['MECE-000']['balanced'] and not by['MECE-001']['balanced'], 'balanced flags')
ck(by['MECE-001']['sold'] == 12, 'sold shares')
buyonly = -(10*.6 + 10*.6 + 4*.6) + 10*1 + 4*1       # what a SELL-as-buy scorer would see for MECE-001 buys without sells
ck(abs(by['MECE-001']['pnl'] - buyonly) > 0.5, 'SELL handling must change the P&L (else the planted case does not test it)')
v = R.variants(fires)
ck(v['A_no_inplay_buys']['fires'] == 1 and abs(v['A_no_inplay_buys']['pnl'] - cash('MECE-000')) < 1e-6, 'variant A %s' % v['A_no_inplay_buys'])
ck(v['phase_INPLAY']['fires'] == 1 and v['phase_UNKNOWN']['fires'] == 1, 'UNKNOWN kept apart from pre-game')
ck(abs(v['ALL']['pnl'] - sum(cash(s) for s in by)) < 1e-6, 'ALL total')
ck(v['B_all_legs_equal_HINDSIGHT']['fires'] == 2, 'variant B keeps the two balanced fires')
# open market -> OPEN, not scored
g2 = lambda c: dict(stub2(c), closed=False) if c == 'a' else stub2(c)
S.settle_value = lambda m, tok: None if not m.get('closed') else float(json.loads(m['outcomePrices'])[json.loads(m['clobTokenIds']).index(tok)])
f2 = R.score(R.make_fires(R.load_fills([p])), gamma=g2)
ck(sum(f['open'] for f in f2) == 2 and sum(f['pnl'] is None for f in f2) == 2, 'open legs not scored')
# variant C with planted books: fire MECE-000 deep on every leg, MECE-001 thin on leg c
S.settle_value = lambda m, tok: (float(json.loads(m['outcomePrices'])[json.loads(m['clobTokenIds']).index(tok)]) if m else None)
uni = os.path.join(d, 'universe.json')
json.dump(dict(mece=[dict(legs=[dict(no_id='%s-%sN.POLYMARKET' % (c, c)) for c in 'abc']), dict(legs=[dict(no_id='%s-%sN.POLYMARKET' % (c, c)) for c in 'abc']),
                     dict(legs=[dict(no_id='%s-%sN.POLYMARKET' % (c, c)) for c in 'def'])]), open(uni, 'w'))
dec = os.path.join(d, 'decisions.jsonl')
with open(dec, 'w') as fh:
    fh.write(json.dumps(dict(strategy='MECE-000', t=BASE+900.0, legs=3, shares=10, asks=[.6, .6, .6])) + '\n')
    fh.write(json.dumps(dict(strategy='MECE-001', t=BASE+1100.0, legs=3, shares=10, asks=[.6, .6, .6])) + '\n')
    fh.write(json.dumps(dict(strategy='MECE-002', t=BASE+1200.0, legs=3, shares=5, asks=[.7, .7, .7])) + '\n')
bk = os.path.join(d, 'books-1.jsonl.gz')
with gzip.open(bk, 'wt') as fh:
    def b(t, c, sz, px):
        fh.write(json.dumps(dict(recv_ms=int(t * 1000), asset=c + 'N', cond=c, bids=[], asks=[dict(price=px, size=sz)])) + '\n')
    for c in 'abc': b(BASE+800, c, 100, .6)                 # fire 0: depth 100 each, unchanged since 800
    for c, sz in (('a', 100), ('b', 100), ('c', 12)): b(BASE+1099.5, c, sz, .6)   # fire 1: leg c only 12, changed 0.5 s before
    for c in 'def': b(BASE+1000, c, 6, .7)                  # fire 2: depth 6 = 1.2 x shares
books = R.load_books(os.path.join(d, 'books-*.jsonl.gz'))
fires = R.score(R.make_fires(R.load_fills([p])), gamma=stub2)
R.attach_decisions(fires, [dec], json.load(open(uni))['mece'], books)
v = R.variants(fires, (1, 2), (0, 5))
ck(v['C_k1_age0']['fires'] == 3, 'k1 age0 keeps all (depth >= shares everywhere): %s' % v['C_k1_age0'])
ck(v['C_k2_age0']['fires'] == 1 and abs(v['C_k2_age0']['pnl'] - cash('MECE-000')) < 1e-6, 'k2 drops the thin in-play fire and the 1.2x fire: %s' % v['C_k2_age0'])
ck(v['C_k1_age5']['fires'] == 2, 'age 5 drops the fire whose book changed 0.5 s before: %s' % v['C_k1_age5'])
ck(by['MECE-001'] is not None and next(f for f in fires if f['sid'] == 'MECE-001')['zero_fill_legs'] == 0, 'zero_fill_legs counted')
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (%d checks)' % 17)
