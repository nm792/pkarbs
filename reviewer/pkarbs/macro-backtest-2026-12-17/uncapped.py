"""PK-031: macro + central-bank pickoff with NO fixed $ cap, sized to tape depth (18 Dec 2026).
Same entry rule as macro_bt.entry / PK-022 (first taker BUY of resolved-winning token at/after R+L, price<=0.97, winner chosen from the public
number at R+L: G1). Only SIZING changes. Two depth definitions per market, both LOWER BOUNDS from public prints (no recorded books exist for these markets):
  A  'slack'  : shares taker-bought within W s of entry at price<=entry+0.02, all priced at the entry price (PK-022 definition, cap removed)
  B  'ladder' : every taker BUY of the winner within W s of entry at price<=0.97, each at its own print price, cheapest first (own-token ask ladder)
Cap K (USD per market) applied to the ladder: cheapest-first until K dollars spent. K=None = no cap.
Fee: market feeSchedule rate*p*(1-p) per share; fee05 = 0.05*p*(1-p). Hold to resolution (winner known): pnl per share = 1-p-fee.
Usage: uncapped.py us_events.json us_tapedir cb_tapes.json OUT.json"""
import json,sys,os,csv,collections,datetime as dt,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import macro_bt as M
SPAN=(dt.date(2026,12,10)-dt.date(2025,6,6)).days+1
W=30; MAXP=0.97; SLACK=0.02
def ladder(tape,tok,R,L,window=W,maxp=MAXP):
    """returns dict(t,price,rows=[(p,size)] ascending price) for the first BUY at/after R+L, or None."""
    t0=R+L
    for i,r in enumerate(tape):
        if r[0]<t0 or r[1]!="BUY" or r[2]!=tok or r[4]>maxp: continue
        rows=sorted((x[4],x[3]) for x in tape[i:] if x[0]<=r[0]+window and x[1]=="BUY" and x[2]==tok and x[4]<=maxp)
        return dict(t=r[0],price=r[4],rows=rows)
    return None
def fill(lad,cap,mode,fee):
    """-> (stake,pnl,pnl05,shares) for one market at USD cap (None=unlimited)."""
    if lad is None: return (0,0,0,0)
    p0=lad['price']
    if mode=='A':
        dep=sum(s for p,s in lad['rows'] if p<=p0+SLACK)
        sh=dep if cap is None else min(cap/p0,dep)
        return (sh*p0,sh*(1-p0-fee*p0*(1-p0)),sh*(1-p0-0.05*p0*(1-p0)),sh)
    st=pn=p5=shs=0.0; left=cap
    for p,s in lad['rows']:
        sh=s if left is None else min(s,left/p)
        if sh<=0: break
        st+=sh*p; pn+=sh*(1-p-fee*p*(1-p)); p5+=sh*(1-p-0.05*p*(1-p)); shs+=sh
        if left is not None: left-=sh*p
    return (st,pn,p5,shs)
def depth_usd(lad,mode='B'):
    return 0 if lad is None else sum(p*s for p,s in lad['rows'] if mode=='B' or p<=lad['price']+SLACK)
def burst(markets,R):
    sa=sb=0
    for m in markets:
        for z in m['t']:
            if R-120<=z[0]<R: sa+=1
            elif R<=z[0]<R+60: sb+=1
    return sb>=5 and sb>=3*sa
def load_us(evfile,tapedir):
    out=[]
    for e in json.load(open(evfile)):
        R=M.rule_time(e['slug'],e['end'] or '')
        if not e['markets'] or R is None: continue
        mk=[]
        for m in e['markets']:
            p=f"{tapedir}/{m['cid']}.json"
            if os.path.exists(p): mk.append(dict(cid=m['cid'],t=json.load(open(p)),win=m['win'],fee=m['fee']))
        out.append(dict(kind='US',series=__import__('classify').typ(dict(e,tags=e.get('tags',[]))),slug=e['slug'],R=R,markets=mk))
    return out
