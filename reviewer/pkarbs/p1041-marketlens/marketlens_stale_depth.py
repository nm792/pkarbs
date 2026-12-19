#!/usr/bin/env python3 -I
"""P1041-ML: what was takeable at the stale price 0-10 s after a macro/KPI print, on recorded full-depth books.
Offline, read-only, no orders, no keys. Paper numbers only.

WHY THIS CAN GIVE A USABLE ANSWER: millisecond full-depth books (both tokens) around the release, so the 0.5-10 s window the
stale price lives in is observable. (Replaces the 60 s-1 h delay grid, stopped as PK-058.)

INPUT (JSONL or JSONL.GZ, one row per book change, tolerant of two shapes):
  {"recv_ms"|"t_ms": int, "asset"|"token": str, "asks": [{"price","size"}|[price,size]], "bids": same}
  --markets JSON: [{"cond","title","tokens":[yes_token,no_token],"outcomes":["Yes","No"],"seconds_delay":s|null,"rate":fee_rate|null}]
  --winners JSON: {cond: "Yes"|"No"}  mapped from the PRINT (known at R+latency), never from settlement.
RULE (no look-ahead): at t = R + d (d in 0.5,1,2,5,10 s) use the LAST book row received at or before t. Winner token is known from the print.
MEASURE per market, token (winner and loser; YES and NO books are separate, never priced from each other), d:
  stale_depth_usd = sum price*size over ask levels with price < MAXP (0.95) at that row (visible);
  held_depth_usd  = same but each level capped at the size still shown at the same price in the last row at or before t+seconds_delay
                    (seconds_delay null => REFUSED, never assumed);
  spend USD (fixed dollar amount, FOK/FAK/IOC buy) walking the ask ladder: cost, shares, fee = rate*p*(1-p) per share per level,
  pnl_win = shares*1 - cost - fee (winner token); pnl_loser = -cost - fee (loser token, shown only to prove why it is not bought).
"""
import sys, os, json, gzip, argparse, datetime as dt

DS = (0.5, 1.0, 2.0, 5.0, 10.0)
MAXP = 0.95

def ts(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()

def lv(x):
    if isinstance(x, dict): return float(x['price']), float(x['size'])
    return float(x[0]), float(x[1])

def norm(r):
    t = r.get('recv_ms', r.get('t_ms')); a = r.get('asset', r.get('token'))
    if t is None or a is None: return None
    asks = sorted(lv(x) for x in (r.get('asks') or []))
    return {'t': int(t), 'asset': str(a), 'asks': asks}

def load_books(paths):
    by = {}
    for p in paths:
        op = gzip.open if p.endswith('.gz') else open
        with op(p, 'rt') as f:
            for line in f:
                try: r = norm(json.loads(line))
                except Exception: continue
                if r: by.setdefault(r['asset'], []).append(r)
    for v in by.values(): v.sort(key=lambda r: r['t'])
    return by

def last_at(rows, t_ms):
    best = None
    for r in rows:
        if r['t'] <= t_ms: best = r
        else: break
    return best

def walk(asks, usd, rate, maxp=MAXP, cap_sizes=None):
    """Spend <= usd walking asks below maxp. cap_sizes: {price: max shares} (survives-hold view). Returns cost, shares, fee."""
    left, cost, sh, fee = usd, 0.0, 0.0, 0.0
    for p, s in asks:
        if p >= maxp or left <= 1e-12: break
        if cap_sizes is not None: s = min(s, cap_sizes.get(p, 0.0))
        t = min(s, left / p)
        if t <= 0: continue
        left -= t * p; cost += t * p; sh += t; fee += (rate or 0.0) * p * (1 - p) * t
    return cost, sh, fee

def depth_usd(asks, maxp=MAXP, cap_sizes=None):
    return sum(p * (min(s, cap_sizes.get(p, 0.0)) if cap_sizes is not None else s) for p, s in asks if p < maxp)

def measure(markets, books, release_s, winners, ds=DS, usd=200.0, maxp=MAXP):
    out = []
    for m in markets:
        w = winners.get(m['cond'])
        if w not in ('Yes', 'No'):
            out.append({'cond': m['cond'], 'result': 'skip (no winner mapped)'}); continue
        delay = m.get('seconds_delay')
        for oi, name in enumerate(m['outcomes']):
            tok = m['tokens'][oi]; rows = books.get(tok, [])
            for d in ds:
                row = {'cond': m['cond'], 'title': m.get('title'), 'token': name, 'is_winner': name == w, 'd_s': d}
                r0 = last_at(rows, (release_s + d) * 1000)
                if not r0 or not r0['asks']:
                    row['result'] = 'no book row at or before R+d'; out.append(row); continue
                row['age_ms'] = int(round((release_s + d) * 1000 - r0['t']))
                row['best_ask'] = r0['asks'][0][0]
                row['stale_depth_usd'] = depth_usd(r0['asks'], maxp)
                c, s, f = walk(r0['asks'], usd, m.get('rate'), maxp)
                row.update(cost=c, shares=s, fee=f, pnl=(s if name == w else 0.0) - c - f)
                if delay is None:
                    row['held_result'] = 'REFUSED (seconds_delay unknown)'
                else:
                    r1 = last_at(rows, (release_s + d + delay) * 1000)
                    caps = {p: s_ for p, s_ in (r1['asks'] if r1 else [])}
                    row['held_depth_usd'] = depth_usd(r0['asks'], maxp, caps)
                    c2, s2, f2 = walk(r0['asks'], usd, m.get('rate'), maxp, caps)
                    row.update(held_cost=c2, held_pnl=(s2 if name == w else 0.0) - c2 - f2)
                out.append(row)
    return out

def summarize(rows):
    """Per d, winner token only: n markets with a row, n with stale depth>0, sum stale depth, sum pnl at fixed $ (units: USD, n markets)."""
    agg = {}
    for r in rows:
        if not r.get('is_winner') or 'stale_depth_usd' not in r: continue
        a = agg.setdefault(r['d_s'], {'n_markets': 0, 'n_with_depth': 0, 'depth_usd_sum': 0.0, 'spend_usd': 0.0, 'pnl_usd': 0.0, 'held_pnl_usd': 0.0})
        a['n_markets'] += 1; a['n_with_depth'] += r['stale_depth_usd'] > 0
        a['depth_usd_sum'] += r['stale_depth_usd']; a['spend_usd'] += r['cost']; a['pnl_usd'] += r['pnl']; a['held_pnl_usd'] += r.get('held_pnl', 0.0)
    return agg

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--books', nargs='+', required=True); ap.add_argument('--markets', required=True)
    ap.add_argument('--winners', required=True); ap.add_argument('--release', required=True, help='ISO time of the print')
    ap.add_argument('--usd', type=float, default=200.0); ap.add_argument('--out')
    a = ap.parse_args()
    rows = measure(json.load(open(a.markets)), load_books(a.books), ts(a.release), json.load(open(a.winners)), usd=a.usd)
    res = {'release': a.release, 'rows': rows, 'summary': summarize(rows)}
    print(json.dumps(res['summary'], indent=1))
    if a.out: json.dump(res, open(a.out, 'w'))

if __name__ == '__main__': main()
