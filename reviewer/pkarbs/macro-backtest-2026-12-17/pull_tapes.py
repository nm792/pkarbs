import json,subprocess,os,time,sys,concurrent.futures as cf
sys.path.insert(0,'.'); import macro_bt as M
ev=json.load(open(sys.argv[1])); outd=sys.argv[2]; os.makedirs(outd,exist_ok=True)
mk=[(m['cid'],m['toks']) for e in ev if M.rule_time(e['slug'],e['end'] or '') for m in e['markets']]
def get(q):
    for i in range(5):
        try: return json.loads(subprocess.run(["curl","-s","--compressed","--max-time","40","https://data-api.polymarket.com/v2/trades?"+q],capture_output=True,text=True).stdout)
        except Exception: time.sleep(1+2*i)
    return {}
def one(a):
    cid,toks=a; p=f"{outd}/{cid}.json"
    if os.path.exists(p): return 0
    rows=[];cur=None
    for _ in range(80):
        j=get(f"condition={cid}&limit=500"+(f"&cursor={cur}" if cur else ""))
        if 'data' not in j: return -1
        rows+=j['data']; cur=(j.get('pagination') or {}).get('next_cursor')
        if not cur: break
    out=[[x['timestamp'],x.get('side'),toks.index(x['token_id']) if x['token_id'] in toks else -1,x['size'],x['price']] for x in rows]
    out.sort(key=lambda z:z[0]); json.dump(out,open(p,'w')); return 1
t=time.time()
with cf.ThreadPoolExecutor(10) as ex: r=list(ex.map(one,mk))
print("markets",len(mk),"ok",sum(1 for x in r if x==1),"fail",sum(1 for x in r if x==-1),round(time.time()-t))
