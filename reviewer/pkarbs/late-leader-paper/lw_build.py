import csv,json,glob,sys,time
sys.path.insert(0,'/home/user/pk-rev/reviewer/pkarbs/paper-score'); import settle as S
dec={}
for f in glob.glob('lw/*decisions.jsonl'):
    for l in open(f):
        r=json.loads(l)
        if r.get('order'): dec[(f.split('-decisions')[0],r['order'])]=r
out=[];cache={}
for f in sorted(glob.glob('lw/*fills.csv')):
    key=f.split('-fills')[0]; host='J1' if 'j1' in f else 'Prime'
    for r in csv.DictReader(open(f)):
        q=float(r.get('filled_qty') or 0)
        if q<=0: continue
        cond,tok=r['instrument_id'].split('.')[0].split('-')
        if cond not in cache: cache[cond]=S.gamma_market(cond)
        m=cache[cond]; v=S.settle_value(m,tok)
        if v is None: continue
        toks=json.loads(m['clobTokenIds']); oc=json.loads(m['outcomes'])[toks.index(tok)]
        d=dec.get((key,r['client_order_id']),{})
        bk=d.get('books',{}); lb,la=(bk.get(oc) or [None,None]); ob=[v2 for k2,v2 in bk.items() if k2!=oc]
        px=float(r['avg_px']); c=S.comm(r['commissions'])
        out.append(dict(host=host,ts=r['ts_init'][:19],slug=m['slug'],fam=m['slug'].split('-up')[0].split('-on-')[0][:12],arm=d.get('arm'),side=oc,
            bid=lb,ask=la,spread=None if la is None or lb is None else round(la-lb,3),obid=ob[0][0] if ob else None,oask=ob[0][1] if ob else None,
            limit=d.get('limit'),sh_req=d.get('shares'),q=q,px=px,cost=q*px,win=v==1.0,pnl=q*(v-px)-c))
json.dump(out,open('lw_trades.json','w'),indent=0)
print(len(out), sum(o['pnl'] for o in out))
import collections; print(collections.Counter(o['fam'] for o in out))
