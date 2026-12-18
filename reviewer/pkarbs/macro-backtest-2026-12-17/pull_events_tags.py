"""Same as pull_events.py but unions the event-map tag list (macro-indicators, kpis, economic-policy, fed, fed-rates, inflation, jobs, gdp, economy, earnings): the PK-022 population. Usage: OUT.json"""
import json,subprocess,sys
TAGS=["macro-indicators","kpis","economic-policy","fed","fed-rates","inflation","jobs","gdp","economy","earnings"]
def get(u):
    for i in range(5):
        try: return json.loads(subprocess.run(["curl","-s","--compressed","--max-time","60",u],capture_output=True,text=True).stdout)
        except Exception: pass
    return []
ev={}
for tag in TAGS:
    off=0
    while off<6000:
        b=get(f"https://gamma-api.polymarket.com/events?tag_slug={tag}&closed=true&limit=100&offset={off}&end_date_min=2025-06-01")
        if not isinstance(b,list) or not b: break
        for e in b: ev.setdefault(e['id'],dict(e,_tags=set()))['_tags'].add(tag)
        off+=100
        if len(b)<100: break
out=[]
for e in ev.values():
    mk=[]
    for m in e.get('markets',[]):
        try: toks=json.loads(m['clobTokenIds']); pr=[float(x) for x in json.loads(m['outcomePrices'])]
        except Exception: continue
        if len(toks)!=2 or max(pr)<0.99: continue
        mk.append(dict(cid=m['conditionId'],q=m.get('question'),toks=toks,win=0 if pr[0]>pr[1] else 1,fee=(m.get('feeSchedule') or {}).get('rate') or 0,mend=m.get('endDate')))
    out.append(dict(id=e['id'],slug=e['slug'],title=e['title'],end=e.get('endDate'),tags=sorted(e['_tags']),markets=mk))
json.dump(out,open(sys.argv[1],'w'))
import macro_bt as M
print(len(out),"events", sum(1 for e in out if e['markets'] and M.rule_time(e['slug'],e['end'] or '')),"with rule time")
