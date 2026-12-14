#!/usr/bin/env python3 -I
"""P1041 v2: earnings report-window pickoff replay on RECORDED own-token books (P121 earnings_beat/books.jsonl).
Offline, read-only, no orders, no keys. Replaces it/earnings_beat_replay.py (cd8cec7905), WITHDRAWN: its entry was chosen from the book/outcome path.

RULE (frozen before any run; see SPEC-P1041-report-window-pickoff-2026-12-14.md):
  R = scheduled release time known BEFORE the event: Gamma event endDate (nominal) or an exact timestamp from --release (e.g. EDGAR 8-K item 2.02 acceptance).
  Decision row = first YES-token book row with t >= R + DELTA (and not staler than MAXSTALE s). Buy YES if its best ask is in [LO, THR).
  Fill = walk the YES token's OWN ask ladder (levels in [LO, THR)) on the first row with t >= decision + HOLD, spend <= CAP USD, per-level taker fee.
  The outcome is read ONLY at settlement, never by the entry code (pick_entry has no outcome argument; a test enforces it).
  CONTROL = same rule one day earlier (R - 86400), same markets: a non-report-window placebo clock.
Input rows (books.jsonl): {t, cond, event, title, oi (0 = YES token), best_ask, asks: [[price, shares], ...]}.
Outcomes (--outcomes JSON, from --fetch): {event: {end, markets: {cond: {final, closed, rate, delay_s}}}}.
"""
import json, sys, argparse, random, datetime as dt, collections, urllib.request

LO, THR = 0.03, 0.50
MAXSTALE = 120

