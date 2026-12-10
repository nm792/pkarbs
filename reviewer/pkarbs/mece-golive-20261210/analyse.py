import json,collections,datetime as dt,urllib.request,gzip,os
R=json.load(open('/tmp/mece/fills_all.json'))
for r in R: r['t']=dt.datetime.fromisoformat(r['t'])
EC='/tmp/mece/events_cache.json'; ec=json.load(open(EC)) if os.path.exists(EC) else {}
def ev(slug):
    if slug not in ec:
        u='https://gamma-api.polymarket.com/events?slug='+slug
        raw=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'paper-score'}),timeout=30).read()
        d=json.loads(raw); e=d[0] if d else {}
        ec[slug]=[{'cond':m.get('conditionId'),'q':m.get('question'),'closed':m.get('closed'),'op':m.get('outcomePrices'),'active':m.get('active')} for m in e.get('markets',[])]
    return ec[slug]
# clusters
by=collections.defaultdict(list)
for r in R: by[(r['file'],r['sid'])].append(r)
cl=[]
for k,fl in by.items():
    fl.sort(key=lambda r:r['t']); cur=[fl[0]]
    for r in fl[1:]:
        if (r['t']-cur[-1]['t']).total_seconds()>20: cl.append((k,cur)); cur=[r]
        else: cur.append(r)
    cl.append((k,cur))
out=[]
for (f,sid),fl in cl:
    e=fl[0]['ev']; legs=ev(e) if e else []
    nlegs=len(legs); yes=sum(1 for m in legs if m['op'] and json.loads(m['op'])[0]=='1')
    buys=collections.Counter(); sells=collections.Counter(); bcost=collections.Counter()
    for r in fl:
        if r['side']=='BUY': buys[r['cond']]+=r['q']; bcost[r['cond']]+=r['q']*r['px']
        else: sells[r['cond']]+=r['q']
    nfire=len({r['cond'] for r in fl})
    full = len(buys)==nlegs and nlegs>0
    cs=min(buys.values()) if full else 0.0
    pnl=sum((r['q'] if r['side']=='BUY' else -r['q'])*(r['v']-r['px'])-r['fee'] for r in fl)
    fees=sum(r['fee'] for r in fl)
    # locked edge from complete sets: cs*(n-1) - sum over legs cs*avg buy px
    locked = cs*(nlegs-1)-sum(cs*bcost[c]/buys[c] for c in buys) if cs>0 else 0.0
    out.append(dict(file=f,sid=sid,ev=e,t0=fl[0]['t'].isoformat()[:19],nlegs=nlegs,yes=yes,legs_bought=len(buys),cs=cs,pnl=round(pnl,4),fees=round(fees,4),locked_gross=round(locked,4),buy_cost=round(sum(bcost.values()),2),maker=sum(r['liq']=='MAKER' for r in fl),nfills=len(fl),sold=sum(sells.values()),walk='walk' in f))
json.dump(ec,open(EC,'w')); json.dump(out,open('/tmp/mece/clusters.json','w'),indent=0)
print(len(out),'fire clusters')
