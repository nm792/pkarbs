"""Earnings-beat: historical YES-ask proxy screen on all closed markets (no books exist before 23 Nov 2026).
Entry price = last taker-BUY print on the YES token itself (a price someone actually paid at the YES ask), compared with the last print of any kind
(the 25 Nov / 5 Dec screens). Entry cuts do not use the outcome. Markets resolved (closedTime) before the cut are dropped. Fee = rate*p(1-p) per share."""
import json,os,re,sys,random,datetime as dt
U=json.load(open(sys.argv[1])); TD=sys.argv[2]
SPLIT=dt.datetime(2026,5,6,tzinfo=dt.timezone.utc).timestamp(); P121=dt.datetime(2026,11,23,tzinfo=dt.timezone.utc).timestamp()
def pt(s):
    if not s: return None
    s=s.replace(' ','T'); s=s+':00' if re.search(r'[+-]\d\d$',s) else s
    try: return dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
    except Exception: return None
CUTS={'D-1 20Z':(-1,20),'D 00Z':(0,0),'D 08Z':(0,8),'D 11Z':(0,11)}
rows=[]; spread=[]
for r in U:
    p=f"{TD}/{r['cid']}.json"
    if not os.path.exists(p) or not r.get('final'): continue
    m=re.search(r'-(\d\d)-(\d\d)-(20\d\d)',r['slug']);
    if not m: continue
    if r.get('outcomes',['Yes'])[0].lower()!='yes': continue
    y=1 if float(r['final'][0])>0.5 else 0
    tape=json.load(open(p)); D=dt.datetime(int(m[3]),int(m[1]),int(m[2]),tzinfo=dt.timezone.utc)
    rate=(r.get('feeSchedule') or {}).get('rate') or 0; ct=pt(r.get('closed'))
    yp=[(t,(px if yes else 1-px),sz,sd,yes) for t,px,sz,sd,yes in tape]
    # spread sanity: consecutive YES-token prints within 60 s, BUY vs SELL
    for a,b in zip(tape,tape[1:]):
        if a[4] and b[4] and b[0]-a[0]<=60 and a[3]!=b[3]:
            bp,sp=(a[1],b[1]) if a[3]=='BUY' else (b[1],a[1]); spread.append(bp-sp)
    for lab,(dd,hh) in CUTS.items():
        T=(D+dt.timedelta(days=dd,hours=hh)).timestamp()
        if ct is not None and ct<=T: continue
        pre=[x for x in yp if T-86400<=x[0]<T]
        if not pre: continue
        last_any=pre[-1][1]
        buys=[x for x in pre if x[4] and x[3]=='BUY']
        ask=buys[-1] if buys else None
        rows.append(dict(lab=lab,T=T,y=y,rate=rate,last=last_any,ask=ask[1] if ask else None,ask_age_h=(T-ask[0])/3600 if ask else None,ask_sz_usd=ask[1]*ask[2] if ask else None,slug=r['slug']))
def ret(px,y,rate): return (y-px-rate*px*(1-px))/px
def st(sel,key):
    if not sel: return dict(n=0)
    obs=sum(ret(x[key],x['y'],x['rate']) for x in sel)/len(sel); rng=random.Random(1); N=20000; c=0
    for _ in range(N):
        v=sum(ret(x[key],1 if rng.random()<x[key] else 0,x['rate']) for x in sel)/len(sel); c+=v>=obs
    return dict(n=len(sel),wins=sum(x['y'] for x in sel),mean_px=round(sum(x[key] for x in sel)/len(sel),3),ret=round(obs,3),mc2_p=round(c/N,4))
out={'spread_check':dict(n=len(spread),mean_buy_minus_sell=round(sum(spread)/len(spread),4) if spread else None,share_positive=round(sum(1 for s in spread if s>0)/len(spread),3) if spread else None)}
for lab in CUTS:
    R=[x for x in rows if x['lab']==lab]
    a=[x for x in R if 0.03<=x['last']<0.5]
    b=[x for x in R if x['ask'] is not None and 0.03<=x['ask']<0.5]
    b6=[x for x in b if x['ask_age_h']<=6]
    gap=[x['ask']-x['last'] for x in R if x['ask'] is not None and 0.03<=x['last']<0.5]
    out[lab]=dict(markets=len(R),
      print_rule=dict(all=st(a,'last'),early=st([x for x in a if x['T']<SPLIT],'last'),later=st([x for x in a if x['T']>=SPLIT],'last')),
      ask_rule=dict(all=st(b,'ask'),early=st([x for x in b if x['T']<SPLIT],'ask'),later=st([x for x in b if x['T']>=SPLIT],'ask'),p121_window=st([x for x in b if x['T']>=P121],'ask')),
      ask_rule_fresh6h=dict(all=st(b6,'ask'),early=st([x for x in b6 if x['T']<SPLIT],'ask'),later=st([x for x in b6 if x['T']>=SPLIT],'ask')),
      ask_minus_print_on_print_rule=dict(n=len(gap),mean=round(sum(gap)/len(gap),4) if gap else None),
      median_ask_print_usd=sorted(x['ask_sz_usd'] for x in b)[len(b)//2] if b else None)
json.dump(out,open(sys.argv[3],'w'),indent=1); print(json.dumps(out,indent=1))
