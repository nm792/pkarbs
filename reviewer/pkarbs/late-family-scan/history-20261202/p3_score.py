import json,sys,math,collections
H=json.load(open(sys.argv[1]))
def px_at(h,t):
    p=None
    for x in sorted(h,key=lambda x:x['t']):
        if x['t']<=t: p=x['p']
        else: break
    return p
fam=collections.defaultdict(list); vols=collections.defaultdict(list); days=collections.defaultdict(set)
for j in H:
    if not (j['h'][0] and j['h'][1]): continue
    if j['px'][0] not in ('0','1'): continue
    vols[j['series']].append(j['vol']); days[j['series']].add(j['end']//86400)
    for arm,lead in j['arms']:
        t=j['end']-lead; p=[px_at(h,t) for h in j['h']]
        if None in p: continue
        i=0 if p[0]>=p[1] else 1; lp=p[i]
        if lp>=0.90 or lp<=0.0: continue
        ask=round(lp+0.01,3)
        if ask>0.85: continue
        win=float(j['px'][i])==1.0
        ps=(1.0 if win else 0.0)-ask-j['rate']*ask*(1-ask)
        fam[j['series']].append((arm,ask,win,ps,j['vol']))
rows=[]
for s,v in fam.items():
    n=len(v); m=sum(x[3] for x in v)/n; sd=(sum((x[3]-m)**2 for x in v)/max(1,n-1))**.5; se=sd/math.sqrt(n) if n>1 else 9
    z=m/se if se>0 else 0
    p=0.5*math.erfc(z/math.sqrt(2))      # one-sided p for edge>0
    vv=sorted(vols[s]); medvol=vv[len(vv)//2] if vv else 0
    nd=max(1,len(days[s])); per_day=n/nd
    # $/day: per entry spend min($200, 10% of window volume) as a depth proxy, x c/share / ask
    usd=sum(min(200.0,0.1*x[4])/x[1]*x[3] for x in v)/nd
    rows.append((s,n,round(100*m,2),round(100*se,2),round(z,2),p,round(medvol),round(per_day,1),round(usd,2),round(100*sum(x[2] for x in v)/n,1),round(100*sum(x[1] for x in v)/n,1)))
rows.sort(key=lambda r:-r[4]); K=len(rows)
print('family | entries | c/share | se | z | Bonferroni p | med $vol/window | entries/day | est $/day (10% of window vol, cap $200) | won% | paid c')
for r in rows: print(' | '.join(map(str,r[:5]))+f' | {min(1,r[5]*K):.3f} | '+' | '.join(map(str,r[6:])))
print('families',K)
