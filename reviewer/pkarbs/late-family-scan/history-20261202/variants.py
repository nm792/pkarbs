import json,math,collections,bisect
S='/tmp/claude-0/-home-user/76572249-d800-5dc6-9b35-41b681b75fd2/scratchpad/'
H=json.load(open(S+'p3/hist.json'))+json.load(open(S+'wti/hist.json'))
def prep(h):
    h=sorted(h,key=lambda x:x['t']); return [x['t'] for x in h],[x['p'] for x in h]
for j in H: j['hh']=[prep(h) for h in j['h']]
def at(hh,t):
    ts,ps=hh; i=bisect.bisect_right(ts,t)-1
    return ps[i] if i>=0 and t-ts[i]<=180 else None
LEADS={'15m':[840,600,300,120],'1h':[3000,1800,900,300,120],'daily':[10800,3600,1800]}
BANDS=[(0.0,0.60),(0.60,0.75),(0.75,0.90)]
res=collections.defaultdict(list)   # key (series,lead,side,band) -> [(end,pnl_share,vol,ask)]
for j in H:
    if j['px'][0] not in ('0','1') or not (j['h'][0] and j['h'][1]): continue
    kind='15m' if '15m' in j['series'] else '1h' if '-1h' in j['series'] else 'daily'
    for L in LEADS[kind]:
        p=[at(hh,j['end']-L) for hh in j['hh']]
        if None in p: continue
        fav=0 if p[0]>=p[1] else 1
        for side,i in (('fav',fav),('dog',1-fav)):
            ask=round(p[i]+0.01,3)
            if not 0.02<=ask<=0.98: continue
            fp=p[fav]
            band=next((b for b in BANDS if b[0]<=fp<b[1]),None)
            if band is None: continue
            pnl=(1.0 if float(j['px'][i])==1 else 0.0)-ask-j['rate']*ask*(1-ask)
            res[(j['series'],L,side,band)].append((j['end'],pnl,j['vol'] or 0,ask))
rows=[]
for k,v in res.items():
    v.sort(); n=len(v)
    if n<20: continue
    h=n//2; tr=[x[1] for x in v[:h]]; te=[x[1] for x in v[h:]]
    mt=sum(tr)/len(tr); me=sum(te)/len(te); sd=(sum((x-me)**2 for x in te)/max(1,len(te)-1))**.5; se=sd/math.sqrt(len(te))
    rows.append(dict(k=k,n=n,train=mt,test=me,se=se,z=me/se if se else 0,vol=sorted(x[2] for x in v)[n//2],days=(v[-1][0]-v[0][0])/86400+1,v=v))
print('variants tested',len(rows))
sel=[r for r in rows if r['train']>0.03]          # chosen on the first half only
print('selected on train (>+3c)',len(sel))
K=max(1,len(sel))
for r in sel: r['p']=min(1,K*0.5*math.erfc(r['z']/math.sqrt(2)))
surv=[r for r in sel if r['p']<0.05]
surv.sort(key=lambda r:r['p'])
print('survive Bonferroni on the second half:',len(surv))
for r in surv+sorted([r for r in sel if r not in surv],key=lambda r:r['p'])[:12]:
    s,L,side,b=r['k']; v=r['v']
    usd=sum(min(200,0.1*x[2])/x[3]*x[1] for x in v[len(v)//2:])/max(1,(v[-1][0]-v[len(v)//2][0])/86400+1)
    print(f"{s} lead {L//60}m {side} fav-band {b[0]:.2f}-{b[1]:.2f} | n {r['n']} | train {100*r['train']:+.1f}c | test {100*r['test']:+.1f}c (se {100*r['se']:.1f}) | Bonf p {r['p']:.3f} | med vol ${r['vol']:.0f} | test $/day {usd:.2f}")
json.dump([dict(k=list(map(str,r['k'])),n=r['n'],train=r['train'],test=r['test'],se=r['se']) for r in rows],open(S+'variants_out.json','w'))
