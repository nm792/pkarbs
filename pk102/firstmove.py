import json,gzip,glob,statistics as st,collections,sys
spec=json.load(open('/tmp/pk/spec.json'))
def q(a,p):
    a=sorted(a)
    return a[min(len(a)-1,int(round(p*(len(a)-1))))] if a else None
def files(f):
    if f.startswith('P170'): return ['/tmp/raw/pce1125.gz']
    if f.startswith('P245'): return ['/tmp/raw/jobs1204.gz']
    n=f.split('/')[-1][:14]
    return sorted(glob.glob('/tmp/raw/%s_books-*.gz'%n))
def top(r): return (tuple((l['price'],l['size']) for l in r.get('bids',[])[:3]),tuple((l['price'],l['size']) for l in r.get('asks',[])[:3]))
def tops(r): return (r.get('bid'),r.get('ask')) if 'bid' in r else (r['bids'][0]['price'] if r['bids'] else None, r['asks'][0]['price'] if r['asks'] else None)
res=[]
for e in spec:
    R=e['release_ms']; rows=[]
    for fn in files(e['folder']):
        for l in gzip.open(fn,'rt'):
            try: r=json.loads(l)
            except: continue
            if r.get('ev')=='book' or 'asset' in r: rows.append(r)
    if not rows: print(e['event'],'NO ROWS');continue
    rows.sort(key=lambda r:(r['ts'],r['recv_ms']))
    tsmin=rows[0]['ts']-R; tsmax=rows[-1]['ts']-R
    last={};first_ts={};first_rc={};lag=[]
    for r in rows:
        a=r['asset']
        if r['ts']<=R: last[a]=tops(r); continue
        if r['ts']<=R+10000: lag.append(r['recv_ms']-r['ts'])
        if a in last and tops(r)!=last[a] and a not in first_ts:
            first_ts[a]=r['ts']-R; first_rc[a]=r['recv_ms']-R
    v=sorted(first_ts.values()); vr=sorted(first_rc.values())
    res.append(dict(event=e['event'],cls=e['event_class'],R=R,span=(tsmin,tsmax),ntok=len(last),nmove=len(v),
      first_ts=v[0] if v else None,first_rc=vr[0] if vr else None,med=st.median(v) if v else None,p90=q(v,.9),
      lag_med=st.median(lag) if lag else None,lag_p90=q(lag,.9),nlag=len(lag),
      mv_le_2s=sum(1 for x in v if x<=2000),mv_le_10s=sum(1 for x in v if x<=10000)))
for r in res: print(r)
json.dump(res,open('/tmp/pk/firstmove.json','w'),indent=1)
