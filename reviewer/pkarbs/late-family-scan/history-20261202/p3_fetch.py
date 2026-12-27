import json,subprocess,sys,datetime as dt,concurrent.futures as cf
sys.path.insert(0,'.')
import ll_live as LV
D=sys.argv[1]
def g(u):
    try: return json.loads(subprocess.run(['curl','-s','--compressed',u],capture_output=True,text=True,timeout=60).stdout or 'null')
    except Exception: return None
fams=list(LV.SERIES_P3)
def evs(s):
    n=300 if '15m' in s else 60; out=[]; off=0
    while len(out)<n:
        e=g(f'https://gamma-api.polymarket.com/events?series_slug={s}&closed=true&limit=100&offset={off}&order=endDate&ascending=false') or []
        if not e: break
        out+=e; off+=100
    return s,out[:n]
with cf.ThreadPoolExecutor(8) as ex: E=dict(ex.map(evs,fams))
jobs=[]
for s,es in E.items():
    for e in es:
        ms=e.get('markets') or []
        if len(ms)!=1 or not ms[0].get('outcomePrices'): continue
        m=ms[0]
        end=int(dt.datetime.fromisoformat((m.get('endDate') or e['endDate']).replace('Z','+00:00')).timestamp())
        jobs.append(dict(series=s,slug=m['slug'],end=end,toks=json.loads(m['clobTokenIds']),px=json.loads(m['outcomePrices']),vol=m.get('volumeNum') or 0,
                         rate=(m.get('feeSchedule') or {}).get('rate',0.0) if m.get('feesEnabled') else 0.0,arms=[list(a) for a in LV.ALL[s]]))
def work(j):
    span=max(a[1] for a in j['arms'])+60
    j['h']=[(g(f"https://clob.polymarket.com/prices-history?market={t}&startTs={j['end']-span}&endTs={j['end']}&fidelity=1") or {}).get('history',[]) for t in j['toks']]
    return j
with cf.ThreadPoolExecutor(16) as ex: out=list(ex.map(work,jobs))
json.dump(out,open(D+'/hist.json','w'))
print({s:len(v) for s,v in E.items()}); print(len(out), sum(1 for j in out if j['h'][0] and j['h'][1]))
