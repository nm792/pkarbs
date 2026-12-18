"""T1 and T2 (Duet leads, 18 Dec 2026), offline on public tapes. Population: US macro events with tapes (PK-022 set, events.json + tapes) and central-bank events (cb_bt tapes json).
T1: per market, enter only if last print of the WINNING token before R is < THR (default 0.80) [IN-SAMPLE threshold, derived by Duet after seeing probe data]; event types us_jobs, us_cpi_prices, us_surveys_other, FOMC.
    Entry = macro_bt.entry (first taker BUY of winner at/after R+L, price<=0.97, size=min($200/p, taker depth within 30 s)), fee = feeSchedule rate*p(1-p).
    Burst-valid events only (PK-022 rule: >=5 prints in 60 s after R and >=3x prior 120 s). Day-clustered bootstrap (resample release days, 10,000 draws, seed 1) of mean $ per event.
T2: per event, $ of taker-bought winning-token prints at price<=X (0.60, 0.70) in [R+L, R+60), L=2..15 s; count events with >=$100 at X=0.70.
Units: $, per event, per calendar day (553 days 6 Jun 2025 to 10 Dec 2026)."""
import json,sys,os,random,collections,datetime as dt
sys.path.insert(0,'.'); import macro_bt as M, classify as C
SPAN=(dt.date(2026,12,10)-dt.date(2025,6,6)).days+1
def load():
    ev=[]
    for e in json.load(open('/tmp/mb/events.json')):
        R=M.rule_time(e['slug'],e['end'] or '')
        if R is None or not e['markets'] or R>dt.datetime(2026,12,10,23,59,tzinfo=dt.timezone.utc).timestamp(): continue
        t=C.typ(dict(e,tags=e.get('tags',[])))
        ms=[]
        for m in e['markets']:
            p=f"/tmp/mb/tapes/{m['cid']}.json"
            if os.path.exists(p): ms.append(dict(t=json.load(open(p)),win=m['win'],fee=m['fee']))
        if ms: ev.append(dict(kind='us',type=t,slug=e['slug'],R=R,mk=ms))
    for e in json.load(open('/tmp/cb_result.json.tapes.json')):
        if 'tapes' not in e or not e['tapes'] or e['R']>dt.datetime(2026,12,10,23,59,tzinfo=dt.timezone.utc).timestamp(): continue
        if e['series'] in('Bank of Korea','Reserve Bank of India'): continue   # nominal clocks
        t='FOMC' if e['series'].startswith('FOMC') else 'cb_other'
        ev.append(dict(kind='cb',type=t,slug=e['slug'],R=e['R'],mk=[dict(t=m['t'],win=m['win'],fee=m['fee']) for m in e['tapes'].values()]))
    return ev
def valid(e):
    sa=sb=0
    for m in e['mk']:
        for z in m['t']:
            if e['R']-120<=z[0]<e['R']: sa+=1
            elif e['R']<=z[0]<e['R']+60: sb+=1
    e['valid']=sb>=5 and sb>=3*sa
def pre(t,win,R):
    last=None
    for z in t:
        if z[0]>=R: break
        if z[2]==win: last=z[4]
    return last
def t1_event(e,L,thr,usd=200.0):
    pn=st=0.0;n=0
    for m in e['mk']:
        p0=pre(m['t'],m['win'],e['R'])
        if p0 is None or p0>=thr: continue
        en=M.entry(m['t'],m['win'],e['R'],L,usd)
        if en: p=en['price'];s=en['size'];pn+=s*(1-p-m['fee']*p*(1-p));st+=s*p;n+=1
    return pn,st,n
def boot(rows,draws=10000,seed=1):
    byday=collections.defaultdict(list)
    for r in rows: byday[int(r['R']//86400)].append(r['pnl'])
    days=list(byday); rnd=random.Random(seed); out=[]
    for _ in range(draws):
        s=n=0
        for d in (rnd.choice(days) for _ in days): s+=sum(byday[d]);n+=len(byday[d])
        out.append(s/n)
    out.sort(); return out[int(.025*draws)],out[int(.975*draws)]
def t1(ev,L,thr,types,label):
    rows=[]
    for e in ev:
        if not e['valid'] or e['type'] not in types: continue
        pn,st,n=t1_event(e,L,thr)
        if n: rows.append(dict(R=e['R'],pnl=pn,stake=st,slug=e['slug'],type=e['type']))
    if not rows: return dict(label=label,L=L,thr=thr,events=0)
    tot=sum(r['pnl'] for r in rows); lo,hi=boot(rows); mx=max(r['pnl'] for r in rows)
    rows.sort(key=lambda r:r['R']); h=len(rows)//2
    return dict(label=label,L=L,thr=thr,events=len(rows),release_days=len({int(r['R']//86400) for r in rows}),total=round(tot),stake=round(sum(r['stake'] for r in rows)),
        per_event=round(tot/len(rows),1),ci95_per_event=[round(lo,1),round(hi,1)],per_calendar_day=round(tot/SPAN,1),max_event_share=round(mx/tot,3) if tot>0 else None,
        first_half=dict(n=h,per_event=round(sum(r['pnl'] for r in rows[:h])/h,1)),later_half=dict(n=len(rows)-h,per_event=round(sum(r['pnl'] for r in rows[h:])/(len(rows)-h),1)),
        period=[dt.datetime.fromtimestamp(rows[0]['R'],dt.timezone.utc).strftime('%Y-%m-%d'),dt.datetime.fromtimestamp(rows[-1]['R'],dt.timezone.utc).strftime('%Y-%m-%d')])
def t2(ev):
    out={}
    for X in (0.60,0.70):
        for L in range(2,16):
            vals=[]
            for e in ev:
                if not e['valid']: continue
                s=0.0
                for m in e['mk']:
                    for z in m['t']:
                        d=z[0]-e['R']
                        if L<=d<60 and z[1]=='BUY' and z[2]==m['win'] and z[4]<=X: s+=z[3]*z[4]
                vals.append(s)
            out[f"X{X}|L{L}"]=dict(events=len(vals),events_ge100=sum(1 for v in vals if v>=100),total_usd=round(sum(vals)),median=round(sorted(vals)[len(vals)//2],1))
    return out
if __name__=="__main__":
    ev=load(); [valid(e) for e in ev]
    res=dict(population=dict(events=len(ev),valid=sum(e['valid'] for e in ev),by_type=dict(collections.Counter(e['type'] for e in ev if e['valid']))))
    T=('us_jobs','us_cpi_prices','us_surveys_other','FOMC')
    res['T1']=[t1(ev,L,0.80,T,'T1 as typed') for L in (2,5,15)]
    res['T1_sensitivity']=[t1(ev,5,thr,T,f'thr {thr}') for thr in (0.5,0.7,0.9,1.01)]
    res['T1_by_kind']=[t1(ev,5,0.80,(t,),t) for t in T]
    res['T2']=t2(ev)
    json.dump(res,open(sys.argv[1],'w'),indent=1)
    print(json.dumps({k:v for k,v in res.items() if k!='T2'},indent=1))
    print({k:v for k,v in res['T2'].items() if k.endswith(('L2','L5','L10','L15'))})
