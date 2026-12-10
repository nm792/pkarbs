import json,random,collections,datetime as dt,statistics
R=json.load(open('/tmp/mece/fills_all.json')); X=json.load(open('/tmp/mece/decomp.json'))
for r in R: r['t']=dt.datetime.fromisoformat(r['t'])
ec=json.load(open('/tmp/mece/events_cache.json'))
def run(post_only):
    fl=[r for r in R if 'walk' not in r['file'] and ((r['file']>='mm-20261204')==post_only or post_only is None)]
    # net position per (file,sid,cond) -> held shares at settlement and avg buy px
    pos=collections.defaultdict(lambda:[0.0,0.0,0.0,None,None])  # net q, buy q, buy cost, v, ev
    tot=0.0
    for r in fl:
        s=r['q'] if r['side']=='BUY' else -r['q']
        tot+= s*(r['v']-r['px'])-r['fee']
        p=pos[(r['file'],r['sid'],r['cond'])]; p[0]+=s; p[3]=r['v']; p[4]=r['ev']
        if s>0: p[1]+=s; p[2]+=s*r['px']
    # group by set: complete sets = min net over all event legs (if all legs held)
    sets=collections.defaultdict(dict)
    for (f,sid,c),p in pos.items(): sets[(f,sid,p[4])][c]=p
    lot=[]   # (held shares, win prob under null=avg px, outcome v) for leftovers beyond complete sets
    for (f,sid,e),legs in sets.items():
        n=len(ec[e]); cs=min(p[0] for p in legs.values()) if len(legs)==n else 0.0
        cs=max(cs,0)
        for c,p in legs.items():
            h=p[0]-cs
            if abs(h)>1e-6: lot.append((h,p[2]/p[1] if p[1] else 0.5,p[3]))
    obs=sum(h*(v-pp) for h,pp,v in lot)
    N=100000; ge=0; sims=[]
    rnd=random.Random(1)
    for _ in range(N):
        s=sum(h*((1.0 if rnd.random()<pp else 0.0)-pp) for h,pp,v in lot); sims.append(s)
        ge+= s>=obs-1e-9
    fixed=tot-obs
    return dict(total=round(tot,2),leftover_obs=round(obs,2),fixed_part=round(fixed,2),n_leftover_positions=len(lot),p_leftover=ge/N,p_total_gt0=sum(fixed+s>0 for s in sims)/N,sd=round(statistics.pstdev(sims),2))
print('4Dec-9Dec window',run(True)); print('29Nov-9Dec all',run(None))
