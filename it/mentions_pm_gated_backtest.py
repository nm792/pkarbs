#!/usr/bin/env python3
"""I-57 fix backtest: the frozen mentions 10c rule (mentions_pm_daily_scorer.py) with and without the EVENT-TIME GATE (mm_event_time.py).
Same rule, same history, same $200/$2,000 print-based fill model as mentions_pm_depth_backtest.py (a FLOOR on depth: resting asks that never printed are invisible).
Gate: only own-token BUY prints strictly BEFORE the event start parsed from the Gamma rules text count as fills; no parsable start = no bet (fail closed).
Event start is NOT the listing time: the frozen entry window is the first hour after LISTING, which for most events is days before the event, but a late listing
(first hour after the event began) used to be bought mid-event.
Usage: python3 -I mentions_pm_gated_backtest.py --scorer P --depth P --gate P --state DIR --out FILE --freeze ISO [--cap 200] [--daycap 2000]"""
import argparse, collections, datetime as dt, importlib.util, json, os, statistics as S, sys, time, concurrent.futures as cf


def load(n, p):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sys.modules[n] = m; sp.loader.exec_module(m); return m


def gated_trades(trades, sched):
    """trades: cond -> [(t, side, p, sz, oi)]. Keep only prints strictly before sched.start. sched None -> empty (fail closed)."""
    if sched is None: return {c: [] for c in trades}
    return {c: [x for x in v if x[0] < sched.start] for c, v in trades.items()}


def enum_closed_desc(sc, state, since='2024-06-01'):
    """Like sc.enum_closed but keeps description + endDate per event (cache state/events_desc.json). Slim form is sc.slim(x) plus desc, end."""
    fn = os.path.join(state, 'events_desc.json'); cache = json.load(open(fn)) if os.path.exists(fn) else {}
    d = dt.date.fromisoformat(since); end = dt.date.today() + dt.timedelta(days=2)
    if cache: d = max(d, dt.date.today() - dt.timedelta(days=45))
    while d < end:
        e = d + dt.timedelta(days=15); off = 0
        while True:
            r = sc.fetch(f'{sc.GAMMA}/events?tag_slug=mention-markets&closed=true&end_date_min={d}&end_date_max={e}&limit=100&offset={off}')
            if r is None: raise SystemExit('gamma fetch failed for window %s' % d)
            for x in r:
                s = sc.slim(x); s['desc'] = x.get('description') or ''; s['end'] = x.get('endDate'); cache[x['id']] = s
            if len(r) < 100: break
            off += 100
        d = e
    json.dump(cache, open(fn, 'w')); return list(cache.values())


def main():
    ap = argparse.ArgumentParser()
    for k in ('scorer', 'depth', 'gate', 'state', 'out', 'freeze'): ap.add_argument('--' + k, required=True)
    ap.add_argument('--cap', type=float, default=200.); ap.add_argument('--daycap', type=float, default=2000.)
    a = ap.parse_args(); sc = load('sc', a.scorer); db = load('db', a.depth); E = load('E', a.gate); fz = sc.ts(a.freeze); asof = time.time()
    os.makedirs(a.state, exist_ok=True)
    closed = enum_closed_desc(sc, a.state); allev = {e['id']: e for e in closed}
    pool = [e for e in allev.values() if sc.resolved(e)]
    fwd = sorted([e for e in allev.values() if e['markets'] and sc.start(e) >= fz and sc.resolved(e) and sc.start(e) + sc.WIN <= asof], key=sc.start)
    conds = [m['cond'] for e in fwd for m in e['markets']]
    with cf.ThreadPoolExecutor(8) as ex: tr = dict(ex.map(sc.pull_trades, conds))
    miss = [c for c, v in tr.items() if v is None]
    if miss: raise SystemExit('trade pull failed for %d markets' % len(miss))
    bets = {'ungated': [], 'gated': []}; log = []
    for e in fwd:
        t0 = sc.start(e); hist = [h for h in pool if h['fam'] == e['fam'] and h['id'] != e['id'] and sc.settled_at(h) <= t0]
        sched = E.parse_schedule(e['desc'], e['end'])
        row = dict(id=e['id'], title=e['title'], fam=e['fam'], list_t=t0, sched=None if sched is None else dict(kind=sched.kind, start=sched.start, time_known=sched.time_known), hours_list_to_start=None if sched is None else round((sched.start - t0) / 3600, 1))
        for name, trades in (('ungated', tr), ('gated', gated_trades(tr, sched))):
            r = db.sweep(sc, e, hist, trades, t0, a.cap)
            row[name] = None if r is None else dict(cost=round(r['cost'], 2), pnl=round(r['pnl'], 2), n_fills=r['n_fills'])
            if r: bets[name].append(dict(day=db.day(t0), start=t0, cost=r['cost'], pnl=r['pnl'], id=e['id']))
        log.append(row)
    span = max(1.0, (asof - fz) / 86400); mid = fz + (asof - fz) / 2; res = dict(freeze=a.freeze, span_days=round(span, 1), cap=a.cap, daycap=a.daycap, events=len(fwd), no_schedule=sum(1 for r in log if r['sched'] is None), variants={})
    for name, bs in bets.items():
        for label, sel, sp in (('all', bs, span), ('later_half', [b for b in bs if b['start'] >= mid], span / 2)):
            c = db.apply_daycap(sel, a.daycap); net = sum(b['pnl'] for b in c)
            res['variants'][name + '/' + label] = dict(bets=len(c), net=round(net, 2), per_day=round(net / sp, 3), cost=round(sum(b['cost'] for b in c), 2), wins=sum(1 for b in c if b['pnl'] > 0), avg_cost=round(S.mean([b['cost'] for b in c]), 2) if c else 0, at_cap=sum(1 for b in c if b['cost'] >= a.cap * .99))
    res['events_log'] = log; json.dump(res, open(a.out, 'w'), indent=1); print(json.dumps({k: v for k, v in res.items() if k != 'events_log'}, indent=1))


if __name__ == '__main__':
    main()
