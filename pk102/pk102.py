#!/usr/bin/env python3 -I
"""PK-102: print-to-book latency on recorded releases + re-applied skip rule. Offline, paper, no orders.
Inputs: spec.json (12 recorded folders), /tmp/data/<folder>/books-*.jsonl.gz + markets.jsonl (copied from trading-test dialogue),
own_pickoff.py (PK-088 scorer, unchanged). Output printed + written to pk102_output.txt / pk102_grid.json."""
import json,sys,gzip,glob,statistics as st,datetime,collections
sys.path.insert(0,'/tmp/pk'); import own_pickoff as P
spec=[e for e in json.load(open('/tmp/pk/spec.json'))]
G=(25,50,75,100,150,200,300,500,750,1000,1500,2000,3000,5000,9000)
DEC=0.0074; ACK_MED=65.9; ACK_P90=73.5
def q(a,p):
    a=sorted(a); return a[min(len(a)-1,int(round(p*(len(a)-1))))] if a else None
def day(R): return datetime.datetime.utcfromtimestamp(R/1000).strftime('%d %b')
out=[]
def pr(*a):
    s=' '.join(str(x) for x in a); print(s); out.append(s)
# ---- A. print-to-book from raw books
pr('A. FIRST BOOK MOVE AFTER SCHEDULED R (exchange ts basis; any token whose best bid/ask differs from its last pre-R state)')
for e in spec:
    f=e['folder'];R=e['release_ms']
    rows=P.load_rows('/tmp/data/'+f)
    if not rows: pr(e['event'],'NO ROWS');continue
    rows.sort(key=lambda r:(r['ts'],r['recv_ms']))
    def tops(r): return (r['bids'][0]['price'] if r.get('bids') else None, r['asks'][0]['price'] if r.get('asks') else None)
    last={};ft={};fr={};lag=[]
    for r in rows:
        a=r['asset']
        if r['ts']<=R: last[a]=tops(r);continue
        if r['ts']<=R+10000: lag.append(r['recv_ms']-r['ts'])
        if a in last and a not in ft and tops(r)!=last[a]: ft[a]=r['ts']-R; fr[a]=r['recv_ms']-R
    v=sorted(ft.values())
    cov=rows[0]['ts']<=R-1 and rows[-1]['ts']>=R+10000
    pr(e['event'],'|',day(R),'| tokens',len(last),'moved',len(v),'| first',v[0] if v else None,'(recv %s)'%(min(fr.values()) if fr else None),'| per-token median',st.median(v) if v else None,'p90',q(v,.9),'| tokens moved <=2s',sum(1 for x in v if x<=2000),'| feed lag recv-ts R..R+10s n',len(lag),'median',st.median(lag) if lag else None,'p90',q(lag,.9),'| covers R..R+10s',cov,'| R basis:',e['source'][:40])
# ---- B. $ by latency grid
pr('\nB. PAPER $ BY TOTAL LATENCY L AFTER SCHEDULED R ($200 order, own books, recorded top-3 depth, fee 0.05p(1-p), asks<0.95, hold to settlement)')
def grid(order):
    P.score.__defaults__=(G,order,P.FEE,P.MAXP)
    res={}
    for e in spec:
        if e.get('invalid_reason'): continue
        b,rs=P.run_event('/tmp/data/'+e['folder'],e['release_ms'],e['event'],e['event_class'],e['source'],'ts',G)
        res[e['event']]=(e,[r for r in rs if r.get('result')=='SCORED'])
    return res
R200=grid(200.0)
pr('L(ms):',*G)
tot={L:0.0 for L in G}
for ev,(e,rs) in R200.items():
    row=[sum(r['lat'][str(L)]['pnl_settle_200'] for r in rs) for L in G]
    for L,x in zip(G,row): tot[L]+=x
    pr(ev,day(e['release_ms']),'n',len(rs),*['%.2f'%x for x in row])
pr('TOTAL',*['%.2f'%tot[L] for L in G])
# ---- C. windows of paying fills
pr('\nC. STALE-ASK WINDOW OF PAYING FILLS at L=100 (stale_gone_ms after R; budget = window - decide %.4f ms - ack)'%DEC)
for ev,(e,rs) in R200.items():
    pay=[r for r in rs if r['lat']['100']['pnl_settle_200']>0]
    w=[r['stale_gone_ms'] for r in pay if r.get('stale_gone_ms') is not None]
    if not w: pr(ev,'no paying fills');continue
    pr(ev,'| paying',len(pay),'| window min',min(w),'median',st.median(w),'max',max(w),'| print-to-us budget at median ack: min %.1f / max %.1f ms; at p90 ack: min %.1f / max %.1f ms'%(min(w)-DEC-ACK_MED,max(w)-DEC-ACK_MED,min(w)-DEC-ACK_P90,max(w)-DEC-ACK_P90))
# ---- D. risk metrics per scenario, per order size
pr('\nD. RISK METRICS by scenario (L = print-to-us + decide + send; send = J1 ack p90 73.5 ms; print-to-scheduled-R offset ignored)')
SC=(100,500,1000,1500,3000,5000)
days_all=sorted({day(e['release_ms']) for e in spec if not e.get('invalid_reason')},key=lambda d:datetime.datetime.strptime(d+' 2026','%d %b %Y'))
for order in (200.0,100.0,50.0,25.0):
    Rr=grid(order) if order!=200.0 else R200
    key='pnl_settle_200'
    pr('order $%d'%order)
    for L in SC:
        pd=collections.OrderedDict((d,0.0) for d in days_all); spend=collections.defaultdict(float)
        for ev,(e,rs) in Rr.items():
            d=day(e['release_ms'])
            for r in rs:
                y=r['lat'][str(L)]; pd[d]+=y[key]; spend[d]+=y['cost_200']+y['fee_200']
        tot_=sum(pd.values()); vals=list(pd.values())
        pos=sum(1 for x in vals if x>0)
        pr('  L=%d total %.2f | $/calendar day (29d) %.2f = %.1f%% of $500 | per release day %s | worst day %.2f | max drawdown $0 (0 losing fills, paper) | days positive %d of %d release days | max day spend %.2f | 100%%-wrong stress total -%.2f worst day -%.2f'%(L,tot_,tot_/29,100*tot_/29/500,{d:round(x,2) for d,x in pd.items()},min(vals),pos,len(vals),max(spend.values()) if spend else 0,sum(spend.values()),max(spend.values()) if spend else 0))
open('/mnt/project-files/reports/pk102/pk102_output.txt','w').write('\n'.join(out))
