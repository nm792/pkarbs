import json,subprocess,os,time,sys,concurrent.futures as cf
d=json.load(open('/home/user/rv/reviewer/pkarbs/earnings-beat-2026-11-25/closed.json'))
os.makedirs('tapes2',exist_ok=True)
def get(q):
    err=None
    for i in range(5):
        try:
            o=subprocess.run(["curl","-s","--max-time","40","https://data-api.polymarket.com/v2/trades?"+q],capture_output=True,text=True).stdout
            return json.loads(o)
        except Exception as e: err=e; time.sleep(1+2*i)
    raise err
def one(r):
    p=f"tapes2/{r['cid']}.json"
    if os.path.exists(p) or not r.get('cid') or not r.get('yes_token'): return 0
    rows=[];cur=None
    for _ in range(60):
        j=get(f"condition={r['cid']}&limit=500"+(f"&cursor={cur}" if cur else ""))
        if 'data' not in j: return -1
        b=j['data']; rows+=b
        cur=(j.get('pagination') or {}).get('next_cursor')
        if not cur: break
    out=[[x['timestamp'],x.get('side'),1 if x['token_id']==r['yes_token'] else 0,x['size'],x['price'],(x.get('transaction_hash') or '')[:12],x.get('proxy_wallet','')[:8]] for x in rows]
    out.sort(key=lambda z:z[0]); json.dump(out,open(p,'w')); return 1
t=time.time()
with cf.ThreadPoolExecutor(10) as ex: res=list(ex.map(one,d))
print("done",sum(1 for x in res if x==1),"fail",sum(1 for x in res if x==-1),time.time()-t,flush=True)
