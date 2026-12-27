#!/usr/bin/env python3 -I
"""PK-078: stale-quote pickoff after macro and KPI releases, measured on MarketLens (ML) millisecond books.
Offline, read-only, paper numbers only. No orders, no keys.

WHY THIS CAN GIVE A USABLE ANSWER: ML rows carry the exchange timestamp in ms, so the book at R+100 ms, R+500 ms and R+1 s
is observable. The stale price is known to die in about 1 s (PK-075), so second- or minute-level data cannot answer.

INPUT
  releases CSV: event, event_class, outcome, condition_id, path (ML jsonl.gz), release_ms, release_source, usable (1/0), note
  winners JSON: {condition_id: "Yes"|"No"|null}  the outcome the PRINT implies. Used to choose the token to buy and to score.
  ML file: first row type=base (full book at window start), then snapshot / delta / trade rows in exchange order.
           Prices are for the YES token only. BUY = bid side, SELL = ask side. t = exchange ms.

RULES (frozen before the run; none uses anything known after the entry instant)
  R            = release instant from a source independent of the book (release_source says which).
  winner       = the outcome the print implies, known at R. Buy only the winner's token.
  own book     = only the YES token's own ask ladder is priced. If the winner is NO the market is reported as
                 "NO token book not in ML" and gets no $; a NO ladder derived from YES bids is shown as a cross-check only.
  stale ask    = an ask on the winner's token below MAXP (0.95) that was already resting at R - 1 ms.
  (a) lifetime = ms from R until (i) the first trade or best-ask change on the token, (ii) the last pre-release stale ask is gone.
  (b) size     = shares and $ (price x size) of stale asks at R - 1 ms, and what is still there at each latency.
  (c) taker    = at R + L (L = 100, 500, 1000 ms) buy from the book state at that ms: a fixed $200 order walking the ladder
                 below MAXP, and separately the whole ladder below MAXP. Fee = FEE_RATE * p * (1 - p) per share per level.
                 P&L = shares x $1 - cost - fee (the winner pays $1).
  Queue and our own latency are NOT modelled: L is an assumed latency, so every $ is "executability UNMEASURED".
"""
import sys, os, json, gzip, csv, argparse

LAT_MS = (100, 500, 1000)
MAXP = 0.95
FEE_RATE = 0.05
ORDER_USD = 200.0


