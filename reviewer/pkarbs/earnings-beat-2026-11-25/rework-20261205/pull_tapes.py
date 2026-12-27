import json,subprocess,urllib.request,concurrent.futures as cf,os,time
d=json.load(open('/home/user/pk-rev/reviewer/pkarbs/earnings-beat-2026-11-25/closed.json'))
os.makedirs('tapes',exist_ok=True)
def get(q):
    for i in range(4):
        try: return json.loads(subprocess.run(["curl","-s","--max-time","30","https://data-api.polymarket.com/v2/trades?"+q],capture_output=True,text=True).stdout)
        except Exception as e: err=e; time.sleep(1+i)
    raise err
def one(r):
    p=f"tapes/{r['cid']}.json"
    if os.path.exists(p) or not r.get('cid') or not r.get('yes_token'): return 0
    rows=[];cur=None
    for _ in range(20):
        j=get(f"condition={r['cid']}&limit=500"+(f"&cursor={cur}" if cur else ""))
        if 'data' not in j: return -1
        b=j['data']; assert all(x['condition_id']==r['cid'] for x in b); rows+=b
        cur=(j.get('pagination') or {}).get('next_cursor')
        if not cur: break
    tape=sorted((x['timestamp'],x['price'] if x['token_id']==r['yes_token'] else 1-x['price'],x['size']*x['price'],x.get('side'),x['token_id']==r['yes_token']) for x in rows)
    json.dump(tape,open(p,'w')); return 1
with cf.ThreadPoolExecutor(8) as ex: res=list(ex.map(lambda r:(lambda:one(r))() if True else 0,d))
print(sum(1 for x in res if x==1),sum(1 for x in res if x==-1))
