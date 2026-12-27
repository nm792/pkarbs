#!/usr/bin/env python3 -I
"""Earnings-beat cheap-YES replay on RECORDED own-token books (P121 earnings_beat/books.jsonl). Offline, read-only, no orders.
Rule (frozen, from 25 Nov screen): buy YES when YES best ask < THR (0.50). Fills walk the YES token's OWN ask ladder only (NO book never used).
Usage:
  python3 -I earnings_beat_replay.py --books BOOKS.jsonl --fetch OUTCOMES.json     # read public Gamma for each event id in books, write outcomes
  python3 -I earnings_beat_replay.py --books BOOKS.jsonl --outcomes OUTCOMES.json [--cap 200] [--daycap 2000] [--hold 0] [--entry first|cut<H>]  (cut24 = first minute with YES ask<THR at or after end-24h; G1-clean; pre_report REMOVED)
Entry modes: first = first recorded minute (t >= first seen + hold) with YES ask < THR; cut<H> = first such minute at or after end minus H hours (fixed clock cut, G1-clean).
Reports: per-trade table, n, win rate, net per $ after fee, MC type-2 placebo (outcome redrawn at price paid), early/late halves, top-3 concentration,
depth at decision (own-token $ under THR), $/day at cap with $2,000/day cap. Rows too sparse (n<100) are labelled FLOOR/UNPROVEN.
"""
import json, sys, argparse, random, datetime as dt, collections, urllib.request

THR = 0.50

def fee_per_share(rate, p): return (rate or 0.0) * p * (1 - p)

def pick_entry(rows, mode='first', hold=0, end=None, thr=THR):
    """rows: YES-token (oi==0) book rows of ONE market sorted by t. Returns the row to fill against or None.
    hold seconds: decision at first qualifying row, fill against first row with t >= decision+hold (taker delay)."""
    rows = [r for r in rows if r.get('oi') == 0 and (end is None or r['t'] <= end)]
    if mode == 'pre_report':
        raise ValueError('pre_report picks the LAST qualifying minute = uses later prices (gate G1 fail); removed 17 Dec. Use first or cut<H>.')
    t0 = None
    if mode.startswith('cut'):
        if end is None: return None
        t0 = end - float(mode[3:]) * 3600   # clock cut H hours before the nominal end, known in advance
    q = [i for i, r in enumerate(rows) if r.get('best_ask') is not None and r['best_ask'] < thr and (t0 is None or r['t'] >= t0)]
    if not q: return None
    i = q[0]
    dec = rows[i]['t']
    for r in rows[i:]:
        if r['t'] >= dec + hold: return r if (r.get('best_ask') is not None and r['best_ask'] < thr) else None
    return None

def walk(asks, cap, thr=THR):
    """Walk own YES asks strictly below thr, spend <= cap USD. Returns (cost, shares)."""
    left = cap; cost = sh = 0.0
    for p, s in sorted(asks):
        if p >= thr or left <= 1e-9: break
        t = min(s, left / p); left -= t * p; cost += t * p; sh += t
    return cost, sh

def trade(row, win, rate, cap):
    cost, sh = walk(row['asks'], cap)
    if sh <= 0: return None
    avg = cost / sh; fee = sum(fee_per_share(rate, p) * min(s, 1e18) for p, s in [(avg, sh)])
    net = sh * (1.0 if win else 0.0) - cost - fee
    return dict(cond=row['cond'], event=row['event'], title=row['title'], t=row['t'], ask=row['best_ask'], avg=avg, shares=sh, cost=cost, fee=fee, net=net, win=bool(win))

def apply_daycap(trs, daycap):
    by = collections.defaultdict(float); out = []
    for x in sorted(trs, key=lambda x: x['t']):
        d = dt.datetime.fromtimestamp(x['t'], dt.timezone.utc).date()
        room = daycap - by[d]
        if room <= 1e-9: continue
        k = min(1.0, room / x['cost']); by[d] += x['cost'] * k
        out.append({**x, **{f: x[f] * k for f in ('shares', 'cost', 'fee', 'net')}, 'scaled': k < 1})
    return out