def load_events(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt') as f:
        return [json.loads(l) for l in f if l.strip()]


def ev_time(e):
    return e['book']['as_of'] if e['type'] == 'base' else e['t']


def replay(events, query_ms):
    """Book state (bids desc, asks asc) from the last row with time <= each query ms. Rows at exactly the query ms are included."""
    bids, asks, out = {}, {}, {}
    qs = sorted(set(query_ms)); qi = 0

    def st():
        return (sorted(bids.items(), reverse=True), sorted(asks.items()))
    for e in events:
        if e.get('type') not in ('base', 'snapshot', 'delta'):
            continue
        t = ev_time(e)
        while qi < len(qs) and qs[qi] < t:
            out[qs[qi]] = st(); qi += 1
        if e['type'] in ('base', 'snapshot'):
            b = e['book'] if e['type'] == 'base' else e
            bids = {float(x['price']): float(x['size']) for x in b.get('bids', [])}
            asks = {float(x['price']): float(x['size']) for x in b.get('asks', [])}
        else:
            side = bids if e['side'] == 'BUY' else asks
            p, s = float(e['price']), float(e['size'])
            if s <= 0:
                side.pop(p, None)
            else:
                side[p] = s
    while qi < len(qs):
        out[qs[qi]] = st(); qi += 1
    return out


def stale(asks, maxp=MAXP):
    return [(p, s) for p, s in asks if p < maxp]


def usd(levels):
    return sum(p * s for p, s in levels)


def walk(asks, spend, rate=FEE_RATE, maxp=MAXP):
    """Buy up the ask ladder below maxp, spending at most `spend` dollars (None = take every level). Returns cost, shares, fee."""
    left = float('inf') if spend is None else spend
    cost = sh = fee = 0.0
    for p, s in asks:
        if p >= maxp or left <= 1e-12:
            break
        t = min(s, left / p)
        if t <= 0:
            continue
        left -= t * p; cost += t * p; sh += t; fee += rate * p * (1 - p) * t
    return cost, sh, fee


def survive(pre, now):
    """Of the pre-release stale levels, the size still resting at the same price now."""
    cur = dict(now)
    return [(p, min(s, cur.get(p, 0.0))) for p, s in pre if cur.get(p, 0.0) > 0]


def lifetimes(events, r_ms, pre_asks, horizon_ms=600000, maxp=MAXP):
    """ms after R of: first trade; first best-ask change; last pre-release stale ask gone. None = not within the data."""
    first_trade = first_best = gone = None
    pre_stale = dict(stale(pre_asks, maxp))
    asks = dict(pre_asks)
    pre_best = min(asks) if asks else None
    last_t = r_ms
    for e in events:
        if e['type'] == 'base':
            continue
        t = e['t']
        if t < r_ms:
            continue
        if t > r_ms + horizon_ms:
            break
        last_t = t
        if e['type'] == 'trade':
            if first_trade is None:
                first_trade = t - r_ms
            continue
        if e['type'] == 'snapshot':
            asks = {float(x['price']): float(x['size']) for x in e.get('asks', [])}
        elif e['side'] == 'SELL':
            p, s = float(e['price']), float(e['size'])
            if s <= 0:
                asks.pop(p, None)
            else:
                asks[p] = s
        else:
            continue
        best = min(asks) if asks else None
        if first_best is None and best != pre_best:
            first_best = t - r_ms
        if gone is None and pre_stale and not any(p in asks for p in pre_stale):
            gone = t - r_ms
    return {'first_trade_ms': first_trade, 'first_best_ask_change_ms': first_best, 'stale_gone_ms': gone, 'data_to_ms': last_t - r_ms}


def ceiling(events, rate=FEE_RATE, maxp=MAXP):
    """Timing-free CEILING on the YES token: the largest take-every-ask-below-MAXP profit at any instant in the file, if YES wins.
    Uses hindsight on purpose. It is a bound on size, never a result: it answers "could this market pay anything at all?"."""
    asks, best, best_t = {}, 0.0, None
    for e in events:
        if e['type'] == 'trade':
            continue
        if e['type'] in ('base', 'snapshot'):
            b = e['book'] if e['type'] == 'base' else e
            asks = {float(x['price']): float(x['size']) for x in b.get('asks', [])}
        elif e['side'] == 'SELL':
            p, s = float(e['price']), float(e['size'])
            if s <= 0:
                asks.pop(p, None)
            else:
                asks[p] = s
        else:
            continue
        c, sh, f = walk(sorted(asks.items()), None, rate, maxp)
        if sh - c - f > best:
            best, best_t = sh - c - f, ev_time(e)
    return best, best_t


def score_market(events, r_ms, winner, lats=LAT_MS, order_usd=ORDER_USD, rate=FEE_RATE, maxp=MAXP):
    first, last = ev_time(events[0]), max(ev_time(e) for e in events)
    out = {'data_from_ms_rel': first - r_ms, 'data_to_ms_rel': last - r_ms}
    if not (first <= r_ms - 1 and last >= r_ms + max(lats)):
        out['result'] = 'NOT COVERED (ML data does not span R-1 ms to R+%d ms)' % max(lats); return out
    if winner not in ('Yes', 'No'):
        out['result'] = 'NO WINNER MAPPED'; return out
    q = {'pre': r_ms - 1}
    for L in lats:
        q[L] = r_ms + L
    st = replay(events, q.values())
    pre_bids, pre_asks = st[q['pre']]
    out.update(winner=winner, pre_best_bid=pre_bids[0][0] if pre_bids else None, pre_best_ask=pre_asks[0][0] if pre_asks else None)
    if winner == 'No':
        # own NO book is not in ML. Cross-check only: NO ask ladder implied by YES bids. Never summed into totals.
        der = lambda bids: sorted((round(1 - p, 6), s) for p, s in bids)
        out['result'] = 'NO token book not in ML (YES-token books only)'
        out['derived_no_crosscheck'] = {str(L): {'stale_usd': usd(stale(der(st[q[L]][0]), maxp)),
                                                'pnl_200': (lambda c, s, f: s - c - f)(*walk(der(st[q[L]][0]), order_usd, rate, maxp))} for L in lats}
        out['derived_no_crosscheck']['pre_stale_usd'] = usd(stale(der(pre_bids), maxp))
        return out
    pre_st = stale(pre_asks, maxp)
    out.update(result='SCORED', pre_stale_usd=usd(pre_st), pre_stale_shares=sum(s for _, s in pre_st), pre_stale_levels=len(pre_st))
    out.update(lifetimes(events, r_ms, pre_asks, maxp=maxp))
    cb, ct = ceiling(events, rate, maxp)
    out.update(ceiling_pnl_all_any_instant=cb, ceiling_at_ms_rel=None if ct is None else ct - r_ms)
    out['lat'] = {}
    for L in lats:
        asks = st[q[L]][1]
        sv = survive(pre_st, asks)
        c, s, f = walk(asks, order_usd, rate, maxp)
        c2, s2, f2 = walk(asks, None, rate, maxp)
        out['lat'][str(L)] = {'best_ask': asks[0][0] if asks else None, 'stale_usd': usd(stale(asks, maxp)), 'pre_stale_surviving_usd': usd(sv),
                              'cost_200': c, 'shares_200': s, 'fee_200': f, 'pnl_200': s - c - f,
                              'cost_all': c2, 'shares_all': s2, 'fee_all': f2, 'pnl_all': s2 - c2 - f2}
    return out


def run(releases_csv, winners_json, data_root):
    winners = json.load(open(winners_json))
    rows = []
    for r in csv.DictReader(open(releases_csv)):
        base = {k: r[k] for k in ('event', 'event_class', 'outcome', 'condition_id', 'release_ms', 'release_source', 'note')}
        if r['usable'] != '1':
            base['result'] = 'NOT USABLE: ' + r['note']; rows.append(base); continue
        ev = load_events(os.path.join(data_root, r['path']))
        base.update(score_market(ev, int(r['release_ms']), winners.get(r['condition_id'])))
        rows.append(base)
    return rows


def summarize(rows, lats=LAT_MS):
    """Per event class: releases (events) covered, markets scored, markets with a stale ask, and $ per latency.
    Units: usd = $ total over the class; n = releases and markets stated beside it."""
    agg = {}
    for r in rows:
        a = agg.setdefault(r['event_class'], {'events_listed': set(), 'events_scored': set(), 'markets_scored': 0, 'markets_winner_no_unpriced': 0,
                                              'markets_not_covered': 0, 'events_with_stale_ask': set(), 'pre_stale_usd': 0.0,
                                              'lat': {str(L): {'pnl_200': 0.0, 'pnl_all': 0.0, 'stale_usd': 0.0, 'markets_with_fill': 0} for L in lats}})
        a['events_listed'].add(r['event'])
        res = r.get('result', '')
        if res == 'SCORED':
            a['events_scored'].add(r['event']); a['markets_scored'] += 1; a['pre_stale_usd'] += r['pre_stale_usd']
            a['ceiling_pnl_all_any_instant'] = a.get('ceiling_pnl_all_any_instant', 0.0) + r.get('ceiling_pnl_all_any_instant', 0.0)
            if r['pre_stale_usd'] > 0:
                a['events_with_stale_ask'].add(r['event'])
            for L in lats:
                x = r['lat'][str(L)]; y = a['lat'][str(L)]
                y['pnl_200'] += x['pnl_200']; y['pnl_all'] += x['pnl_all']; y['stale_usd'] += x['stale_usd']; y['markets_with_fill'] += x['cost_200'] > 0
        elif res.startswith('NO token'):
            a['markets_winner_no_unpriced'] += 1
        else:
            a['markets_not_covered'] += 1
    for a in agg.values():
        n = len(a['events_scored'])
        for k in ('events_listed', 'events_scored', 'events_with_stale_ask'):
            a[k] = len(a[k])
        for L in lats:
            a['lat'][str(L)]['pnl_200_per_scored_event'] = a['lat'][str(L)]['pnl_200'] / n if n else None
    return agg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--releases', required=True); ap.add_argument('--winners', required=True)
    ap.add_argument('--data-root', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    rows = run(a.releases, a.winners, a.data_root)
    res = {'params': {'lat_ms': LAT_MS, 'maxp': MAXP, 'fee_rate': FEE_RATE, 'order_usd': ORDER_USD}, 'rows': rows, 'summary': summarize(rows)}
    json.dump(res, open(a.out, 'w'), indent=1)
    print(json.dumps(res['summary'], indent=1))


if __name__ == '__main__':
    main()