def load_cb(f,exclude=('Reserve Bank of India','Bank of Korea')):
    out=[]
    for e in json.load(open(f)):
        if 'tapes' not in e or e['series'] in exclude: continue
        out.append(dict(kind='CB',series=e['series'],slug=e['slug'],R=e['R'],markets=[dict(cid=c,t=m['t'],win=m['win'],fee=m['fee']) for c,m in e['tapes'].items()]))
    return out
def score(events,L,cap,mode,window=W,maxp=MAXP):
    rows=[]
    for e in events:
        st=pn=p5=0.0;nf=0
        for m in e['markets']:
            lad=ladder(m['t'],m['win'],e['R'],L,window,maxp)
            a,b,c,_=fill(lad,cap,mode,m['fee'])
            if lad and a>0: nf+=1
            st+=a;pn+=b;p5+=c
        rows.append(dict(kind=e['kind'],series=e['series'],slug=e['slug'],R=e['R'],day=dt.datetime.fromtimestamp(e['R'],dt.timezone.utc).strftime('%Y-%m-%d'),
                         valid=e['valid'],fills=nf,stake=st,pnl=pn,pnl05=p5))
    return rows
def agg(rows):
    days=collections.defaultdict(float)
    for r in rows: days[r['day']]+=r['pnl']
    tot=sum(r['pnl'] for r in rows); st=sum(r['stake'] for r in rows)
    return dict(events=len(rows),with_fills=sum(1 for r in rows if r['fills']),release_days=len(days),stake=round(st),pnl=round(tot),pnl05=round(sum(r['pnl05'] for r in rows)),
                per_event=round(tot/max(1,len(rows)),1),per_cal_day=round(tot/SPAN,1),per_cal_day05=round(sum(r['pnl05'] for r in rows)/SPAN,1),pct_per_dollar=round(100*tot/st,1) if st else None)
