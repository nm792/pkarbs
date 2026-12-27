#!/usr/bin/env python3 -I
"""PK-080: stale-ask pickoff on OUR OWN Polymarket book recordings (pm_event_books.js rows), 8 releases recorded 15-18 Dec 2026.
Offline, read-only, paper only. No orders, no keys.

WHY THIS CAN GIVE A USABLE ANSWER: every row carries the exchange timestamp ts (ms) and our receive time recv_ms, and the
file holds both the YES and the NO token book of each market, so the book of the token that wins can be read at R-1 ms,
R+100 ms, R+500 ms and R+1 s. Stale prices die in about 1 s, so this needs ms rows and a window that spans R.

ROW FORMAT: {recv_ms, ts, asset, outcome ('Yes'|'No'), cond, bids:[{price,size}x<=3], asks:[{price,size}x<=3], ev}.
  Only the TOP 3 LEVELS of each side are recorded: every depth / $ figure here is a FLOOR on what the book held.
RULES (as the PK-078 scorer, ml_pickoff.py e5859708f4; none uses anything known after the entry instant except the print
that defines the winner, which is public at R):
  R          release instant from a source independent of the book (caller supplies it).
  winner     the outcome the print implies; buy only that outcome's OWN token (YES and NO books are separate).
  state(T)   last row of that token with ts <= T (ties: later in file). basis='recv' uses recv_ms instead (what we could have seen).
  stale ask  an ask below MAXP (0.95) resting at R-1 ms.
  taker      at R+L (L = 100, 500, 1000 ms) buy a fixed $200 walking the asks below MAXP; fee = FEE_RATE * p * (1-p) per share.
  P&L        shares*1 - cost - fee (settlement). Exit variants sell into the token's bids 10 s and 60 s after R+L (same fee).
Latency L is ASSUMED, queue not modelled: every $ is "executability UNMEASURED".
"""
import os, sys, json, gzip, glob, bisect, argparse

LATS = (100, 500, 1000)
MAXP = 0.95
FEE = 0.05
ORDER = 200.0
EXITS = (10000, 60000)


def load_rows(folder):
    rows = []
    for f in sorted(glob.glob(os.path.join(folder, 'books-*.jsonl.gz'))):
        with gzip.open(f, 'rt') as fh:
            rows += [json.loads(l) for l in fh if l.strip()]
    return rows


def by_asset(rows, basis='ts'):
    d = {}
    for i, r in enumerate(rows):
        d.setdefault(r['asset'], []).append((r['ts'] if basis == 'ts' else r['recv_ms'], i, r))
    for a in d:
        d[a].sort(key=lambda x: (x[0], x[1]))
    return d


def state_at(series, T):
    """Row in force at time T (last row with time <= T) or None."""
    keys = [x[0] for x in series]
    k = bisect.bisect_right(keys, T) - 1
    return series[k][2] if k >= 0 else None


def levels(row, side):
    return sorted((float(x['price']), float(x['size'])) for x in (row[side] if row else []))


def walk(asks, spend, rate=FEE, maxp=MAXP):
    left = float('inf') if spend is None else spend
    cost = sh = fee = 0.0
    for p, s in asks:
        if p >= maxp or left <= 1e-12:
            break
        t = min(s, left / p)
        left -= t * p; cost += t * p; sh += t; fee += rate * p * (1 - p) * t
    return cost, sh, fee


def sell(bids, shares, rate=FEE):
    """Sell `shares` into bids (best first). Returns proceeds net of fee, shares sold."""
    got = fee = sold = 0.0
    for p, s in sorted(bids, reverse=True):
        t = min(s, shares - sold)
        if t <= 0:
            break
        got += p * t; fee += rate * p * (1 - p) * t; sold += t
    return got - fee, sold


def last_nonempty(series, T):
    """Last row with time <= T that still has bids or asks (resolved markets end with an empty book)."""
    keys = [x[0] for x in series]
    k = bisect.bisect_right(keys, T) - 1
    while k >= 0 and not (series[k][2]['bids'] or series[k][2]['asks']):
        k -= 1
    return series[k][2] if k >= 0 else None


def winner_from_book(series_yes, series_no, T):
    """Resolved outcome read from the last non-empty settled book at or before T: token with best bid >= 0.95 while the other's best bid <= 0.05. None if unclear."""
    y, n = last_nonempty(series_yes, T), last_nonempty(series_no, T)
    if not y or not n:
        return None
    yb = max([p for p, _ in levels(y, 'bids')] or [0]); nb = max([p for p, _ in levels(n, 'bids')] or [0])
    if yb >= 0.95 and nb <= 0.05: return 'Yes'
    if nb >= 0.95 and yb <= 0.05: return 'No'
    return None


