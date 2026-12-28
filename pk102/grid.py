import json,sys,os,collections
sys.path.insert(0,'/tmp/pk')
import own_pickoff as P
G=(25,50,75,100,150,200,300,500,750,1000,1500,2000,3000,5000,9000)
spec=json.load(open('/tmp/pk/spec.json'))
tab=collections.OrderedDict()
for e in spec:
    if e.get('invalid_reason'): continue
    b,res=P.run_event('/tmp/data/'+e['folder'],e['release_ms'],e['event'],e['event_class'],e['source'],'ts',G)
    t={L:0.0 for L in G}; n=0
    for r in res:
        if r.get('result')=='SCORED':
            n+=1
            for L in G: t[L]+=r['lat'][str(L)]['pnl_settle_200']
    tab[e['event']]=(e['event_class'],n,t)
print('release',*G,sep=' | ')
tot={L:0.0 for L in G}
for k,(c,n,t) in tab.items():
    print(k,c,n,*[round(t[L],2) for L in G],sep=' | ')
    for L in G: tot[L]+=t[L]
print('TOTAL',*[round(tot[L],2) for L in G],sep=' | ')
json.dump({k:{'cls':c,'n':n,'pnl':{str(L):t[L] for L in G}} for k,(c,n,t) in tab.items()},open('/tmp/pk/grid.json','w'),indent=1)