def boot(rows,n=2000,seed=1):
    days=collections.defaultdict(float)
    for r in rows: days[r['day']]+=r['pnl']
    v=list(days.values()); rnd=random.Random(seed); k=len(v)
    s=sorted(sum(rnd.choice(v) for _ in range(k))/SPAN for _ in range(n))
    return dict(p5=round(s[int(.05*n)],1),p50=round(s[n//2],1),p95=round(s[int(.95*n)],1))
def main():
    us=load_us(sys.argv[1],sys.argv[2]); cb=load_cb(sys.argv[3])
    for e in us+cb: e['valid']=burst(e['markets'],e['R'])
    caps=[200,500,1000,2000,5000,10000,None]; res={}
    for L in (2,5,15,60):
        for mode in ('A','B'):
            for cap in caps:
                us_r=score(us,L,cap,mode); cb_r=score(cb,L,cap,mode)
                for tag,sub in (('US_all',us_r),('US_valid',[r for r in us_r if r['valid']]),('CB_all',cb_r),('CB_valid',[r for r in cb_r if r['valid']])):
                    res[f"{tag}|{mode}|cap{cap}|L{L}"]=agg(sub)
                for tag,sub in (('COMB_all',us_r+cb_r),('COMB_valid',[r for r in us_r+cb_r if r['valid']])):
                    a=agg(sub); a['boot_per_cal_day']=boot(sub,500); res[f"{tag}|{mode}|cap{cap}|L{L}"]=a
    # per-event for the headline setting (ladder, no cap) at each L, plus by series / type
    det={}
    for L in (2,5,15,60):
        r=score(us,L,None,'B')+score(cb,L,None,'B'); det[L]=r
        by=collections.defaultdict(list)
        for x in r: by[x['kind']+':'+x['series']].append(x)
        for k,sub in by.items(): res[f"SERIES|{k}|B|nocap|L{L}"]=agg(sub)
    # depth distribution (USD per market) at L=2
    dd=collections.defaultdict(list)
    for e in us+cb:
        for m in e['markets']:
            lad=ladder(m['t'],m['win'],e['R'],2)
            if lad: dd[e['kind']].append((depth_usd(lad,'B'),depth_usd(lad,'A'),lad['price'],e['valid']))
    for k,v in dd.items():
        for j,nm in ((0,'ladderB'),(1,'slackA')):
            s=sorted(x[j] for x in v); n=len(s)
            res[f"DEPTH|{k}|{nm}|usd_per_market|L2"]=dict(n_markets_filled=n,p25=round(s[n//4]),median=round(s[n//2]),p75=round(s[3*n//4]),p90=round(s[int(.9*n)]),max=round(s[-1]),total=round(sum(s)),share_above_200=round(sum(1 for x in s if x>200)/n,3))
    # sensitivity: how much of the no-cap ladder needs the 30 s window / prices up to 0.97
    for L in (2,5):
        for window in (1,2,5,10,30):
            for maxp in (0.80,0.97):
                us_r=score(us,L,None,'B',window,maxp); cb_r=score(cb,L,None,'B',window,maxp)
                for tag,sub in (('US_valid',[r for r in us_r if r['valid']]),('CB_valid',[r for r in cb_r if r['valid']]),('COMB_valid',[r for r in us_r+cb_r if r['valid']]),('COMB_all',us_r+cb_r)):
                    res[f"SENS|{tag}|W{window}|maxp{maxp}|L{L}"]=agg(sub)
    # depth vs cap: share of filled markets whose ladder depth (USD) exceeds the cap, L=2, W=30
    for k,ev in (('US',us),('CB',cb)):
        ds=[depth_usd(ladder(m['t'],m['win'],e['R'],2),'B') for e in ev if e['valid'] for m in e['markets'] if ladder(m['t'],m['win'],e['R'],2)]
        for cap in (200,500,1000,2000,5000,10000):
            res[f"BIND|{k}_valid|cap{cap}|L2"]=dict(filled_markets=len(ds),depth_exceeds_cap=sum(1 for x in ds if x>cap),share=round(sum(1 for x in ds if x>cap)/max(1,len(ds)),3),usd_left_on_table=round(sum(max(0,x-cap) for x in ds)))
    # overlap
    ov={}
    for L in (2,):
        r=det[L]; usd=set(x['day'] for x in r if x['kind']=='US' and x['fills']); cbd=set(x['day'] for x in r if x['kind']=='CB' and x['fills'])
        both=usd&cbd
        ov=dict(us_fill_days=len(usd),cb_fill_days=len(cbd),both_days=sorted(both),
                pnl_us_on_both=round(sum(x['pnl'] for x in r if x['kind']=='US' and x['day'] in both)),pnl_cb_on_both=round(sum(x['pnl'] for x in r if x['kind']=='CB' and x['day'] in both)),
                same_hour=sum(1 for a in r for b in r if a['kind']=='US' and b['kind']=='CB' and a['fills'] and b['fills'] and abs(a['R']-b['R'])<3600),
                cid_overlap=len({m['cid'] for e in us for m in e['markets']}&{m['cid'] for e in cb for m in e['markets']}),
                slug_overlap=len({e['slug'] for e in us}&{e['slug'] for e in cb}))
    res['OVERLAP|L2']=ov
    # top-N concentration, headline
    r=sorted(det[2],key=lambda x:-x['pnl']); tot=sum(x['pnl'] for x in r)
    res['TOP|B|nocap|L2']=dict(top5=round(sum(x['pnl'] for x in r[:5])),top10=round(sum(x['pnl'] for x in r[:10])),total=round(tot),top10_events=[(x['slug'],x['day'],round(x['pnl'])) for x in r[:10]])
    json.dump(res,open(sys.argv[4],'w'),indent=1)
    json.dump({str(L):v for L,v in det.items()},open(sys.argv[4]+'.events.json','w'))
if __name__=="__main__": main()
