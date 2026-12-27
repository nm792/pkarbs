"""Central-bank decision pickoff, same rule as macro_bt.py (PK-022) but R = official/agency clock from event-map release_utc
(IT calendar 48f19d0505). Entry: first taker BUY of the resolved-winning token at/after R+L, price<=0.97. Size=min(USD/p, taker shares at <=p+0.02 in 30 s).
Fee: market feeSchedule rate (0 if none) and fee05 conservative column. Hold to resolution. Output per event; $ per event, n events, period.
Usage: cb_bt.py event-map-polymarket.csv OUT.json  (read-only network: gamma, data-api v2/trades)."""
import csv,json,subprocess,sys,os,time,datetime as dt,concurrent.futures as cf
sys.path.insert(0,'.'); import macro_bt as M
def get(u):
    for i in range(5):
        try: return json.loads(subprocess.run(["curl","-s","--compressed","--max-time","40",u],capture_output=True,text=True).stdout)
        except Exception: time.sleep(1+i)
    return None
def tape(cid,toks):
    rows=[];cur=None
    for _ in range(80):
        j=get(f"https://data-api.polymarket.com/v2/trades?condition={cid}&limit=500"+(f"&cursor={cur}" if cur else ""))
        if not j or 'data' not in j: return None
        rows+=j['data']; cur=(j.get('pagination') or {}).get('next_cursor')
        if not cur: break
    o=[[x['timestamp'],x.get('side'),toks.index(x['token_id']) if x['token_id'] in toks else -1,x['size'],x['price']] for x in rows]
    o.sort(key=lambda z:z[0]); return o
def R_of(s): return dt.datetime.strptime(s,"%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc).timestamp()
def one(x):
    e=get("https://gamma-api.polymarket.com/events?slug="+x['slug'])
    if not e: return dict(slug=x['slug'],err='gamma')
    e=e[0]; R=R_of(x['release_utc']); mk=[]
    for m in e['markets']:
        try: toks=json.loads(m['clobTokenIds']); pr=[float(v) for v in json.loads(m['outcomePrices'])]
        except Exception: continue
        if len(toks)!=2 or max(pr)<0.99: continue
        mk.append(dict(cid=m['conditionId'],toks=toks,win=0 if pr[0]>pr[1] else 1,fee=(m.get('feeSchedule') or {}).get('rate') or 0))
    out=dict(slug=x['slug'],series=x['series'],R=R,n_mk=len(mk),tapes={})
    for m in mk:
        t=tape(m['cid'],m['toks'])
        if t is not None: out['tapes'][m['cid']]=dict(t=t,win=m['win'],fee=m['fee'])
    return out
def score(ev,L,usd):
    r=[]
    for e in ev:
        if 'tapes' not in e: continue
        sa=sb=0; fills=[]
        for c,m in e['tapes'].items():
            for z in m['t']:
                if e['R']-120<=z[0]<e['R']: sa+=1
                elif e['R']<=z[0]<e['R']+60: sb+=1
        for c,m in e['tapes'].items():
            en=M.entry(m['t'],m['win'],e['R'],L,usd)
            if en: p=en['price'];s=en['size'];fills.append((s*(1-p-m['fee']*p*(1-p)),s*(1-p-0.05*p*(1-p)),s*p))
        r.append(dict(slug=e['slug'],series=e['series'],R=e['R'],valid=(sb>=5 and sb>=3*sa),fills=len(fills),pnl=sum(f[0] for f in fills),pnl05=sum(f[1] for f in fills),stake=sum(f[2] for f in fills)))
    return r
if __name__=="__main__":
    rows=[x for x in csv.DictReader(open(sys.argv[1])) if x['category']=='central_bank' and x['closed']=='True' and x['release_utc']]
    ev=list(cf.ThreadPoolExecutor(6).map(one,rows))
    json.dump(ev,open(sys.argv[2]+'.tapes.json','w'))
    res={}
    for usd in (200,1000):
        for L in (2,5,15,60):
            r=score(ev,L,usd)
            for tag,sub in (('ALL',r),('VALID',[x for x in r if x['valid']])):
                days={x['R']//86400 for x in sub}; tot=sum(x['pnl'] for x in sub)
                res[f"{tag}|cap{usd}|L{L}"]=dict(events=len(sub),with_fills=sum(1 for x in sub if x['fills']),release_days=len(days),total=round(tot),total05=round(sum(x['pnl05'] for x in sub)),stake=round(sum(x['stake'] for x in sub)),
                   per_calendar_day=round(tot/((dt.date(2026,12,10)-dt.date(2025,6,6)).days+1),1))
    json.dump(res,open(sys.argv[2],'w'),indent=1)
    for k,v in res.items(): print(k,v)
