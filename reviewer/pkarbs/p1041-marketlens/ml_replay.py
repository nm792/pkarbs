#!/usr/bin/env python3 -I
"""Runs the 0-10 s stale-ask depth measurement on MarketLens release windows (trading-test branch marketlens-releases-20261219).
ML books are YES-token only (prices YES-centric). The NO side here is DERIVED: NO ask ladder = (1 - YES bid, same size). It is NOT the NO token's own book
(rule: YES and NO books separate; own NO books exist only in our recorder, so NO rows are labelled derived-from-YES-bids and are a cross-check, not a finding).
Outcome (Gamma outcomePrices) is read only to score P&L after the fact; entry/depth code never sees it.
Usage: python3 -I ml_replay.py MARKETLENS_DIR OUT_JSON [--usd 200]
"""
import sys, os, json, gzip, csv, urllib.request, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import marketlens_stale_depth as core

DS = core.DS

def ts(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()

def replay(events, query_ms):
    """events: ML rows in order. Returns {t_query: (bids, asks)} using the last state at or before each query time (exchange ms)."""
    bids, asks, out = {}, {}, {}
    qs = sorted(query_ms); qi = 0
    def st(): return (sorted(bids.items(), reverse=True), sorted(asks.items()))
    evs = [e for e in events if e.get('type') in ('base', 'snapshot', 'delta')]
    for e in evs:
        t = e['t'] if e['type'] != 'base' else e['book']['as_of']
        while qi < len(qs) and qs[qi] < t:
            out[qs[qi]] = st(); qi += 1
        if e['type'] in ('base', 'snapshot'):
            b = e['book'] if e['type'] == 'base' else e
            bids = {x['price']: x['size'] for x in b.get('bids', [])}; asks = {x['price']: x['size'] for x in b.get('asks', [])}
        else:
            side = bids if e['side'] == 'BUY' else asks
            if e['size'] <= 0: side.pop(e['price'], None)
            else: side[e['price']] = e['size']
    while qi < len(qs): out[qs[qi]] = st(); qi += 1
    return out

def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8.5.0'}), timeout=30))

def meta(cond):
    g = get('https://gamma-api.polymarket.com/markets?condition_ids=%s&closed=true' % cond)[0]
    c = get('https://clob.polymarket.com/markets/' + cond)
    fs = g.get('feeSchedule') or {}
    return {'rate': fs.get('rate'), 'seconds_delay': c.get('seconds_delay'), 'prices': json.loads(g['outcomePrices']), 'closed': g.get('closed')}

def main():
    root, outp = sys.argv[1], sys.argv[2]; usd = 200.0
    man = list(csv.DictReader(open(os.path.join(root, 'MANIFEST.csv'))))
    res = []
    for m in man:
        R = ts(m['release_time']); path = os.path.join(root, '..', m['path']) if not os.path.exists(os.path.join(root, m['path'])) else os.path.join(root, m['path'])
        path = os.path.join(os.path.dirname(root.rstrip('/')), m['path'])
        evs = [json.loads(l) for l in gzip.open(path, 'rt')]
        first, last = (evs[0]['book']['as_of'], max(e.get('t', 0) for e in evs[1:]) if len(evs) > 1 else 0)
        base = {'event': m['event'], 'outcome': m['outcome'], 'cond': m['condition_id'], 'R': m['release_time'], 'R_source': m['release_time_source'][:60],
                'first_ms': first, 'last_ms': last, 'covers_R_plus_10s': last >= (R + 10) * 1000 - 0 and first <= R * 1000 and 'PROXY' not in m['release_time_source'],
                'proxy_R': 'PROXY' in m['release_time_source']}
        qt = {-1.0: int((R - 1) * 1000)}
        for d in DS: qt[d] = int((R + d) * 1000)
        qt_hold = {}
        try: mt = meta(m['condition_id'])
        except Exception as ex: base['result'] = 'meta fetch failed: %s' % ex; res.append(base); continue
        delay = mt['seconds_delay']
        for d in DS:
            if delay is not None: qt_hold[d] = int((R + d + delay) * 1000)
        states = replay(evs, set(qt.values()) | set(qt_hold.values()))
        win_yes = float(mt['prices'][0]) == 1.0 if mt['closed'] and sorted(map(float, mt['prices'])) == [0.0, 1.0] else None
        pre_b, pre_a = states[qt[-1.0]]
        for side in ('YES', 'NO(derived)'):
            def ladder(state): 
                b, a = state
                return a if side == 'YES' else sorted((round(1 - p, 6), s) for p, s in b)
            pre = ladder(states[qt[-1.0]]); pre_ask = pre[0][0] if pre else None
            for d in DS:
                row = dict(base, token=side, d_s=d, pre_best_ask=pre_ask, seconds_delay=delay, rate=mt['rate'])
                lad = ladder(states[qt[d]])
                if not lad: row['result'] = 'empty ask side'; res.append(row); continue
                wins = None if win_yes is None else (win_yes if side == 'YES' else not win_yes)
                row['best_ask'] = lad[0][0]
                row['stale_depth_usd'] = core.depth_usd(lad)
                row['depth_at_or_below_pre_ask_usd'] = core.depth_usd([x for x in lad if pre_ask is not None and x[0] <= pre_ask + 1e-9])
                c, s, f = core.walk(lad, usd, mt['rate']); row.update(cost=c, shares=s, fee=f, wins=wins, pnl=None if wins is None else (s if wins else 0.0) - c - f)
                if delay is not None:
                    caps = dict(ladder(states[qt_hold[d]]))
                    c2, s2, f2 = core.walk(lad, usd, mt['rate'], cap_sizes=caps)
                    row.update(held_depth_usd=core.depth_usd(lad, cap_sizes=caps), held_cost=c2, held_pnl=None if wins is None else (s2 if wins else 0.0) - c2 - f2)
                res.append(row)
    json.dump(res, open(outp, 'w'), indent=0)
    print('rows', len(res))

if __name__ == '__main__': main()
