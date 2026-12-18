"""Predict.fun vs Polymarket at official release times (first cut, 18 Dec 2026).
Predict.fun macro/Fed markets carry polymarketConditionIds (direct cross-venue key). Fills = Prime pull trading-test reviewer/pk/predict-kpi-1217/parts (439,917 fills, 17 Dec).
For each Predict market with a PM twin that has a release clock R (US macro rule_time, or central bank release_utc): winner-aligned wp, then
 pf_first_s = secs from R to first Predict fill; pf_n60 = fills in [R,R+60); pf_stale_usd = $ taker-bought winning outcome at price<=0.80 in [R,R+60);
 pm_* = same on the Polymarket tape of the twin. Units: seconds, fills, $. Predict amounts are 1e18-scaled. Whole-second stamps."""
import gzip,json,glob,sys,os,datetime as dt,collections
sys.path.insert(0,'.'); import macro_bt as M
mk={}
with gzip.open('/home/user/pf/m.gz','rt') as f:
    try:
        for l in f:
            r=json.loads(l)
            if r['kind']=='macro' or True:
                m=r['market']
                if m.get('polymarketConditionIds'): mk[m['id']]=dict(cid=m['polymarketConditionIds'][0],win=(m.get('resolution') or {}).get('name'),title=m['title'],kind=r['kind'])
    except Exception: pass
# PM clocks
R={};PMT={}
for e in json.load(open('/tmp/mb/events.json')):
    r=M.rule_time(e['slug'],e['end'] or '')
    if r:
        for m in e['markets']:
            R[m['cid']]=(r,'us_macro'); 
            p=f"/tmp/mb/tapes/{m['cid']}.json"
            if os.path.exists(p): PMT[m['cid']]=(json.load(open(p)),m['win'],m['toks'])
for e in json.load(open('/tmp/cb_result.json.tapes.json')):
    for c,m in (e.get('tapes') or {}).items(): R[c]=(e['R'],'central_bank'); PMT[c]=(m['t'],m['win'],None)
fills=collections.defaultdict(list)
for fn in sorted(glob.glob('/home/user/pf/parts/p*.gz')):
    with gzip.open(fn,'rt') as f:
        for l in f:
            try:
                d=json.loads(l)
                if d['mid'] not in mk or mk[d['mid']]['cid'] not in R: continue
                for x in d['matches']:
                    t=dt.datetime.strptime(x['executedAt'],"%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=dt.timezone.utc).timestamp()
                    fills[d['mid']].append((t,x['taker']['quoteType'],x['taker']['outcome']['name'],int(x['priceExecuted'])/1e18,int(x['amountFilled'])/1e18))
            except Exception: continue
rows=[]
for mid,fl in fills.items():
    m=mk[mid]; r,kind=R[m['cid']]; win=m['win']; fl.sort()
    f60=[x for x in fl if r<=x[0]<r+60]; first=[x for x in fl if x[0]>=r]
    stale=sum(x[3]*x[4] for x in f60 if x[1]=='Bid' and x[2]==win and x[3]<=0.80)
    pm=PMT.get(m['cid']); pms=None;pmf=None;pmn=None
    if pm:
        t,w,_=pm; pmn=sum(1 for z in t if r<=z[0]<r+60); pf=[z[0]-r for z in t if z[0]>=r]; pmf=pf[0] if pf else None
        pms=sum(z[3]*z[4] for z in t if r<=z[0]<r+60 and z[1]=='BUY' and z[2]==w and z[4]<=0.8)
    rows.append(dict(kind=kind,title=m['title'][:50],R=dt.datetime.fromtimestamp(r,dt.timezone.utc).strftime('%Y-%m-%d %H:%MZ'),pf_n_total=len(fl),pf_first_s=round(first[0][0]-r,1) if first else None,pf_n60=len(f60),pf_stale_usd=round(stale,1),pm_first_s=pmf,pm_n60=pmn,pm_stale_usd=round(pms,1) if pms is not None else None))
import csv
w=csv.DictWriter(open(sys.argv[1],'w'),fieldnames=list(rows[0])); w.writeheader(); [w.writerow(x) for x in rows]
act=[x for x in rows if x['pf_n60']>0]
print('predict markets with twin+clock and any fills:',len(rows),'; with fills in 60s after R:',len(act),'; Predict stale $ total',round(sum(x['pf_stale_usd'] for x in rows)),'; PM stale $ same markets',round(sum(x['pm_stale_usd'] or 0 for x in rows)))
print('Predict fills in 60 s after R total',sum(x['pf_n60'] for x in rows),'; PM prints same markets',sum(x['pm_n60'] or 0 for x in rows))
