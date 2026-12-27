import json,sys,statistics as S,datetime as dt,collections,macro_bt as M,classify as C
ev=[e for e in json.load(open(sys.argv[1])) if e['markets'] and M.rule_time(e['slug'],e['end'] or '')]
span=(dt.date(2026,12,10)-dt.date(2025,6,6)).days+1
out={}
for cap in (200,1000):
  for L in (2,5,15,60):
    res=M.run(ev,'/tmp/mb/tapes',L,usd=cap); by=collections.defaultdict(list)
    for r,e in zip(res,[e for e in ev]): 
        r['type']=C.typ(e)
    for r in res:
        if not r['valid']: continue
        fl=[x for x in r['rows'] if x['fill']]
        by[r['type']].append((dt.datetime.fromtimestamp(r['R'],dt.timezone.utc).strftime('%Y-%m-%d'),sum(x['pnl'] for x in fl),sum(x['stake'] for x in fl),len(fl)))
    for t,rows in list(by.items())+[('ALL',[x for v in by.values() for x in v])]:
        days=collections.defaultdict(float);stk=0
        for d,p,s,n in rows: days[d]+=p; stk+=s
        tot=sum(days.values())
        out[f"{t}|cap{cap}|L{L}"]=dict(events=len(rows),release_days=len(days),total=round(tot),stake=round(stk),per_release_day=round(tot/max(1,len(days))),per_calendar_day=round(tot/span,1),pct_per_dollar=round(100*tot/stk,1) if stk else None)
json.dump(out,open('rerun_wide.json','w'),indent=1)
for k,v in out.items():
    if k.endswith('L2') or k.endswith('L5') or k.endswith('L15'): print(k,v)
