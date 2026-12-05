import json,re,datetime as dt,collections,random,os
d=json.load(open('/home/user/pk-rev/reviewer/pkarbs/earnings-beat-2026-11-25/closed.json'))
def fee(r,p): f=r.get('feeSchedule') or {}; return (f.get('rate') or 0)*p*(1-p)
out=[]
for r in d:
    p=f"tapes/{r['cid']}.json"
    if not os.path.exists(p): continue
    tape=json.load(open(p))
    m=re.search(r'-(\d\d)-(\d\d)-(20\d\d)',r['slug'])
    if not m or not tape: continue
    date=dt.datetime(int(m[3]),int(m[1]),int(m[2]),tzinfo=dt.timezone.utc)
    y=1 if r['final']==['1','0'] else 0
    for label,cut_h in (('D-1 20Z',-4),('D 11Z',11)):
        T=(date+dt.timedelta(hours=cut_h)).timestamp()
        pre=[t for t in tape if t[0]<T and t[0]>=T-86400]
        if not pre: continue
        px=pre[-1][1]
        # did price already resolve before T? (outcome known early = slug date wrong)
        out.append(dict(slug=r['slug'],label=label,T=T,px=px,y=y,r=r,usd=sum(t[2] for t in pre),age=(T-pre[-1][0])/3600,
                        post_max=max([t[1] for t in tape if t[0]>=T] or [px]),post_min=min([t[1] for t in tape if t[0]>=T] or [px])))
json.dump([{k:v for k,v in o.items() if k!='r'}|{'fee':(o['r'].get('feeSchedule') or {}).get('rate') or 0,'tk':o['slug'].split('-')[0]} for o in out],open('eb_free.json','w'))
def stats(rows):
    if not rows: return None
    ed=sum((x['y']-x['px']-fee(x['r'],x['px']))/x['px'] for x in rows)/len(rows)   # equal $ per trade
    return len(rows),sum(x['y'] for x in rows),round(sum(x['px'] for x in rows)/len(rows),3),round(ed,3)
for label in ('D-1 20Z','D 11Z'):
    rows=[x for x in out if x['label']==label and 0.03<x['px']<0.97]
    sel=sorted([x for x in rows if x['px']<0.5],key=lambda x:x['T']); h=len(sel)//2
    print(label,'usable',len(rows),'rule',stats(sel),'early',stats(sel[:h]),'late',stats(sel[h:]),'split date',dt.datetime.fromtimestamp(sel[h]['T'],dt.timezone.utc).date())
    for lo,hi in [(0.03,0.2),(0.2,0.35),(0.35,0.5)]:
        print('   band',lo,hi,'E',stats([x for x in sel[:h] if lo<=x['px']<hi]),'L',stats([x for x in sel[h:] if lo<=x['px']<hi]))
    # MC type 2 p for whole rule and early/late
    for nm,ss in (('all',sel),('E',sel[:h]),('L',sel[h:])):
        obs=stats(ss)[3]; rng=random.Random(1); cnt=0; N=20000
        for _ in range(N):
            v=sum(((1 if rng.random()<x['px'] else 0)-x['px']-fee(x['r'],x['px']))/x['px'] for x in ss)/len(ss)
            cnt+=v>=obs
        print('   MC2 p',nm,cnt/N)
