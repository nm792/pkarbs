#!/usr/bin/env python3 -I
"""PK-105 stage A: report-window stale-ask pickoff for EPS-beat AND KPI LADDER events (multi-bucket), both tokens.
Offline, paper only, no orders, no keys. Extends PK-078 ml_pickoff.py / PK-080 own_pickoff.py (same rules, same fee).

RULES (frozen before any run; nothing but the print result, public at R, is used after R):
  R         release instant from a source independent of the book (caller supplies it and its source).
  winner    per market, the token the print implies (Yes or No), known at R. Buy only that token, priced from its OWN book.
  entry     book of the winner token at R + L (last row with time <= R+L); L in LATS (assumed latency; later: measured).
  depth     only shares resting in the recorded ask levels below MAXP; walk the ladder, spend <= cap USD (per market) and
            <= event_cap USD (per release, buckets filled in file order).
  fee       FEE * p * (1-p) per share per level.
  skip      no trade if recorded ask depth below MAXP is under MIN_SHARES, or R not source-confirmed.
  P&L       shares*1 - cost - fee (winner pays $1). WRONG-READ sensitivity: same cost, shares pay 0.
Token sources: ML jsonl.gz (YES token only; a NO winner gets no $) or own recorder rows (both tokens).
"""
import os, sys, json, gzip, bisect, argparse
LATS = (100, 500, 1000)
MAXP = 0.95
FEE = 0.05
CAPS = (25, 50, 100, 200)
MIN_SHARES = 15


def ml_series(path):
    """ML file -> {'Yes': [(t, bids, asks)]} full book state after every non-trade row (bids/asks as sorted price lists)."""
    op = gzip.open if path.endswith('.gz') else open
    ev = [json.loads(l) for l in op(path, 'rt') if l.strip()]
    bids, asks, out = {}, {}, []
    for e in ev:
        ty = e.get('type')
        if ty in ('base', 'snapshot'):
            b = e['book'] if ty == 'base' else e
            bids = {float(x['price']): float(x['size']) for x in b.get('bids', [])}
            asks = {float(x['price']): float(x['size']) for x in b.get('asks', [])}
            t = b.get('as_of', e.get('t')) if ty == 'base' else e['t']
        elif ty == 'delta':
            side = bids if e['side'] == 'BUY' else asks
            p, s = float(e['price']), float(e['size'])
            side.pop(p, None) if s <= 0 else side.__setitem__(p, s)
            t = e['t']
        else:
            continue
        out.append((t, sorted(bids.items(), reverse=True), sorted(asks.items())))
    return {'Yes': out}


def own_series(rows):
    """Own recorder rows {ts, asset, outcome, bids, asks} -> {'Yes': series, 'No': series} keyed by one market's tokens."""
    out = {}
    for r in sorted(rows, key=lambda r: r['ts']):
        out.setdefault(r['outcome'], []).append((r['ts'], sorted(((float(x['price']), float(x['size'])) for x in r['bids']), reverse=True),
                                                  sorted((float(x['price']), float(x['size'])) for x in r['asks'])))
    return out


def state_at(series, T):
    k = bisect.bisect_right([x[0] for x in series], T) - 1
    return series[k] if k >= 0 else None


def walk(asks, spend, maxp=MAXP, fee=FEE):
    left, cost, sh, f = spend, 0.0, 0.0, 0.0
    for p, s in asks:
        if p >= maxp or left <= 1e-12:
            break
        t = min(s, left / p)
        left -= t * p; cost += t * p; sh += t; f += fee * p * (1 - p) * t
    return cost, sh, f


def score_market(series, R, winner, confirmed=True, lats=LATS, caps=CAPS, budget=None):
    """One market. series = {'Yes':..., 'No':...}. Returns per-L, per-cap fills; budget = remaining event $ cap (list, mutated per call by caller)."""
    s = series.get(winner)
    if not s:
        return {'result': 'NO %s TOKEN BOOK' % winner}
    first, last = s[0][0], s[-1][0]
    if not (first <= R - 1 and last >= R + max(lats)):
        return {'result': 'NOT COVERED (%d..%d ms rel R)' % (first - R, last - R)}
    pre = state_at(s, R - 1)
    pre_stale = [(p, q) for p, q in pre[2] if p < MAXP]
    out = {'result': 'SCORED', 'pre_stale_usd': sum(p * q for p, q in pre_stale), 'fills': {}}
    for L in lats:
        st = state_at(s, R + L)
        asks = st[2]
        depth = sum(q for p, q in asks if p < MAXP)
        for cap in caps:
            skip = (not confirmed) or depth < MIN_SHARES
            c, sh, f = (0.0, 0.0, 0.0) if skip else walk(asks, cap)
            out['fills'][(L, cap)] = dict(cost=c, shares=sh, fee=f, pnl=sh - c - f, wrong=-(c + f), depth_shares=depth, skipped=skip)
    return out


def score_event(name, R, source, markets, confirmed=True, lats=LATS, caps=CAPS, event_cap=None):
    """markets = [(label, series_dict, winner)]. Event-level $ = sum over buckets; event_cap scales spend bucket by bucket in order."""
    rows = [(lab, score_market(se, R, w, confirmed, lats, caps)) for lab, se, w in markets]
    tot = {}
    for L in lats:
        for cap in caps:
            tot[(L, cap)] = dict(pnl=0.0, cost=0.0, wrong=0.0, fills=0)
            for lab, r in rows:
                f = r.get('fills', {}).get((L, cap))
                if f and f['shares'] > 0:
                    if event_cap is not None and tot[(L, cap)]['cost'] + f['cost'] > event_cap:
                        k = max(0.0, event_cap - tot[(L, cap)]['cost']) / f['cost']
                        f = {a: (v * k if isinstance(v, float) else v) for a, v in f.items()}
                    t = tot[(L, cap)]; t['pnl'] += f['pnl']; t['cost'] += f['cost']; t['wrong'] += f['wrong']; t['fills'] += 1
    return dict(event=name, R=R, source=source, confirmed=confirmed, n_markets=len(rows),
                n_scored=sum(r['result'] == 'SCORED' for _, r in rows), rows=rows, total=tot)


def risk(events, L, cap, day_of):
    """Across scored releases: total, per release, worst release, max drawdown (release order), days positive, per-day spread."""
    ev = sorted((e for e in events if e['n_scored']), key=lambda e: e['R'])
    pnl = [e['total'][(L, cap)]['pnl'] for e in ev]
    cum = peak = dd = 0.0
    for x in pnl:
        cum += x; peak = max(peak, cum); dd = max(dd, peak - cum)
    days = {}
    for e, x in zip(ev, pnl):
        days[day_of(e['R'])] = days.get(day_of(e['R']), 0.0) + x
    return dict(n=len(ev), total=sum(pnl), per_release=sum(pnl) / len(ev) if ev else None, worst=min(pnl) if pnl else None,
                max_dd=dd, days=len(days), days_pos=sum(v > 0 for v in days.values()), per_day=days,
                wrong_read=sum(e['total'][(L, cap)]['wrong'] for e in ev))
