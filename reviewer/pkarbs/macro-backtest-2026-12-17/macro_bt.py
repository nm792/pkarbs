"""Macro-release pickoff backtest on PUBLIC TRADE TAPES (screen with executable-price + depth lower bound), 17 Dec 2026.
RULE (fixed before looking at any tape): R = release date taken from the Gamma event endDate DATE, time from the official rule per series
(08:30 America/New_York for CPI, jobs, unemployment, PCE, GDP; 10:00 for ISM, JOLTS). Hold-to-resolution on the token that resolved 1.
ENTRY (takes NO outcome argument except which token to look at: see NOTE): first taker BUY of the token at/after R+L, price<=0.97.
NOTE G1: the printed number is public at R, so choosing the winning token at R+L uses only information public at R+L. We never pick a token from a later price move.
SIZE: min(USD/p, shares bought by takers at price<=entry+0.02 within 30 s of entry) = LOWER BOUND on book depth.
FEE: feeSchedule rate x p x (1-p) per share; fee05 = same with rate 0.05 as a conservative column.
Output per (event, L): stake, pnl, fills. Every figure: $ , per event (a release), n releases, period."""
import json,sys,os,re,collections,datetime as dt
from zoneinfo import ZoneInfo
NY=ZoneInfo("America/New_York")
RULES=[("core-pce|pce",(8,30)),("cpi|inflation-us|us-annual-inflation|us-monthly-inflation|us-inflation|inflation-monthly|inflation-annual|eggs",(8,30)),
       ("unemployment-rate|jobs|how-many-jobs",(8,30)),("us-gdp|gdp-growth-in-q.*2025",(8,30)),("retail-sales|ppi|producer-price|jobless|claims|durable|housing-starts|trade-balance",(8,30)),("ism-|jolts|consumer-sentiment|michigan|consumer-confidence",(10,0))]
EXCL=re.compile(r"china|canada|uk|japan|indian|india|eurozone|germany|mexico|argentina|brazil|peoples|korea|negative|contraction|stagflation|how-high|2025$")
def rule_time(slug,end):
    s=slug.lower()
    if EXCL.search(s) and not re.search(r"how-many-jobs",s): return None
    for pat,(h,m) in RULES:
        if re.search(pat,s):
            d=dt.date.fromisoformat(end[:10])
            return dt.datetime(d.year,d.month,d.day,h,m,tzinfo=NY).astimezone(dt.timezone.utc).timestamp()
    return None
def entry(tape,tok,R,L,usd=200.0,maxp=0.97,window=30,slack=0.02):
    """tape rows [ts,side,token_idx,size,price,..]; tok=0/1 token index to buy. First taker BUY at/after R+L."""
    t0=R+L
    for i,r in enumerate(tape):
        if r[0]<t0: continue
        if r[1]!="BUY" or r[2]!=tok or r[4]>maxp: continue
        p=r[4]; av=sum(x[3] for x in tape[i:] if x[0]<=r[0]+window and x[1]=="BUY" and x[2]==tok and x[4]<=p+slack)
        return dict(t=r[0],price=p,avail=av,size=min(usd/p,av),delay=r[0]-R)
    return None
def pre_price(tape,tok,R):
    last=None
    for r in tape:
        if r[0]>=R: break
        if r[2]==tok: last=r[4]
    return last
def spike(events,tapedir,R,e):
    a=b=0
    for m in e['markets']:
        p=f"{tapedir}/{m['cid']}.json"
        if not os.path.exists(p): continue
        for r in json.load(open(p)):
            if R-120<=r[0]<R: a+=1
            elif R<=r[0]<R+60: b+=1
    return a,b
def run(events,tapedir,L,usd=200.0):
    out=[]
    for e in events:
        R=rule_time(e['slug'],e['end'] or '')
        if R is None: continue
        rows=[]
        sa,sb=spike(events,tapedir,R,e)
        for m in e['markets']:
            p=f"{tapedir}/{m['cid']}.json"
            if not os.path.exists(p): continue
            tape=json.load(open(p)); tok=m['win']
            en=entry(tape,tok,R,L,usd)
            if not en: rows.append(dict(cid=m['cid'],fill=False,pre=pre_price(tape,tok,R))); continue
            s=en['size']; f=m['fee']*en['price']*(1-en['price']); f5=0.05*en['price']*(1-en['price'])
            rows.append(dict(cid=m['cid'],fill=True,price=en['price'],size=s,delay=en['delay'],pre=pre_price(tape,tok,R),
                             pnl=s*(1-en['price']-f),pnl05=s*(1-en['price']-f5),stake=s*en['price']))
        out.append(dict(slug=e['slug'],R=R,n_mk=len(e['markets']),rows=rows,valid=(sb>=5 and sb>=3*sa),sa=sa,sb=sb))
    return out
def summarize(res):
    ev=[]
    for r in res:
        fl=[x for x in r['rows'] if x['fill']]
        ev.append(dict(slug=r['slug'],R=dt.datetime.fromtimestamp(r['R'],dt.timezone.utc).strftime('%Y-%m-%d %H:%MZ'),n_mk=r['n_mk'],valid=r['valid'],sa=r['sa'],sb=r['sb'],
            fills=len(fl),stake=sum(x['stake'] for x in fl),pnl=sum(x['pnl'] for x in fl),pnl05=sum(x['pnl05'] for x in fl)))
    return ev
def main():
    events=json.load(open(sys.argv[1])); tapedir=sys.argv[2]; outp=sys.argv[3]
    allres={}
    for L in (2,5,15,60):
        ev=summarize(run(events,tapedir,L)); allres[L]=ev
        for tag,sub in (('ALL',ev),('VALID-R',[x for x in ev if x['valid']])):
            n=len(sub); nf=sum(1 for x in sub if x['fills']); st=sum(x['stake'] for x in sub); pn=sum(x['pnl'] for x in sub); p5=sum(x['pnl05'] for x in sub)
            print(f"L={L}s {tag}: releases {n}, with fills {nf}, stake ${st:.2f}, pnl ${pn:.2f}, pnl@fee0.05 ${p5:.2f}")
        continue
        n=len(ev); nf=sum(1 for x in ev if x['fills']); st=sum(x['stake'] for x in ev); pn=sum(x['pnl'] for x in ev); p5=sum(x['pnl05'] for x in ev)
        print(f"L={L}s releases {n}, with fills {nf}, stake ${st:.2f}, pnl ${pn:.2f}, pnl@fee0.05 ${p5:.2f}")
    json.dump(allres,open(outp,'w'),indent=1)
if __name__=="__main__": main()
# CAVEATS (read before quoting): (1) tok = the token the printed number makes true; we assume WE know the number at R+L (L is UNMEASURED: the 10 Dec BLS poll got HTTP 503 on 50 of 54 polls). (2) R comes from the endDate DATE plus a fixed official-time rule; VALID-R keeps events whose tape shows a trade burst in the 60 s after R (>=5 trades and >=3x the prior 120 s), chosen without the outcome. (3) tape rows are assumed taker side (UNVERIFIED vs docs); timestamps are whole seconds. (4) size is a LOWER bound on depth, so $ is a floor at each L; but depth that existed at R+L for a late (slower) order is not modelled beyond the 30 s window. (5) Tape cannot show our own price impact or the 1 s taker delay on these markets (UNKNOWN for macro).
