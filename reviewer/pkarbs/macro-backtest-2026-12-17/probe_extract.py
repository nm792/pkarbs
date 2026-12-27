"""Probe extract for Fable runs: how fast and by whom prices reprice after an official release, and where stale depth sits.
Input: events.json (pull_events.py) + tapes dir (pull_tapes.py) for US macro; cb tapes json (cb_bt.py OUT.tapes.json) for central banks.
Per event output (winner-aligned: wp = price if token is the resolved-winning token else 1-price):
 pre_wp = last wp before R; n_pre120/n_post60 = prints in [R-120,R)/[R,R+60); first_s = secs R to first print;
 s_wp50/s_wp90/s_wp97 = secs from R until wp first >= 0.5/0.9/0.97 (None if never within 3600 s);
 first_mover = side+token class of first print with wp-pre_wp>=0.05 ("BUYwin" = taker buys winning token, "SELLlose" = taker sells losing token, ...);
 stale_sh_0_10/10_60 = shares taker-bought of the winning token at price<=0.80 in [R,R+10),[R+10,R+60); stale_usd = same in dollars (price x shares);
 buy_sh_0_10 = all winning-token taker buy shares in [R,R+10) (any price). Units: seconds, shares, $.
Tapes are public data-api v2 trades (taker side assumed, UNVERIFIED); whole-second stamps."""
import json,sys,os,csv,datetime as dt
sys.path.insert(0,'.'); import macro_bt as M, classify as C
def feat(tapes_for_event,R):
    out=dict(pre_wp=None,n_pre120=0,n_post60=0,first_s=None,s_wp50=None,s_wp90=None,s_wp97=None,first_mover=None,stale_sh_0_10=0.,stale_sh_10_60=0.,stale_usd=0.,buy_sh_0_10=0.)
    pre=[];post=[]
    for t,win in tapes_for_event:
        for z in t:
            ts,side,tok,sz,p=z[:5]
            if tok not in (0,1): continue
            wp=p if tok==win else 1-p
            (pre if ts<R else post).append((ts,side,tok==win,sz,p,wp))
    pre.sort(); post.sort()
    out['n_pre120']=sum(1 for x in pre if x[0]>=R-120); out['n_post60']=sum(1 for x in post if x[0]<R+60)
    if pre: out['pre_wp']=round(pre[-1][5],3)
    if post: out['first_s']=post[0][0]-R
    base=out['pre_wp'] if out['pre_wp'] is not None else 0.5
    for x in post:
        d=x[0]-R
        if d>3600: break
        for k,th in (('s_wp50',.5),('s_wp90',.9),('s_wp97',.97)):
            if out[k] is None and x[5]>=th: out[k]=d
        if out['first_mover'] is None and x[5]-base>=0.05: out['first_mover']=x[1]+('win' if x[2] else 'lose')
        if x[1]=='BUY' and x[2]:
            if d<10: out['buy_sh_0_10']+=x[3]
            if x[4]<=0.80:
                if d<10: out['stale_sh_0_10']+=x[3]; out['stale_usd']+=x[3]*x[4]
                elif d<60: out['stale_sh_10_60']+=x[3]; out['stale_usd']+=x[3]*x[4]
    for k in ('stale_sh_0_10','stale_sh_10_60','stale_usd','buy_sh_0_10'): out[k]=round(out[k],1)
    return out
def main(evjson,tapedir,cbjson,outcsv,outsum):
    rows=[]
    for e in json.load(open(evjson)):
        R=M.rule_time(e['slug'],e['end'] or '')
        if R is None or not e['markets']: continue
        ts=[]
        for m in e['markets']:
            p=f"{tapedir}/{m['cid']}.json"
            if os.path.exists(p): ts.append((json.load(open(p)),m['win']))
        if not ts: continue
        f=feat(ts,R); f.update(kind='us_macro',type=C.typ(dict(e,tags=e.get('tags',[]))),slug=e['slug'][:60],R=dt.datetime.fromtimestamp(R,dt.timezone.utc).strftime('%Y-%m-%d %H:%MZ'),n_mk=len(ts)); rows.append(f)
    for e in json.load(open(cbjson)):
        if 'tapes' not in e: continue
        ts=[(m['t'],m['win']) for m in e['tapes'].values()]
        if not ts: continue
        f=feat(ts,e['R']); f.update(kind='central_bank',type=e['series'],slug=e['slug'][:60],R=dt.datetime.fromtimestamp(e['R'],dt.timezone.utc).strftime('%Y-%m-%d %H:%MZ'),n_mk=len(ts)); rows.append(f)
    cols=['kind','type','slug','R','n_mk','pre_wp','n_pre120','n_post60','first_s','s_wp50','s_wp90','s_wp97','first_mover','buy_sh_0_10','stale_sh_0_10','stale_sh_10_60','stale_usd']
    w=csv.DictWriter(open(outcsv,'w'),fieldnames=cols); w.writeheader(); [w.writerow({k:r[k] for k in cols}) for r in rows]
    import statistics as S,collections
    def q(v):
        v=sorted(x for x in v if x is not None); 
        return None if not v else dict(n=len(v),p25=v[len(v)//4],median=v[len(v)//2],p75=v[3*len(v)//4])
    summ={}
    for kind in ('us_macro','central_bank'):
        sub=[r for r in rows if r['kind']==kind and r['n_post60']>=5 and r['n_post60']>=3*r['n_pre120']]  # burst-valid
        summ[kind]=dict(events_all=sum(1 for r in rows if r['kind']==kind),events_burst_valid=len(sub),
          s_wp90=q([r['s_wp90'] for r in sub]),s_wp97=q([r['s_wp97'] for r in sub]),first_s=q([r['first_s'] for r in sub]),
          first_mover=dict(collections.Counter(r['first_mover'] for r in sub)),
          stale_usd_total=round(sum(r['stale_usd'] for r in sub)),events_with_stale=sum(1 for r in sub if r['stale_usd']>0),
          stale_usd_per_event=q([r['stale_usd'] for r in sub]))
    json.dump(summ,open(outsum,'w'),indent=1); print(json.dumps(summ,indent=1))
if __name__=="__main__": main(*sys.argv[1:6])
