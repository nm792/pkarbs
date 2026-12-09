import json,subprocess,os,time,sys,concurrent.futures as cf
d=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
def get(q):
    for i in range(5):
        try: return json.loads(subprocess.run(["curl","-s","--max-time","30","https://data-api.polymarket.com/v2/trades?"+q],capture_output=True,text=True).stdout)
        except Exception: time.sleep(1+i)
    return {}
def one(r):
    p=f"{out}/{r['cid']}.json"
    if os.path.exists(p): return 0
    rows=[];cur=None
    for _ in range(40):
        j=get(f"condition={r['cid']}&limit=500"+(f"&cursor={cur}" if cur else ""))
        if 'data' not in j: return -1
        b=j['data']; assert all(x['condition_id']==r['cid'] for x in b); rows+=b
        cur=(j.get('pagination') or {}).get('next_cursor')
        if not cur: break
    else: return -2
    tape=sorted((x['timestamp'],x['price'],x['size'],x.get('side'),x['token_id']==r['yes_token']) for x in rows)
    json.dump(tape,open(p,'w')); return 1
with cf.ThreadPoolExecutor(8) as ex: res=list(ex.map(one,d))
import collections; print(collections.Counter(res))
