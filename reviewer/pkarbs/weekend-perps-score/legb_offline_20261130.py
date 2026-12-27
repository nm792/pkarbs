import json,gzip,sys,urllib.request,datetime as dt,collections
D=sys.argv[1]
U=lambda *a: dt.datetime(*a,tzinfo=dt.timezone.utc).timestamp()
T=U(2026,11,30,14,30)
FRI=U(2026,11,27,18,0)   # NYSE early close day after Thanksgiving
rows=collections.defaultdict(list)
with gzip.open(D+'/pm_20261130.jsonl.gz','rt') as f:
  for l in f:
    try: r=json.loads(l)
    except: continue
    rows[r['symbol']].append(r)
SYMS=['SP500-USD','NAS100-USD','MU-USD','GOOG-USD','NVDA-USD','AMD-USD','SNDK-USD']
IDS={}
for s in SYMS: IDS[s]=rows[s][0]['instrument_id']
def mark_at(iid,t):
  S=int((t-120)*1000);E=int((t+120)*1000)
  u=f"https://api.perpetuals.polymarket.com/v1/info/mark-history?instrument_id={iid}&interval=1m&start_timestamp={S}&end_timestamp={E}"
  d=json.load(urllib.request.urlopen(u,timeout=20))['data']
  pre=[x for x in d if x[0]/1000<=t]
  return float(pre[-1][1]), pre[-1][0]/1000
def walk(levels,usd=200):
  got=0;cost=0
  for px,sz in levels:
    px=float(px);sz=float(sz)
    take=min(sz*px,usd-cost)
    cost+=take;got+=take/px
    if cost>=usd-1e-9: break
  return (cost/got if got else None), cost
def depth5(levels,ref,side):
  tot=0
  for px,sz in levels:
    px=float(px)
    if abs(px/ref-1)*1e4<=5: tot+=px*float(sz)
  return tot
out=[]
for s in SYMS:
  v=rows[s]
  F,Ft=mark_at(IDS[s],FRI)
  a=[r for r in v if r['ts']>=T-30*60][0]
  Sbp=(float(a['mark_price'])/F-1)*1e4
  rec=dict(sym=s,F=F,F_t=dt.datetime.fromtimestamp(Ft,dt.timezone.utc).strftime('%a %H:%MZ'),mark_T30=float(a['mark_price']),S_bp=round(Sbp,1),signal=abs(Sbp)>=100)
  ent=[r for r in v if T-29*60<=r['ts']<=T-20*60]
  ex=[r for r in v if T+5*60<=r['ts']<=T+10*60]
  if ent and ex:
    e=ent[0];x=ex[0]; sg=1 if Sbp>0 else -1
    ep,ec=walk(e['asks'] if sg>0 else e['bids'])
    xp,xc=walk(x['bids'] if sg>0 else x['asks'])
    g=sg*(xp/ep-1)*1e4
    mid_e=float(e['mid_price'])
    rec.update(entry_px=ep,exit_px=xp,gross_bp=round(g,1),net_bp=round(g-8,1),entry_depth5_usd=round(depth5(e['asks'] if sg>0 else e['bids'],mid_e,sg)),entry_t=dt.datetime.fromtimestamp(e['ts'],dt.timezone.utc).strftime('%H:%M:%SZ'),exit_t=dt.datetime.fromtimestamp(x['ts'],dt.timezone.utc).strftime('%H:%M:%SZ'))
  out.append(rec)
for r in out: print(json.dumps(r))
