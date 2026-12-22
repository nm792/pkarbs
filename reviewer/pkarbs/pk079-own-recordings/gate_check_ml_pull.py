#!/usr/bin/env python3 -I
"""PK-079 gate check on the 15 MarketLens-pulled markets (trading-test marketlens-releases-20261222 @229a4af4c2, OUT/).
Question each market must be able to FAIL: does the pulled window (a) contain the release instant and (b) show a book that is
NOT already at its resolved level at window start (a stale quote can only exist before the book has repriced)?
Offline, read-only. Usage: gate_check_ml_pull.py OUT_DIR OUT_JSON"""
import sys, os, json, gzip, csv, datetime as dt

def iso(ms): return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

# Release instants read from public pages on 22 Dec (None = not found). Source text in the report.
REL = {'bank-of-japan-decision-in-december-20260918': ('2026-12-18T02:53:00Z', 'one recap: 11:53 JST (single source, approximate)'),
       'central-bank-of-colombia-decision-in-december-2026': ('2026-12-18T20:03:00Z', 'BanRep page timestamp 15:03 Bogota = 20:03Z (page time, not proven to be the release instant)'),
       'central-bank-of-chile-decision-in-december-2026': (None, 'no source found')}

def best(bids, asks):
    return (max(bids) if bids else None, min(asks) if asks else None)

def scan(path):
    bids, asks, first, last, n, moves = {}, {}, None, None, 0, 0
    prev = None
    for l in gzip.open(path, 'rt'):
        e = json.loads(l); t = e['type']
        if t in ('base', 'snapshot'):
            b = e['book'] if t == 'base' else e
            bids = {x['price']: x['size'] for x in b['bids']}; asks = {x['price']: x['size'] for x in b['asks']}
            tt = b['as_of'] if t == 'base' else e['t']
        elif t == 'delta':
            tt = e['t']; s = bids if e['side'] == 'BUY' else asks
            if e['size'] == 0: s.pop(e['price'], None)
            else: s[e['price']] = e['size']
        else: continue
        n += 1
        bb, ba = best(bids, asks)
        if first is None: first = (tt, bb, ba)
        cur = (bb, ba)
        if prev is not None and bb is not None and prev[0] is not None and abs(bb - prev[0]) >= 0.05: moves += 1
        prev = cur; last = (tt, bb, ba)
    return first, last, n, moves

def main(root, out):
    rows = []
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d)
        if not os.path.isdir(p): continue
        for f in sorted(os.listdir(p)):
            first, last, n, moves = scan(os.path.join(p, f))
            rel, src = REL.get(d, (None, ''))
            rms = int(dt.datetime.fromisoformat(rel.replace('Z', '+00:00')).timestamp() * 1000) if rel else None
            def settled(b, a): return (b is None and a is not None and a <= 0.003) or (a is None and b is not None and b >= 0.997) or (b is not None and a is not None and (a <= 0.003 or b >= 0.99))
            v = []
            if rms is not None and not (first[0] <= rms <= last[0]): v.append('FAIL window does not contain release')
            if settled(first[1], first[2]): v.append('FAIL book already at resolved level at window start (nothing pre-release to pick off)')
            rows.append({'event': d, 'file': f, 'window_start': iso(first[0]), 'window_end': iso(last[0]), 'rows': n,
                         'start_bid': first[1], 'start_ask': first[2], 'end_bid': last[1], 'end_ask': last[2], 'bid_jumps_ge_0.05': moves,
                         'release_utc': rel, 'release_source': src, 'verdict': '; '.join(v) or 'PASS (window holds release, book not yet repriced)'})
    json.dump(rows, open(out, 'w'), indent=1)
    for r in rows: print(r['event'][:30], r['file'][:10], r['window_start'][11:19], r['window_end'][11:19], r['start_bid'], r['start_ask'], r['verdict'][:70])

if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
