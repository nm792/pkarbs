import csv, json, sys, urllib.request, datetime as dt
root, outdir = sys.argv[1], sys.argv[2]
def ms(s): return int(dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()*1000)
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent':'curl/8.5.0'}), timeout=30))
CLS = {'bank-of-england':('intl central bank','Bank of England scheduled publication 12:00:00 UK time (calendar clock; ms vs publisher unverified)'),
       'bank-of-mexico':('intl central bank','Banxico scheduled announcement 13:00:00 Mexico City = 19:00:00Z (calendar clock; ms unverified)'),
       'bank-of-russia':('intl central bank','Bank of Russia scheduled press release 13:30:00 Moscow = 10:30:00Z (calendar clock; ms unverified)'),
       'ecb':('intl central bank','ECB scheduled 13:15:00Z')}
rows=[]; conds={}
for mf in ('MANIFEST.csv','MANIFEST-edgar-times.csv'):
    for r in csv.DictReader(open(f'{root}/marketlens-releases/{mf}')):
        ev=r['event']; usable='1'; note=''
        key=[k for k in CLS if k in ev]
        if key:
            cls,src=CLS[key[0]]; R=r['release_time']
            if key[0]=='ecb': usable='0'; note='ML data ends 12:07:20Z, before the 13:15:00Z decision'; R='2026-12-17T13:15:00Z'
        elif ev.startswith('edgar-'):
            cls='KPI EPS-beat'; R=r['release_time']; src='SEC EDGAR 8-K Item 2.02 acceptance time (to the second; the wire release can precede it)'
        else:
            cls='KPI EPS-beat'; R=r['release_time']; usable='0'; src='none'; note='proxy or wrong release time (IT README-PK: ignore this folder)'
        ev={'extra-Oracle-ORCL-beat':'edgar-Oracle-ORCL','extra-General-Mills-GIS-beat':'General-Mills-GIS'}.get(ev, 'edgar-Micron-MU' if '-mu-quarterly' in ev else ev)
        rows.append(dict(event=ev,event_class=cls,outcome=r['outcome'],condition_id=r['condition_id'],path=r['path'],release_ms=ms(R),release_iso=R,release_source=src,usable=usable,note=note))
        conds[r['condition_id']]=None
w={}; meta={}
for c in conds:
    try:
        g=get('https://gamma-api.polymarket.com/markets?condition_ids=%s&closed=true'%c)
        if not g: g=get('https://gamma-api.polymarket.com/markets?condition_ids=%s'%c)
        g=g[0]; p=list(map(float,json.loads(g['outcomePrices'])))
        w[c]=('Yes' if p[0]==1.0 else 'No') if g.get('closed') and sorted(p)==[0.0,1.0] else None
        meta[c]={'question':g.get('question'),'closed':g.get('closed'),'outcomePrices':p,'feeSchedule':g.get('feeSchedule'),'endDate':g.get('endDate'),'volume':g.get('volume')}
    except Exception as e:
        w[c]=None; meta[c]={'error':str(e)}
with open(f'{outdir}/releases.csv','w',newline='') as f:
    wr=csv.DictWriter(f,fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)
json.dump(w,open(f'{outdir}/winners.json','w'),indent=1); json.dump(meta,open(f'{outdir}/gamma_meta.json','w'),indent=1)
for c in w: print(c[:12], w[c], (meta[c].get('question') or meta[c].get('error'))[:70], meta[c].get('feeSchedule'))