def mc2(trs, n=20000, seed=1):
    """Placebo: redraw each outcome as Bernoulli(avg price paid); p = share of draws with return per $ >= observed."""
    if not trs: return None
    obs = sum(x['net'] for x in trs) / sum(x['cost'] for x in trs); rng = random.Random(seed); c = 0
    for _ in range(n):
        net = sum(x['shares'] * (rng.random() < x['avg']) - x['cost'] - x['fee'] for x in trs)
        c += net / sum(x['cost'] for x in trs) >= obs
    return c / n

def summ(trs):
    if not trs: return dict(n=0)
    cost = sum(x['cost'] for x in trs); net = sum(x['net'] for x in trs); top = sorted((x['net'] for x in trs), reverse=True)[:3]
    return dict(n=len(trs), wins=sum(x['win'] for x in trs), cost=round(cost, 2), net=round(net, 2), per_dollar=round(net / cost, 4) if cost else None, top3_net=round(sum(top), 2))

def report(trs, days, daycap):
    L = []; trs = sorted(trs, key=lambda x: x['t']); h = len(trs) // 2
    L.append('ALL   %s' % summ(trs)); L.append('EARLY %s' % summ(trs[:h])); L.append('LATE  %s' % summ(trs[h:]))
    capped = apply_daycap(trs, daycap); s = summ(capped); L.append('CAPPED($%g/day) %s' % (daycap, s))
    L.append('MC2 placebo p (all) = %s' % mc2(trs))
    if days and s.get('n'): L.append('$/day = %.2f over %.1f days (%.2f%% of $200); n=%d %s' % (s['net'] / days, days, 100 * s['net'] / days / 200, s['n'], 'FLOOR/UNPROVEN (<100 trades)' if s['n'] < 100 else ''))
    return L

def fetch_outcomes(events, out):
    res = {}
    for e in events:
        try:
            x = json.load(urllib.request.urlopen('https://gamma-api.polymarket.com/events?id=%s' % e, timeout=30))[0]
        except Exception as ex: res[e] = None; continue
        ms = {}
        for m in x.get('markets', []):
            op = json.loads(m['outcomePrices']) if isinstance(m.get('outcomePrices'), str) else m.get('outcomePrices')
            fs = m.get('feeSchedule') or {}
            ms[m['conditionId']] = dict(final=op, closed=m.get('closed'), rate=fs.get('rate'))
        res[e] = dict(end=x.get('endDate'), markets=ms)
    json.dump(res, open(out, 'w'))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--books', required=True); ap.add_argument('--fetch'); ap.add_argument('--outcomes')
    ap.add_argument('--cap', type=float, default=200.); ap.add_argument('--daycap', type=float, default=2000.); ap.add_argument('--hold', type=int, default=0); ap.add_argument('--entry', default='first')
    a = ap.parse_args(); rows = [json.loads(l) for l in open(a.books)]
    if a.fetch: fetch_outcomes(sorted({r['event'] for r in rows}), a.fetch); print('wrote', a.fetch); return
    oc = json.load(open(a.outcomes)); by = collections.defaultdict(list)
    for r in rows: by[r['cond']].append(r)
    trs = []; skipped = collections.Counter()
    for cond, rs in by.items():
        rs.sort(key=lambda r: r['t']); e = oc.get(rs[0]['event'])
        if not e: skipped['no outcome'] += 1; continue
        m = e['markets'].get(cond)
        if not m or not m.get('closed') or m['final'] not in (['1', '0'], ['0', '1'], ['1.0', '0.0'], ['0.0', '1.0']): skipped['unresolved'] += 1; continue
        end = dt.datetime.fromisoformat(e['end'].replace('Z', '+00:00')).timestamp() if e.get('end') else None
        row = pick_entry(rs, a.entry, a.hold, end)
        if row is None: skipped['no YES ask < %.2f' % THR] += 1; continue
        t = trade(row, float(m['final'][0]) == 1.0, m.get('rate'), a.cap)
        if t: trs.append(t)
        else: skipped['no depth'] += 1
    days = (max(r['t'] for r in rows) - min(r['t'] for r in rows)) / 86400 if rows else 0
    print('markets recorded: %d; traded: %d; skipped: %s; book span %.1f days; entry=%s hold=%ds cap=$%g' % (len(by), len(trs), dict(skipped), days, a.entry, a.hold, a.cap))
    print('\n'.join(report(trs, days, a.daycap)))
    for x in sorted(trs, key=lambda x: x['t']): print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()}))

if __name__ == '__main__': main()
