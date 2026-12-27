import json,collections,math
H=json.load(open('wti/hist.json'))
def px_at(h,t):
    p=None
    for x in sorted(h,key=lambda x:x['t']):
        if x['t']<=t: p=x['p']
        else: break
    return p
E=[]
for j in H:
    end=int(j['end']); px=json.loads(j['px'].replace("'",'"')) if isinstance(j['px'],str) else j['px']
    h=j['h'] if not isinstance(j['h'],str) else json.loads(j['h'].replace("'",'"'))
    if not (h[0] and h[1]) or px[0] not in ('0','1'): continue
    rate=float(j['rate'])
    for arm,lead in (('B',600),('A',300),('C',120)):
        t=end-lead; p=[px_at(x,t) for x in h]
        if None in p: continue
        i=0 if p[0]>=p[1] else 1; lp=p[i]
        if lp>=0.90: continue
        ask=round(lp+0.01,3)
        if ask>0.85: continue
        win=float(px[i])==1.0
        E.append(dict(arm=arm,end=end,ask=ask,win=win,hour=(end//3600)%24,ps=(1.0 if win else 0)-ask-rate*ask*(1-ask)))
E.sort(key=lambda e:e['end']); mid=E[len(E)//2]['end']
def st(v):
    n=len(v)
    if n<2: return (n,0,0)
    m=sum(v)/n; sd=(sum((x-m)**2 for x in v)/(n-1))**.5; return (n,round(100*m,2),round(100*sd/n**.5,2))
def rep(name,f):
    for half,sel in (('first',lambda e:e['end']<mid),('second',lambda e:e['end']>=mid)):
        g=collections.defaultdict(list)
        for e in E:
            if sel(e): g[f(e)].append(e['ps'])
        print(name,half,{k:st(v) for k,v in sorted(g.items(),key=lambda kv:str(kv[0]))})
print('all',st([e['ps'] for e in E]))
rep('arm',lambda e:e['arm'])
rep('ask',lambda e:'<.60' if e['ask']<.6 else '.60-.70' if e['ask']<.7 else '.70-.80' if e['ask']<.8 else '>=.80')
rep('hour4',lambda e:e['hour']//4*4)