def parse_ts(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()

def release_time(event, outcomes, exact):
    """R from info available before the event. exact (--release) wins; else Gamma endDate. None if neither."""
    if exact and str(event) in exact: return float(exact[str(event)])
    e = outcomes.get(str(event)) or {}
    return parse_ts(e['end']) if e.get('end') else None

def pick_entry(rows, R, delta, hold, lo=LO, thr=THR, maxstale=MAXSTALE):
    """rows: book rows of ONE market. NO outcome argument on purpose. Returns (fill_row, decision_row) or (reason, None)."""
    ys = sorted((r for r in rows if r.get('oi') == 0), key=lambda r: r['t'])
    T = R + delta
    dec = next((r for r in ys if r['t'] >= T), None)
    if dec is None: return 'no row after R+delta', None
    if dec['t'] - T > maxstale: return 'row too stale', None
    a = dec.get('best_ask')
    if a is None or not (lo <= a < thr): return 'ask outside band', None
    fill = next((r for r in ys if r['t'] >= dec['t'] + hold), None)
    if fill is None or fill.get('best_ask') is None or not (lo <= fill['best_ask'] < thr): return 'ask gone at fill', None
    return fill, dec

def walk(asks, cap, rate, lo=LO, thr=THR):
    """Walk own YES asks in [lo, thr); spend <= cap. Returns dict(cost, shares, fee, depth_usd) with a per-level taker fee rate*p*(1-p)."""
    depth = sum(p * s for p, s in asks if lo <= p < thr)
    left, cost, sh, fee = cap, 0.0, 0.0, 0.0
    for p, s in sorted(asks):
        if p < lo: continue
        if p >= thr or left <= 1e-9: break
        t = min(s, left / p); left -= t * p; cost += t * p; sh += t; fee += (rate or 0.0) * p * (1 - p) * t
    return dict(cost=cost, shares=sh, fee=fee, depth_usd=depth)

def make_trade(fill, dec, win, rate, cap, p2l, pre_ask=None):
    w = walk(fill['asks'], cap, rate)
    if w['shares'] <= 0: return None
    k = 1.0 / p2l  # paper fills run p2l x live (Nick via Duet 14 Dec): live-equivalent = paper / p2l
    cost, sh, fee = w['cost'] * k, w['shares'] * k, w['fee'] * k
    return dict(cond=fill['cond'], event=fill['event'], title=fill.get('title'), t=dec['t'], ask=fill['best_ask'], avg=w['cost'] / w['shares'],
                shares=sh, cost=cost, fee=fee, net=sh * (1.0 if win else 0.0) - cost - fee, win=bool(win), depth_usd=w['depth_usd'],
                fill_ratio=w['cost'] / cap, pre_ask=pre_ask)

def pre_release_ask(rows, R):
    c = [r for r in rows if r.get('oi') == 0 and r['t'] <= R - 60 and r.get('best_ask') is not None]
    return max(c, key=lambda r: r['t'])['best_ask'] if c else None

def run(rows, outcomes, R_of, delta, hold_of, cap, p2l, shift=0.0, lo=LO, thr=THR):
    by = collections.defaultdict(list)
    for r in rows: by[r['cond']].append(r)
    trs, skipped = [], collections.Counter()
    for cond, rs in by.items():
        ev = rs[0]['event']; e = outcomes.get(str(ev)); m = ((e or {}).get('markets') or {}).get(cond)
        if not m or not m.get('closed') or [str(x) for x in (m.get('final') or [])] not in (['1', '0'], ['0', '1'], ['1.0', '0.0'], ['0.0', '1.0']):
            skipped['unresolved/no outcome'] += 1; continue
        R = R_of(ev)
        if R is None: skipped['no release time'] += 1; continue
        R += shift
        fill, dec = pick_entry(rs, R, delta, hold_of(m), lo, thr)
        if dec is None: skipped[fill] += 1; continue
        t = make_trade(fill, dec, float(m['final'][0]) == 1.0, m.get('rate'), cap, p2l, pre_release_ask(rs, R))
        if t: trs.append(t)
        else: skipped['no depth'] += 1
    return trs, dict(skipped)

def summ(trs):
    if not trs: return dict(n=0)
    cost = sum(x['cost'] for x in trs); net = sum(x['net'] for x in trs); top = sorted((x['net'] for x in trs), reverse=True)[:3]
    return dict(n=len(trs), events=len({x['event'] for x in trs}), wins=sum(x['win'] for x in trs), cost=round(cost, 2), net=round(net, 2),
                per_dollar=round(net / cost, 4) if cost else None, top3_net=round(sum(top), 2), net_ex_top3=round(net - sum(top), 2))

def per_dollar(trs):
    c = sum(x['cost'] for x in trs); return sum(x['net'] for x in trs) / c if c else None

def mc2(trs, n=20000, seed=1):
    """Placebo: outcome redrawn Bernoulli(avg price paid); p = share of draws with per-$ return >= observed."""
    if not trs: return None
    obs = per_dollar(trs); rng = random.Random(seed); c = 0; cost = sum(x['cost'] for x in trs)
    for _ in range(n):
        net = sum(x['shares'] * (rng.random() < x['avg']) - x['cost'] - x['fee'] for x in trs)
        c += net / cost >= obs
    return c / n

def boot_event(trs, n=5000, seed=2):
    """95% CI of per-$ return, resampling EVENTS (trades within an event are one unit)."""
    ev = collections.defaultdict(list)
    for x in trs: ev[x['event']].append(x)
    keys = list(ev)
    if len(keys) < 2: return None
    rng = random.Random(seed); out = []
    for _ in range(n):
        s = [x for k in (rng.choice(keys) for _ in keys) for x in ev[k]]; out.append(per_dollar(s))
    out.sort(); return out[int(.025 * n)], out[int(.975 * n)]

def paired_diff(a, b, n=5000, seed=3):
    """report-window minus control per-$ on events present in both; 95% CI by resampling events. None if <5 pairs."""
    ea, eb = collections.defaultdict(list), collections.defaultdict(list)
    for x in a: ea[x['event']].append(x)
    for x in b: eb[x['event']].append(x)
    keys = [k for k in ea if k in eb]
    if len(keys) < 5: return None
    rng = random.Random(seed); d = []
    for _ in range(n):
        ks = [rng.choice(keys) for _ in keys]
        d.append(per_dollar([x for k in ks for x in ea[k]]) - per_dollar([x for k in ks for x in eb[k]]))
    d.sort(); return len(keys), d[int(.025 * n)], d[int(.975 * n)]

def split_halves(trs):
    s = sorted(trs, key=lambda x: x['t']); h = len(s) // 2; return s[:h], s[h:]

def apply_daycap(trs, daycap):
    by = collections.defaultdict(float); out = []
    for x in sorted(trs, key=lambda x: x['t']):
        d = dt.datetime.fromtimestamp(x['t'], dt.timezone.utc).date(); room = daycap - by[d]
        if room <= 1e-9: continue
        k = min(1.0, room / x['cost']); by[d] += x['cost'] * k
        out.append({**x, **{f: x[f] * k for f in ('shares', 'cost', 'fee', 'net')}})
    return out

def gates(main, ctrl, nmin=100):
    """Pre-registered gates. Each can fail. Returns list of (id, text, verdict)."""
    g = []; e, l = split_halves(main); pm = per_dollar(main); sm = summ(main)
    g.append(('G1', 'n >= %d trades after haircut and day cap (else UNPROVEN)' % nmin, 'PASS' if len(main) >= nmin else 'FAIL (UNPROVEN, n=%d)' % len(main)))
    g.append(('G2', 'earlier AND later half per-$ > 0 (scored separately)', 'PASS' if e and l and per_dollar(e) > 0 and per_dollar(l) > 0 else 'FAIL'))
    p = mc2(main); g.append(('G3', 'MC2 placebo p < 0.05 (all)', 'PASS' if p is not None and p < 0.05 else 'FAIL (p=%s)' % p))
    pd = paired_diff(main, ctrl)
    g.append(('G4', 'report window beats same-rule control clock (paired 95% CI lower > 0)', 'NOT EVALUABLE (<5 paired events)' if pd is None else ('PASS' if pd[1] > 0 else 'FAIL') + ' (pairs=%d, diff CI %.3f..%.3f)' % pd))
    g.append(('G5', 'net ex top-3 trades > 0', 'PASS' if sm.get('net_ex_top3', -1) > 0 else 'FAIL'))
    ci = boot_event(main); g.append(('G6', 'event-clustered 95% CI lower bound > 0', 'NO DATA' if ci is None else ('PASS' if ci[0] > 0 else 'FAIL') + ' (%.3f..%.3f)' % ci))
    return g

def report(main, ctrl, span_days, cap, daycap, delta, hold_note):
    L = []; capped = apply_daycap(main, daycap); e, l = split_halves(capped)
    L.append('CONFIG delta=%ds %s cap=$%g daycap=$%g' % (delta, hold_note, cap, daycap))
    for nm, t in (('ALL', capped), ('EARLIER HALF', e), ('LATER HALF', l), ('CONTROL (R-1d)', ctrl)): L.append('%-14s %s' % (nm, summ(t)))
    if capped:
        fr = sum(x['fill_ratio'] for x in capped) / len(capped); dp = sorted(x['depth_usd'] for x in capped)[len(capped) // 2]
        L.append('DEPTH own-token $ under %.2f at decision: median %.0f; mean fill ratio of $%g cap (paper walk) %.2f' % (THR, dp, cap, fr))
        s = summ(capped); L.append('$/day = %.2f over %.1f book days (%.2f%% of $200/trade) %s' % (s['net'] / span_days if span_days else float('nan'), span_days, 100 * (s['net'] / span_days / 200 if span_days else 0), 'FLOOR/UNPROVEN (n<100)' if s['n'] < 100 else ''))
    for gid, txt, v in gates(capped, ctrl): L.append('%s %s: %s' % (gid, txt, v))
    return L

def fetch_outcomes(events, out):
    res = {}
    for e in events:
        try: x = json.load(urllib.request.urlopen('https://gamma-api.polymarket.com/events?id=%s' % e, timeout=30))[0]
        except Exception: res[str(e)] = None; continue
        ms = {}
        for m in x.get('markets', []):
            op = json.loads(m['outcomePrices']) if isinstance(m.get('outcomePrices'), str) else m.get('outcomePrices')
            fs = m.get('feeSchedule') or {}
            ms[m['conditionId']] = dict(final=op, closed=m.get('closed'), rate=fs.get('rate'), delay_s=m.get('secondsDelay'))
        res[str(e)] = dict(end=x.get('endDate'), markets=ms)
    json.dump(res, open(out, 'w'))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--books', required=True); ap.add_argument('--fetch'); ap.add_argument('--outcomes'); ap.add_argument('--release')
    ap.add_argument('--delta', type=int, default=300, help='seconds after R; pre-registered primary 300, sweep 60/300/900/3600')
    ap.add_argument('--cap', type=float, default=200.); ap.add_argument('--daycap', type=float, default=2000.)
    ap.add_argument('--paper-to-live', type=float, default=1.4); ap.add_argument('--hold', type=float, default=None, help='override per-market delay (s)')
    a = ap.parse_args(); rows = [json.loads(l) for l in open(a.books)]
    if a.fetch: fetch_outcomes(sorted({r['event'] for r in rows}), a.fetch); print('wrote', a.fetch); return
    oc = {k: v for k, v in json.load(open(a.outcomes)).items() if v}; ex = json.load(open(a.release)) if a.release else None
    hold_of = (lambda m: a.hold) if a.hold is not None else (lambda m: float(m.get('delay_s') or 0))
    R_of = lambda ev: release_time(ev, oc, ex)
    main_t, sk = run(rows, oc, R_of, a.delta, hold_of, a.cap, a.paper_to_live)
    ctrl, skc = run(rows, oc, R_of, a.delta, hold_of, a.cap, a.paper_to_live, shift=-86400)
    span = (max(r['t'] for r in rows) - min(r['t'] for r in rows)) / 86400 if rows else 0
    print('markets recorded: %d; traded: %d; skipped: %s; control traded: %d; release source: %s' % (len({r['cond'] for r in rows}), len(main_t), sk, len(ctrl), 'exact+gamma' if ex else 'gamma endDate'))
    print('\n'.join(report(main_t, ctrl, span, a.cap, a.daycap, a.delta, 'hold=%s' % ('per-market secondsDelay' if a.hold is None else a.hold))))
    for x in sorted(main_t, key=lambda x: x['t']): print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()}))

if __name__ == '__main__': main()
