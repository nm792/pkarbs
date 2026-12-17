"""Pull every CLOSED event on Gamma tag macro-indicators (id 102000) with end_date_min; keep markets with resolved outcomes.
Usage: pull_events.py OUT.json [since]. Read-only network."""
import json,subprocess,sys,collections
since=sys.argv[2] if len(sys.argv)>2 else '2025-06-01'
def get(u):
    for i in range(5):
        try: return json.loads(subprocess.run(["curl","-s","--compressed","--max-time","60",u],capture_output=True,text=True).stdout)
        except Exception: pass
    raise SystemExit("fail "+u)
ev=[];off=0
while True:
    b=get(f"https://gamma-api.polymarket.com/events?tag_slug=macro-indicators&closed=true&limit=100&offset={off}&end_date_min={since}")
    if not b: break
    ev+=b; off+=100
    if len(b)<100: break
out=[]
for e in ev:
    mk=[]
    for m in e.get('markets',[]):
        try: toks=json.loads(m['clobTokenIds']); pr=[float(x) for x in json.loads(m['outcomePrices'])]
        except Exception: continue
        if len(toks)!=2 or max(pr)<0.99: continue
        mk.append(dict(cid=m['conditionId'],q=m.get('question'),toks=toks,win=0 if pr[0]>pr[1] else 1,fee=(m.get('feeSchedule') or {}).get('rate') or 0,mend=m.get('endDate')))
    out.append(dict(id=e['id'],slug=e['slug'],title=e['title'],end=e.get('endDate'),markets=mk))
json.dump(out,open(sys.argv[1],'w'))
print(len(ev),"events",sum(len(x['markets']) for x in out),"resolved markets")
c=collections.Counter((x['end'] or '')[11:16] for x in out);print(c.most_common(8))
