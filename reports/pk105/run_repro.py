import sys, json
sys.path.insert(0,'/tmp/w/kpi')
import kpi_ladder as k
base='/tmp/w/marketlens-releases/'
rel=[('Micron EPS beat 17 Dec','edgar-Micron-MU/5a4d84e1-a52d-51c3-9a98-35b24aa4eb09.jsonl.gz',1797541320000,'SEC 8-K 21:02:00Z'),
     ('Oracle EPS beat 14 Dec','edgar-Oracle-ORCL/162d16ae-feee-5ded-8d71-1f0925f07d7a.jsonl.gz',1797282902000,'SEC 8-K 21:15:02Z')]
evs=[]
for n,p,R,src in rel:
    se=k.ml_series(base+p)
    e=k.score_event(n,R,src,[('EPS beat YES',se,'Yes')])
    evs.append(e)
    r=e['rows'][0][1]
    print(n,r['result'],'pre-R stale $',round(r['pre_stale_usd'],2),{ (L,c):round(v['pnl'],2) for (L,c),v in r['fills'].items() if c==200})
    # hindsight diagnostic: max recorded stale $ at any instant (not an entry rule)
    mx=max((sum(p_*q for p_,q in a if p_<k.MAXP),t-R) for t,b,a in se['Yes'])
    print('   max resting ask $ below 0.95 at any instant (hindsight diagnostic):',round(mx[0],2),'at',mx[1],'ms rel R')
day=lambda t:t//86400000
for L in (100,500,1000):
    print(L, {c:{kk:(round(vv,2) if isinstance(vv,float) else vv) for kk,vv in k.risk(evs,L,c,day).items() if kk!='per_day'} for c in (25,200)})
