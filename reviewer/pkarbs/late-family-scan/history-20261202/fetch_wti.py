import json,subprocess,sys,datetime as dt,concurrent.futures as cf
D=sys.argv[1]
def g(u):
    try: return json.loads(subprocess.run(['curl','-s','--compressed',u],capture_output=True,text=True,timeout=60).stdout or '{}')
    except Exception: return {}
jobs=[]
for s in ['wti-up-or-down-15m','wti-up-or-down-1h']:
    for e in json.load(open(D+s+'.json')):
        m=e['markets'][0]
        if m.get('outcomePrices') is None: continue
        end=int(dt.datetime.fromisoformat(m['endDate'].replace('Z','+00:00')).timestamp())
        jobs.append(dict(series=s,slug=m['slug'],end=end,toks=json.loads(m['clobTokenIds']),px=json.loads(m['outcomePrices']),vol=m.get('volumeNum'),rate=(m.get('feeSchedule') or {}).get('rate',0.01)))
def work(j):
    span=900 if '15m' in j['series'] else 3600
    j['h']=[g(f"https://clob.polymarket.com/prices-history?market={t}&startTs={j['end']-span}&endTs={j['end']}&fidelity=1").get('history',[]) for t in j['toks']]
    return j
with cf.ThreadPoolExecutor(12) as ex: out=list(ex.map(work,jobs))
json.dump(out,open(D+'hist.json','w'))
print(len(out), sum(1 for j in out if j['h'][0] and j['h'][1]))
