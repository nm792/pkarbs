#!/usr/bin/env python3 -I
"""PK-088: one table over EVERY own-recorded release (own_pickoff.py output), with depth flags and the latency budget.
Reads out json from own_pickoff.py plus the raw rows (to list the ask levels each fill used). Paper only, no orders.
depth_limited = every recorded ask level below MAXP was taken before the $200 was spent (top 3 levels only are recorded,
so a deeper book could change that fill either way).
budget_ms = stale_gone_ms - ACK_MS: time left for the print to reach us if our send-to-ack equals a prior measured value
(ACK_MED 206 ms, ACK_P90 1,281 ms, n = 30 orders 21-22 Oct 2026, NOT at a release). Negative = does not fit at that ack."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import own_pickoff as P
ACK_MED, ACK_P90 = 206, 1281


def fill_levels(asks, order=P.ORDER, maxp=P.MAXP):
    """Levels a $order taker buy uses. Returns (used [(price, shares_taken, size)], n_levels_below_maxp, depth_limited)."""
    used = []; left = order
    for p, sz in asks:
        if p >= maxp or left <= 1e-12: break
        t = min(sz, left / p); left -= t * p; used.append((p, round(t, 2), sz))
    return used, len([1 for p, _ in asks if p < maxp]), left > 1e-6


def budget(stale_gone_ms):
    if stale_gone_ms is None: return None
    return {'at_ack_median': stale_gone_ms - ACK_MED, 'at_ack_p90': stale_gone_ms - ACK_P90}


def build(data, spec, out):
    fills = []; events = {}; invalid = {e['event']: e['invalid_reason'] for e in spec if e.get('invalid_reason')}
    cache = {}
    for e in spec:
        events[e['event']] = {'class': e['event_class'], 'markets': 0, 'scored': 0, 'paying': 0, 'not_scored': {},
                              'pnl': {str(L): 0.0 for L in P.LATS}, 'pnl_not_depth_limited': {str(L): 0.0 for L in P.LATS}, 'stale_gone_ms': []}
    for r in out['rows']:
        ev = events[r['event']]; ev['markets'] += 1
        inv = invalid.get(r['event'])
        if inv:
            ev['not_scored']['INVALID'] = ev['not_scored'].get('INVALID', 0) + 1; ev['invalid_reason'] = inv; continue
        if r.get('result') != 'SCORED':
            k = (r.get('result') or '?').split(' (')[0]; ev['not_scored'][k] = ev['not_scored'].get(k, 0) + 1; continue
        ev['scored'] += 1
        if not any(r['lat'][str(L)]['shares_200'] > 0 for L in P.LATS): continue
        ev['paying'] += 1
        e = [x for x in spec if x['event'] == r['event']][0]; folder = os.path.join(data, e['folder'])
        if folder not in cache:
            cache[folder] = (P.by_asset(P.load_rows(folder), out['params']['basis']),
                             {m['cond']: m for m in map(json.loads, open(os.path.join(folder, 'markets.jsonl')))})
        ba, mk = cache[folder]; m = mk[r['cond']]; s = ba[m['tokens'][0 if r['winner'] == 'Yes' else 1]]
        f = {'event': r['event'], 'class': e['event_class'], 'market': m['q'], 'winner': r['winner'], 'pre_best_ask': r['pre_best_ask'],
             'pre_row_age_ms': r['pre_row_age_ms'], 'stale_gone_ms': r['stale_gone_ms'], 'budget_ms': budget(r['stale_gone_ms']), 'lat': {}}
        if r['stale_gone_ms'] is not None: ev['stale_gone_ms'].append(r['stale_gone_ms'])
        for L in P.LATS:
            d = r['lat'][str(L)]; used, nb, lim = fill_levels(P.levels(P.state_at(s, e['release_ms'] + L), 'asks'))
            f['lat'][str(L)] = {'shares': d['shares_200'], 'avg': d['avg_price_200'], 'cost': d['cost_200'], 'fee': d['fee_200'], 'pnl': d['pnl_settle_200'],
                                'pnl_exit_10s': d['exit']['10000']['pnl_200'], 'unsold_10s': d['exit']['10000']['unsold_shares'],
                                'levels_used': len(used), 'levels_below_maxp': nb, 'depth_limited': lim, 'levels': used}
            ev['pnl'][str(L)] += d['pnl_settle_200']
            if not lim: ev['pnl_not_depth_limited'][str(L)] += d['pnl_settle_200']
        fills.append(f)
    tot = {'releases_in_spec': len(spec), 'releases_scored': sum(1 for v in events.values() if v['scored']),
           'releases_paying': sum(1 for v in events.values() if v['paying']), 'markets': sum(v['markets'] for v in events.values()),
           'markets_scored': sum(v['scored'] for v in events.values()), 'markets_paying': sum(v['paying'] for v in events.values()),
           'pnl': {str(L): sum(v['pnl'][str(L)] for v in events.values()) for L in P.LATS},
           'pnl_not_depth_limited': {str(L): sum(v['pnl_not_depth_limited'][str(L)] for v in events.values()) for L in P.LATS},
           'cost': {str(L): sum(f['lat'][str(L)]['cost'] for f in fills) for L in P.LATS},
           'fee': {str(L): sum(f['lat'][str(L)]['fee'] for f in fills) for L in P.LATS}}
    return {'params': out['params'], 'ack_ms_prior': {'median': ACK_MED, 'p90': ACK_P90, 'n': 30, 'note': '21-22 Oct 2026, not at a release'},
            'total': tot, 'events': events, 'fills': fills}


if __name__ == '__main__':
    data, spec_p, out_p, rep_p = sys.argv[1:5]
    rep = build(data, json.load(open(spec_p)), json.load(open(out_p)))
    json.dump(rep, open(rep_p, 'w'), indent=1)
    t = rep['total']; print(json.dumps(t))
    for k, v in rep['events'].items():
        print('%-28s %-18s mkts %2d scored %2d paying %d  pnl %s  nolim %s  gone %s  %s' % (k, v['class'], v['markets'], v['scored'], v['paying'],
              [round(v['pnl'][str(L)], 2) for L in P.LATS], [round(v['pnl_not_depth_limited'][str(L)], 2) for L in P.LATS], v['stale_gone_ms'], v['not_scored']))
    for f in rep['fills']:
        print(f['event'], '|', f['market'], f['winner'], 'pre', f['pre_best_ask'], 'age', f['pre_row_age_ms'], 'gone', f['stale_gone_ms'], f['budget_ms'])
        for L in P.LATS:
            y = f['lat'][str(L)]; print('   L%d sh %.1f avg %s cost %.2f fee %.2f pnl %.2f exit10 %.2f lv %d/%d lim %s %s' % (L, y['shares'], None if y['avg'] is None else round(y['avg'], 4), y['cost'], y['fee'], y['pnl'], y['pnl_exit_10s'], y['levels_used'], y['levels_below_maxp'], y['depth_limited'], y['levels']))
