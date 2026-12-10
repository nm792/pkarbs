import csv,json,glob,os,re,sys,gzip,urllib.request,collections,datetime as dt
D='/tmp/mece/data'; CACHE='/tmp/mece/gamma_cache.json'
cache=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def _get(u):
    r=urllib.request.Request(u,headers={'Accept-Encoding':'gzip','User-Agent':'paper-score'})
    raw=urllib.request.urlopen(r,timeout=30).read()
    try: raw=gzip.decompress(raw)
    except OSError: pass
    return json.loads(raw)
def gm(c):
    if c not in cache:
        d=_get('https://gamma-api.polymarket.com/markets?condition_ids='+c) or _get('https://gamma-api.polymarket.com/markets?closed=true&condition_ids='+c)
        m=d[0] if d else None
        cache[c]=None if not m else {k:m.get(k) for k in ('closed','clobTokenIds','outcomePrices','question','slug','negRisk','events','umaResolutionStatus','closedTime','endDate')}
        if cache[c] and cache[c].get('events'): cache[c]['events']=[{'slug':e.get('slug'),'id':e.get('id')} for e in cache[c]['events']]
    return cache[c]
def sv(m,tok):
    if not m or not m.get('closed'): return None
    t=json.loads(m['clobTokenIds']); p=[float(x) for x in json.loads(m['outcomePrices'])]
    v=p[t.index(tok)]; return v if v in (0.0,1.0) else None
def comm(s): return sum(float(x) for x in re.findall(r'([0-9.]+) [A-Za-z]+',s or ''))
def ts(s): return dt.datetime.fromisoformat(s.replace(' ','T')[:26]+'+00:00') if s else None
rows=[]
for p in sorted(glob.glob(D+'/mm-*fills*.csv')):
    for r in csv.DictReader(open(p)):
        if not r.get('strategy_id','').startswith('MECE'): continue
        q=float(r.get('filled_qty') or 0)
        if q<=0: continue
        cond,tok=r['instrument_id'].split('.')[0].split('-')
        m=gm(cond)
        rows.append(dict(file=os.path.basename(p),sid=r['strategy_id'],cond=cond,tok=tok,side=r['side'],q=q,px=float(r['avg_px']),lim=float(r['price']),oq=float(r['quantity']),fee=comm(r['commissions']),liq=r['liquidity_side'],t=ts(r['ts_last']),v=sv(m,tok),slug=(m or {}).get('slug'),ev=((m or {}).get('events') or [{}])[0].get('slug'),tif=r['time_in_force']))
json.dump(cache,open(CACHE,'w'))
json.dump([dict(r,t=r['t'].isoformat()) for r in rows],open('/tmp/mece/fills_all.json','w'))
print(len(rows),'MECE fills;', 'unsettled', sum(r['v'] is None for r in rows))
