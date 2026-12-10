import json,collections,datetime as dt,sys
R=json.load(open('/tmp/mece/fills_all.json')); C=json.load(open('/tmp/mece/clusters.json'))
for r in R: r['t']=dt.datetime.fromisoformat(r['t'])
ec=json.load(open('/tmp/mece/events_cache.json'))
by=collections.defaultdict(list)
for r in R: by[(r['file'],r['sid'])].append(r)
res=[]
for k,fl in by.items():
    fl.sort(key=lambda r:r['t']); cls=[[fl[0]]]
    for r in fl[1:]:
        if (r['t']-cls[-1][-1]['t']).total_seconds()>20: cls.append([r])
        else: cls[-1].append(r)
    for c in cls:
        n=len(ec[c[0]['ev']])
        legs=collections.defaultdict(lambda:dict(bq=0,bc=0,bf=0,sq=0,sp=0,sf=0,v=None))
        for r in c:
            L=legs[r['cond']]; L['v']=r['v']
            if r['side']=='BUY': L['bq']+=r['q'];L['bc']+=r['q']*r['px'];L['bf']+=r['fee']
            else: L['sq']+=r['q'];L['sp']+=r['q']*r['px'];L['sf']+=r['fee']
        cs=min(L['bq'] for L in legs.values()) if len(legs)==n else 0.0
        # complete-set part
        cpart=0.0; sold=0.0; held=0.0
        for L in legs.values():
            ab=L['bc']/L['bq'] if L['bq'] else 0; fpb=L['bf']/L['bq'] if L['bq'] else 0
            cpart+= cs*(L['v']-ab)-cs*fpb
            ex=L['bq']-cs           # excess bought beyond complete sets
            s=min(ex,L['sq'])       # part of excess sold back
            sold+= s*(L['sp']/L['sq']-ab) - s*fpb - L['sf'] if L['sq'] else 0
            h=ex-s
            held+= h*(L['v']-ab)-h*fpb
            if L['sq']>ex+1e-6: print('oversold',k,L)
        res.append(dict(k=k,t=c[0]['t'],n=n,cs=cs,complete=cpart,flat=sold,held=held,tot=sum((r['q'] if r['side']=='BUY' else -r['q'])*(r['v']-r['px'])-r['fee'] for r in c),walk='walk' in k[0],post=k[0]>='mm-20261204',heldsh=sum(max(0,L['bq']-cs-L['sq']) for L in legs.values()),ev=c[0]['ev'],legsb=len(legs)))
def S(xs,lab):
    f=lambda a:round(sum(x[a] for x in xs),2)
    print(f"{lab}: fires {len(xs)} | total {f('tot')} = complete sets {f('complete')} + flatten sells {f('flat')} + held leftovers {f('held')} | fires with complete sets {sum(x['cs']>0 for x in xs)} | fires holding leftovers {sum(x['heldsh']>0.5 for x in xs)}")
nw=[x for x in res if not x['walk']]
S([x for x in nw if x['post']],'4 Dec 02:11Z-9 Dec (PKH1 window)')
S([x for x in nw if not x['post']],'29 Nov-3 Dec')
S(nw,'ALL 29 Nov-9 Dec')
S([x for x in res if x['walk']],'walk D2')
import pickle; json.dump([dict(x,t=x['t'].isoformat(),k=list(x['k'])) for x in res],open('/tmp/mece/decomp.json','w'))
