"""PK-036: macro + central-bank + non-US macro + corporate KPI pickoff, same model as PK-031/uncapped.py (entry rule, depth rules A/B/B2/B3, fees, burst-valid test unchanged).
Only the event universe changes (regions, corporate). Usage: pk036.py OUT.json"""
import json,sys,os,glob,collections,datetime as dt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import uncapped as U
SPAN=U.SPAN; T0=dt.datetime(2025,6,6,tzinfo=dt.timezone.utc).timestamp(); T1=dt.datetime(2026,12,11,tzinfo=dt.timezone.utc).timestamp()
def load_dir(d):
    out=[]
    for f in sorted(glob.glob(d+'/*.json')):
        e=json.load(open(f))
        out.append(dict(kind=e['group'],series=e['series'],slug=e['slug'],R=e['R'],basis=e.get('basis',''),ekind=e.get('kind',''),n_mk=e.get('n_mk',0),
                        markets=[dict(cid=c,t=m['t'],win=m['win'],fee=m['fee']) for c,m in e['tapes'].items()]))
    return out
def pre_burst(markets,R):
    a=b=0
    for m in markets:
        for z in m['t']:
            if R-600<=z[0]<R-300: a+=1
            elif R-300<=z[0]<R: b+=1
    return b>=5 and b>=3*a
def region(e):
    k,s=e['kind'],e['series']
    if k=='US': return 'US: '+s
    if k=='CB':
        nominal=('NOMINAL' in e.get('basis','')) or s in('Reserve Bank of India','Bank of Korea') or s.startswith('BCB') or s.startswith('PBoC') or s.startswith('Bank of Japan')
        return ('CB nominal clock: ' if nominal else 'CB official clock: ')+s
    if k=='NONUS': return 'NON-US macro: '+s
    if k=='CORP': return 'CORP '+('EPS beat' if e['ekind']=='beat_eps' else 'KPI')
def main():
    us=U.load_us('us_events.json','us_tapes'); cb=load_dir('tapes_nonus'); co=load_dir('tapes_corp')
    ev=us+cb+co; excl_period=0; keep=[]
    for e in ev:
        if e['kind']!='US' and not(T0<=e['R']<T1): excl_period+=1; continue
        e['region']=region(e); e['valid']=U.burst(e['markets'],e['R']); e['has_tape']=any(len(m['t'])>0 for m in e['markets']); e['pre']=pre_burst(e['markets'],e['R']); keep.append(e)
    ev=keep; print('events',len(ev),'excluded outside period',excl_period)
    res={'meta':dict(n_events=len(ev),excl_period=excl_period,span_days=SPAN)}
    cnt=collections.defaultdict(lambda:collections.Counter())
    for e in ev:
        c=cnt[e['region']]; c['scored']+=1; c['has_tape']+=e['has_tape']; c['valid']+=e['valid']; c['pre_burst_not_valid']+=(e['pre'] and not e['valid'])
        c['markets']+=len(e['markets'])
    res['counts']={k:dict(v) for k,v in cnt.items()}
    modes=[('A',dict(cap=None,mode='A')),('B',dict(cap=None,mode='B')),('B2',dict(cap=None,mode='B',window=2)),('B3',dict(cap=None,mode='B',window=2,maxp=0.80)),('BASE200',dict(cap=200,mode='A'))]
    per={}; 
    for L in (2,5,15,60):
        for name,kw in modes:
            rows=U.score(ev,L,kw['cap'],kw['mode'],kw.get('window',U.W),kw.get('maxp',U.MAXP))
            for r,e in zip(rows,ev): r['region']=e['region']; r['title_slug']=e['slug']
            per[f'{name}|L{L}']=rows
    res['rows']=per
    res['meta']['events']={e['slug']:dict(region=e['region'],kind=e['kind'],series=e['series'],R=e['R'],valid=e['valid'],pre=e['pre'],has_tape=e['has_tape'],n_mk=e.get('n_mk',len(e['markets'])),n_tapes=len(e['markets']),basis=e.get('basis','')[:60],cids=[m['cid'] for m in e['markets']]) for e in ev}
    json.dump(res,open(sys.argv[1],'w'))
    # compact per-region table
    def tab(sel,L,name):
        rows=[r for r in per[f'{name}|L{L}'] if sel(r)]; return U.agg(rows)
    print('region | scored | tape | valid | valid-with-fills | B $/day | A $/day | B3 $/day (L2)')
    regs=sorted(cnt)
    for g in regs:
        v=lambda r,g=g: r['region']==g and r['valid']
        a=tab(v,2,'A'); b=tab(v,2,'B'); b3=tab(v,2,'B3')
        c=cnt[g]; print(g,'|',c['scored'],'|',c['has_tape'],'|',c['valid'],'|',b['with_fills'],'|',b['pnl'],b['per_cal_day'],'|',a['pnl'],a['per_cal_day'],'|',b3['pnl'],b3['per_cal_day'])
if __name__=="__main__": main()
