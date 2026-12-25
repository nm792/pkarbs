#!/usr/bin/env python3 -I
"""PK-089: PK-088 restated counting ONLY shares resting in the recorded ask levels at the fill instant.
Independent of own_pickoff.walk: re-reads the raw rows, rebuilds each fill level by level and FAILS (exit 1) if any
fill takes more shares than the recorded size of a level, spends over $200, or uses a price at or above 0.95.
Nothing beyond the recorded top 3 levels is assumed to fill; an order that runs out of recorded asks stops there
(the unspent part of the $200 earns $0). Paper only, no orders. Latency L is an input, not a measurement.
Run: python3 -I depth_capped.py DATA spec.json out_ts.json result.json"""
import sys, os, json, gzip, glob

ORDER, MAXP, FEE, LATS = 200.0, 0.95, 0.05, (100, 500, 1000)


def book_at(rows, asset, T):
    """Last recorded row of `asset` with ts <= T (ties: later in file)."""
    best = None
    for r in rows:
        if r['asset'] == asset and r['ts'] <= T and (best is None or r['ts'] >= best['ts']):
            best = r
    return best


def capped_fill(asks, order=ORDER, maxp=MAXP, fee=FEE):
    """asks: [(price, size)]. Buy cheapest first, never more than `size` at a level, never more than $order in total."""
    took = []; spent = 0.0
    for p, size in sorted(asks):
        if p >= maxp or order - spent <= 1e-9: break
        t = min(size, (order - spent) / p); took.append((p, t, size)); spent += p * t
    sh = sum(t for _, t, _ in took); f = sum(fee * p * (1 - p) * t for p, t, _ in took)
    return {'levels': took, 'shares': sh, 'cost': spent, 'fee': f, 'pnl': sh - spent - f,
            'recorded_shares_below_maxp': sum(s for p, s in asks if p < maxp), 'unspent': order - spent}


def check(fl, order=ORDER, maxp=MAXP):
    for p, t, size in fl['levels']:
        assert t <= size + 1e-9, 'took %s of %s recorded at %s' % (t, size, p)
        assert p < maxp, 'price %s at or above cap' % p
    assert fl['cost'] <= order + 1e-6, 'spent %s' % fl['cost']
    assert fl['shares'] <= fl['recorded_shares_below_maxp'] + 1e-9


def build(data, spec, out):
    res = {'fills': [], 'events': {}}; cache = {}
    for e in spec:
        res['events'][e['event']] = {'class': e['event_class'], 'scored': 0, 'paying': 0, 'pnl': {str(L): 0.0 for L in LATS},
                                     'cost': {str(L): 0.0 for L in LATS}, 'shares': {str(L): 0.0 for L in LATS}}
    sp = {e['event']: e for e in spec}
    for r in out['rows']:
        e = sp[r['event']]
        if e.get('invalid_reason') or r.get('result') != 'SCORED': continue
        ev = res['events'][r['event']]; ev['scored'] += 1
        folder = os.path.join(data, e['folder'])
        if folder not in cache:
            rows = []
            for f in sorted(glob.glob(os.path.join(folder, 'books-*.jsonl.gz'))):
                with gzip.open(f, 'rt') as fh: rows += [json.loads(l) for l in fh if l.strip()]
            cache[folder] = (rows, {m['cond']: m for m in map(json.loads, open(os.path.join(folder, 'markets.jsonl')))})
        rows, mk = cache[folder]; tok = mk[r['cond']]['tokens'][0 if r['winner'] == 'Yes' else 1]
        per = {}
        for L in LATS:
            b = book_at(rows, tok, e['release_ms'] + L)
            fl = capped_fill([(float(x['price']), float(x['size'])) for x in (b['asks'] if b else [])]); check(fl)
            fl['book_row_ts_rel_ms'] = (b['ts'] - e['release_ms']) if b else None; per[str(L)] = fl
        if not any(per[k]['shares'] > 0 for k in per): continue
        ev['paying'] += 1
        for k in per:
            for a in ('pnl', 'cost', 'shares'): ev[a][k] += per[k][a]
        res['fills'].append({'event': r['event'], 'market': mk[r['cond']]['q'], 'winner': r['winner'], 'lat': per})
    evs = res['events'].values(); ns = sum(1 for v in evs if v['scored']); nm = sum(v['scored'] for v in evs); npay = sum(v['paying'] for v in evs)
    res['total'] = {'releases_scored': ns, 'releases_paying': sum(1 for v in evs if v['paying']), 'markets_scored': nm, 'markets_paying': npay}
    for L in map(str, LATS):
        t = sum(v['pnl'][L] for v in evs); c = sum(v['cost'][L] for v in evs)
        res['total'][L] = {'pnl': t, 'pnl_per_scored_release': t / ns, 'pnl_per_scored_market': t / nm, 'pnl_per_paying_market': t / npay if npay else 0.0,
                           'cost': c, 'shares': sum(v['shares'][L] for v in evs), 'fills_with_shares': sum(1 for f in res['fills'] if f['lat'][L]['shares'] > 0),
                           'losing_fills': sum(1 for f in res['fills'] if f['lat'][L]['pnl'] < 0),
                           'fills_stopped_by_depth': sum(1 for f in res['fills'] if f['lat'][L]['shares'] > 0 and f['lat'][L]['unspent'] > 1e-6),
                           'dollars_unspent_no_recorded_ask': sum(f['lat'][L]['unspent'] for f in res['fills'] if f['lat'][L]['shares'] > 0)}
    return res


if __name__ == '__main__':
    data, spec_p, out_p, res_p = sys.argv[1:5]
    res = build(data, json.load(open(spec_p)), json.load(open(out_p))); json.dump(res, open(res_p, 'w'), indent=1)
    print(json.dumps(res['total'], indent=1))
    for k, v in res['events'].items():
        if v['scored']: print('%-28s scored %2d paying %d pnl %s cost %s' % (k, v['scored'], v['paying'], [round(v['pnl'][str(L)], 2) for L in LATS], [round(v['cost'][str(L)], 2) for L in LATS]))
