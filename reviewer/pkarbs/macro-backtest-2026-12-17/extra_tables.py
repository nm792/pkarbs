"""PK-031 tables: cap-vs-depth per calendar day, ex-top-N sensitivity, per-series lines. Reads the same inputs as uncapped.py. Usage: extra_tables.py events.json tapedir cb_tapes.json"""
import sys,json,collections,uncapped as U
us=U.load_us(sys.argv[1],sys.argv[2]); cb=U.load_cb(sys.argv[3])
for e in us+cb: e['valid']=U.burst(e['markets'],e['R'])
out={}
print("CAP TABLE ($ per calendar day, 553 d; valid-R events; L=2 s; fee-rate version)")
print("cap | US A(slack) | US B(ladder) | CB B | COMB B | COMB B fee05 | share US mkts capped")
for cap in (200,500,1000,2000,5000,10000,None):
    ua=U.agg([r for r in U.score(us,2,cap,'A') if r['valid']]); ub=U.agg([r for r in U.score(us,2,cap,'B') if r['valid']]); cbb=U.agg([r for r in U.score(cb,2,cap,'B') if r['valid']])
    comb=ua and (ub['pnl']+cbb['pnl'])/U.SPAN; c05=(ub['pnl05']+cbb['pnl05'])/U.SPAN
    print(cap,'|',ua['per_cal_day'],'|',ub['per_cal_day'],'|',cbb['per_cal_day'],'|',round(comb,1),'|',round(c05,1),'| stake US',ub['stake'],'CB',cbb['stake'])
print("\nEX-TOP-N (valid-R, combined US+CB, L=2 s)")
for name,W,mp in (('ladder W30 p<=0.97',30,.97),('ladder W2 p<=0.97',2,.97),('ladder W2 p<=0.80',2,.80)):
    r=[x for x in U.score(us,2,None,'B',W,mp)+U.score(cb,2,None,'B',W,mp) if x['valid']]; r.sort(key=lambda x:-x['pnl']); tot=sum(x['pnl'] for x in r)
    print(name,'total',round(tot),'per day',round(tot/U.SPAN,1),'| ex top1',round((tot-r[0]['pnl'])/U.SPAN,1),'| ex top5',round((tot-sum(x['pnl'] for x in r[:5]))/U.SPAN,1),'| ex top10',round((tot-sum(x['pnl'] for x in r[:10]))/U.SPAN,1),'| top1',r[0]['slug'],round(r[0]['pnl']))
print("\nPER-SERIES (valid-R, L=2 s, ladder W30 no cap | and W2 p<=0.80)")
a=U.score(us,2,None,'B')+U.score(cb,2,None,'B'); b=U.score(us,2,None,'B',2,.80)+U.score(cb,2,None,'B',2,.80)
g=collections.defaultdict(lambda:[[],[]])
for x,y in zip(a,b):
    if x['valid']: g[x['kind']+':'+x['series']][0].append(x); g[x['kind']+':'+x['series']][1].append(y)
for k,(p,q) in sorted(g.items()):
    A=U.agg(p);B=U.agg(q); print(k,'| n',A['events'],'fills',A['with_fills'],'| W30:',A['pnl'],A['per_cal_day'],'/day | W2<=.80:',B['pnl'],B['per_cal_day'],'/day')
