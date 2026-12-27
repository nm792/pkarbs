"""Pull Polymarket trade tapes for a list of events [{slug,R,...}] (Gamma by slug, data-api v2/trades per condition). Saves tapes_<tag>/<slug>.json. Usage: gen_pull.py list.json outdir"""
import json,subprocess,sys,os,time,concurrent.futures as cf
def get(u):
    for i in range(5):
        try:
            o=subprocess.run(["curl","-s","--compressed","--max-time","50",u],capture_output=True,text=True).stdout
            return json.loads(o)
        except Exception: time.sleep(1+2*i)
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
def one(x):
    p=f"{sys.argv[2]}/{x['slug']}.json"
    if os.path.exists(p): return 0
    e=get("https://gamma-api.polymarket.com/events?slug="+x['slug'])
    if not e: return -1
    e=e[0]; mk=[]
    for m in e['markets']:
        try: toks=json.loads(m['clobTokenIds']); pr=[float(v) for v in json.loads(m['outcomePrices'])]
        except Exception: continue
        if len(toks)!=2 or max(pr)<0.99: continue
        mk.append(dict(cid=m['conditionId'],toks=toks,win=0 if pr[0]>pr[1] else 1,fee=(m.get('feeSchedule') or {}).get('rate') or 0))
    out=dict(x,n_mk=len(mk),tapes={})
    for m in mk:
        t=tape(m['cid'],m['toks'])
        if t is not None: out['tapes'][m['cid']]=dict(t=t,win=m['win'],fee=m['fee'])
    json.dump(out,open(p,'w')); return 1
if __name__=="__main__":
    os.makedirs(sys.argv[2],exist_ok=True); L=json.load(open(sys.argv[1])); t=time.time()
    with cf.ThreadPoolExecutor(8) as ex: r=list(ex.map(one,L))
    print("events",len(L),"new",sum(1 for v in r if v==1),"cached",sum(1 for v in r if v==0),"fail",sum(1 for v in r if v==-1),round(time.time()-t))
