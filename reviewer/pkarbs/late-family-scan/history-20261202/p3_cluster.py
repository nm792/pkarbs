import json,sys,math,collections
H=json.load(open(sys.argv[1]))
def px_at(h,t):
    p=None
    for x in sorted(h,key=lambda x:x['t']):
        if x['t']<=t: p=x['p']
        else: break
    return p
ev=collections.defaultdict(list)
for j in H:
    if not (j['h'][0] and j['h'][1]) or j['px'][0] not in ('0','1'): continue
    vals=[]
    for arm,lead in j['arms']:
        t=j['end']-lead; p=[px_at(h,t) for h in j['h']]
        if None in p: continue
        i=0 if p[0]>=p[1] else 1; lp=p[i]
        if lp>=0.90 or lp<=0: continue
        ask=round(lp+0.01,3)
        if ask>0.85: continue
        vals.append((1.0 if float(j['px'][i])==1 else 0.0)-ask-j['rate']*ask*(1-ask))
    if vals: ev[j['series']].append((j['end'],sum(vals)/len(vals),j['vol']))
K=len(ev); out=[]
for s,v in ev.items():
    v.sort(); n=len(v); m=sum(x[1] for x in v)/n; sd=(sum((x[1]-m)**2 for x in v)/max(1,n-1))**.5; se=sd/math.sqrt(n)
    z=m/se if se else 0; p=0.5*math.erfc(z/math.sqrt(2))
    h=n//2; tr=sum(x[1] for x in v[:h])/max(1,h); te=sum(x[1] for x in v[h:])/max(1,n-h)
    out.append((z,s,n,100*m,100*se,min(1,p*K),100*tr,100*te,sorted(x[2] for x in v)[n//2]))
out.sort(reverse=True)
print('family | events | c/share (event-avg) | se | Bonferroni p | first half c | second half c | med $vol')
for z,s,n,m,se,p,tr,te,mv in out[:10]: print(f'{s} | {n} | {m:+.1f} | {se:.1f} | {p:.3f} | {tr:+.1f} | {te:+.1f} | {mv:.0f}')
