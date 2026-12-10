#!/usr/bin/env python3
"""Re-score the Nautilus paper mentions fills (30 Nov-3 Dec 2026) split BEFORE vs AT/AFTER the true event start (I-57 fix).
Inputs: fills_raw.json (MENTIONS-* order rows with filled_qty>0 from nm792/trading-test branch dialogue, dialogue/from_agent/pkarbs/hourly/mm-2026*-fills.csv, all git versions, deduped by client_order_id),
        gamma_markets.json (Gamma /markets?condition_ids=..&closed=true, read 10 Dec 2026).
Event start = mm_event_time.parse_schedule(description). P&L per fill = (payout - avg_px) * filled_qty - commission (hold to resolution; payout from Gamma outcomePrices).
Time used = order ts_init (submit); `straddle` = submitted before start but last update after start.
Usage: python3 -I rescore_event_time.py [--out out.json]"""
import json, sys, re, os, collections, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'mentions-mece-paper'))
import mm_event_time as E


def ts(s): return dt.datetime.fromisoformat(s).timestamp()


def score(fills, meta):
    out = []
    for r in fills:
        c, tok = r['instrument_id'].split('.')[0].split('-', 1); m = meta[c]
        oi = json.loads(m['clobTokenIds']).index(tok); win = float(json.loads(m['outcomePrices'])[oi])
        q, p = float(r['filled_qty']), float(r['avg_px']); fee = float(re.findall(r'[\d.]+', r['commissions'])[0]) if r['commissions'] else 0.0
        sch = E.parse_schedule(m['description'], m['endDate']); t = ts(r['ts_init']); tl = ts(r['ts_last'])
        out.append(dict(cond=c, q=m['question'], event=m['event_title'], side='YES' if oi == 0 else 'NO', qty=q, px=p, cost=q * p, pnl=(win - p) * q - fee, win=win, t=r['ts_init'],
                        kind=sch.kind if sch else None, time_known=sch.time_known if sch else None, start=sch.start if sch else None,
                        pre=bool(sch and E.gate(sch, t)), straddle=bool(sch and t < sch.start <= tl), hours_from_start=None if not sch else round((t - sch.start) / 3600, 2)))
    return out


def summ(rows):
    return dict(n=len(rows), cost=round(sum(x['cost'] for x in rows), 2), pnl=round(sum(x['pnl'] for x in rows), 2), wins=sum(1 for x in rows if x['win'] == 1))


if __name__ == '__main__':
    fills = json.load(open(os.path.join(HERE, 'fills_raw.json'))); meta = json.load(open(os.path.join(HERE, 'gamma_markets.json')))
    rows = score(fills, meta); res = dict(all=summ(rows), blocked_by_gate=summ([x for x in rows if not x['pre']]), allowed_pre_start=summ([x for x in rows if x['pre']]))
    by = collections.defaultdict(list)
    for x in rows: by[(x['event'], x['kind'], x['time_known'])].append(x)
    res['by_event'] = [dict(event=k[0], kind=k[1], time_known=k[2], **summ(v), pre=summ([x for x in v if x['pre']]), post=summ([x for x in v if not x['pre']]), straddle=sum(x['straddle'] for x in v)) for k, v in by.items()]
    res['rows'] = rows
    json.dump(res, open(os.path.join(HERE, 'rescore_out.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'rows'}, indent=1))