def score(series, R, lats=LATS, order=ORDER, rate=FEE, maxp=MAXP):
    """series: the winner token's rows [(t, i, row)]. Returns a dict for one market."""
    out = {'first_row_rel_ms': series[0][0] - R, 'last_row_rel_ms': series[-1][0] - R}
    if not (series[0][0] <= R - 1 and series[-1][0] >= R + max(lats) + max(EXITS)):
        out['result'] = 'NOT COVERED (rows do not span R-1 ms to R+%d ms)' % (max(lats) + max(EXITS)); return out
    pre = state_at(series, R - 1)
    out['pre_row_age_ms'] = (R - 1) - series[bisect.bisect_right([x[0] for x in series], R - 1) - 1][0]
    pre_asks = levels(pre, 'asks')
    stale = [(p, s) for p, s in pre_asks if p < maxp]
    out.update(result='SCORED', pre_best_ask=pre_asks[0][0] if pre_asks else None, pre_stale_levels=len(stale),
               pre_stale_shares=sum(s for _, s in stale), pre_stale_usd=sum(p * s for p, s in stale))
    # lifetime: first row after R that changes best ask, and first row after R where no pre-stale price remains
    pre_prices = {p for p, _ in stale}; first_change = gone = None
    for t, _, r in series:
        if t <= R: continue
        a = levels(r, 'asks')
        if first_change is None and (a[0][0] if a else None) != out['pre_best_ask']: first_change = t - R
        if gone is None and pre_prices and not (pre_prices & {p for p, _ in a}): gone = t - R
        if first_change is not None and (gone is not None or not pre_prices): break
    out.update(first_best_ask_change_ms=first_change, stale_gone_ms=gone)
    out['lat'] = {}
    for L in lats:
        row = state_at(series, R + L); asks = levels(row, 'asks')
        c, s, f = walk(asks, order, rate, maxp); c2, s2, f2 = walk(asks, None, rate, maxp)
        d = {'best_ask': asks[0][0] if asks else None, 'shares_200': s, 'avg_price_200': (c / s if s else None), 'cost_200': c, 'fee_200': f,
             'pnl_settle_200': s - c - f, 'shares_all': s2, 'cost_all': c2, 'fee_all': f2, 'pnl_settle_all': s2 - c2 - f2, 'exit': {}}
        for x in EXITS:
            er = state_at(series, R + L + x)
            net, sold = sell(levels(er, 'bids'), s, rate)
            d['exit'][str(x)] = {'sold': sold, 'pnl_200': (net - c) if s else 0.0, 'unsold_shares': s - sold}
        out['lat'][str(L)] = d
    return out


def run_event(folder, R, event, event_class, source, basis='ts', lats=LATS):
    mp = os.path.join(folder, 'markets.jsonl')
    ms = [json.loads(l) for l in open(mp)] if os.path.exists(mp) else []
    rows = load_rows(folder)
    base = {'event': event, 'event_class': event_class, 'release_ms': R, 'release_source': source, 'basis': basis, 'n_rows': len(rows)}
    if not rows:
        return base, [dict(base, result='NO ROWS')]
    ba = by_asset(rows, basis)
    base['first_row_utc_ms'] = min(x[0][0] for x in ba.values()); base['last_row_utc_ms'] = max(x[-1][0] for x in ba.values())
    base['window_covers_R'] = base['first_row_utc_ms'] <= R - 1 and base['last_row_utc_ms'] >= R + max(lats) + max(EXITS)
    res = []
    for m in ms:
        ty, tn = m['tokens']; sy, sn = ba.get(ty), ba.get(tn)
        r = dict(base, cond=m['cond'], market=m.get('title') or m['q'], fee_rate_in_markets_file=m['fee']['rate'], seconds_delay=m['seconds_delay'])
        if not sy or not sn:
            r['result'] = 'NO ROWS FOR TOKEN'; res.append(r); continue
        if not base['window_covers_R']:
            r['result'] = 'NOT COVERED (rows span %.0f s to %.0f s relative to R; need R-1 ms to R+61 s)' % ((base['first_row_utc_ms'] - R) / 1000, (base['last_row_utc_ms'] - R) / 1000)
            res.append(r); continue
        w = winner_from_book(sy, sn, base['last_row_utc_ms'])
        r['winner'] = w
        if w is None:
            r['result'] = 'NO WINNER READABLE FROM FINAL BOOK'; res.append(r); continue
        r.update(score(sy if w == 'Yes' else sn, R, lats))
        res.append(r)
    return base, res


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--spec', required=True); ap.add_argument('--data', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--basis', default='ts')
    a = ap.parse_args(); spec = json.load(open(a.spec)); allr = []; bases = []
    for e in spec:
        b, r = run_event(os.path.join(a.data, e['folder']), e['release_ms'], e['event'], e['event_class'], e['source'], a.basis)
        bases.append(b); allr += r
    json.dump({'params': {'lats': LATS, 'maxp': MAXP, 'fee': FEE, 'order': ORDER, 'exits_ms': EXITS, 'basis': a.basis}, 'events': bases, 'rows': allr}, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
