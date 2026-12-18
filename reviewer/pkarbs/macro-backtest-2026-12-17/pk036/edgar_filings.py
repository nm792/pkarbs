"""PK-036: corporate KPI/earnings events -> R = EDGAR 8-K (Item 2.02) acceptanceDateTime nearest the market endDate (+-2 days).
Company id: ticker in title '(TICK)' -> SEC company_tickers.json; else normalised name prefix vs SEC names. Output list_corp.json / nor_corp.json."""
import csv,json,re,subprocess,time,datetime as dt,concurrent.futures as cf,collections,os
UA="research-client research@example.com"
def get(u):
    for i in range(5):
        try:
            o=subprocess.run(["curl","-s","--compressed","--max-time","40","-A",UA,u],capture_output=True,text=True).stdout
            return json.loads(o)
        except Exception: time.sleep(1+i)
    return None
tk=json.load(open("ct.json"))
bytick={v['ticker'].upper():v for v in tk.values()}
def norm(s): return re.sub(r'\b(inc|corp|corporation|co|company|holdings|ltd|plc|the|group|class|a|de|nv)\b','',re.sub(r'[^a-z0-9 ]',' ',s.lower())).split()
names=[(norm(v['title']),v) for v in tk.values()]
rows=[r for r in csv.DictReader(open('event-map-polymarket.csv')) if r['category']=='corp' and r['closed']=='True']
def company(title):
    m=re.search(r'\(([A-Z][A-Z.\-]{0,5})\)',title)
    if m:
        t=m.group(1).replace('.','-')
        if t in bytick: return bytick[t],'ticker'
        return None,'ticker-not-in-SEC-list ('+m.group(1)+')'
    t=re.sub(r"^(Will |How many )","",title)
    pre=re.split(r"\s+(Q[1-4]|above|total|#|monthly|subscribers|announces|airplane|release|\'s|shipments|payers|nights|rides|orders)\b|\s+[A-Z][a-z]*\s+(revenue|sales)\b|'s ",t)[0]
    p=norm(pre)[:3]
    if not p: return None,'no name'
    c=[v for n,v in names if n[:len(p)]==p]
    if not c:
        c=[v for n,v in names if n[:1]==p[:1] and len(p)==1]
    if c: return sorted(c,key=lambda v:v['cic_str'] if 'cic_str' in v else v['cik_str'])[0],'name'
    return None,'name-no-match ('+pre[:30]+')'
cache={}
def subs(cik):
    if cik in cache: return cache[cik]
    j=get(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")
    r=[]
    if j:
        fl=[j['filings']['recent']]
        for ex_ in j['filings'].get('files',[]):
            if ex_.get('filingTo','0')>='2025-05-01':
                k=get('https://data.sec.gov/submissions/'+ex_['name'])
                if k: fl.append(k)
        for f in fl:
            for i,form in enumerate(f['form']):
                if form in('8-K','6-K','8-K/A') :
                    r.append((form,f['items'][i] if 'items' in f else '',f['acceptanceDateTime'][i],f['filingDate'][i]))
    cache[cik]=r; time.sleep(0.2); return r
out=[];no=[]
comp={}
for r in rows:
    c,how=company(r['title']); comp[r['slug']]=(c,how)
ciks=sorted({c['cik_str'] for c,h in comp.values() if c})
with cf.ThreadPoolExecutor(3) as ex: list(ex.map(subs,ciks))
def P(a): return dt.datetime.strptime(a[:19],"%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).timestamp()
offs=[]
for r in rows:
    c,how=comp[r['slug']]; t=r['title']
    if not c: no.append(dict(slug=r['slug'],title=t,why='company not identified: '+how)); continue
    e=dt.datetime.strptime(r['end_date_gamma'][:10],"%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp()+(int(r['end_date_gamma'][11:13])*3600 if len(r['end_date_gamma'])>10 else 0)
    cands=[(P(a),form,it) for form,it,a,fd in subs(c['cik_str']) if form=='8-K' and '2.02' in it]
    cands=[x for x in cands if abs(x[0]-e)<=2*86400]
    if not cands:
        why='no 8-K Item 2.02 within +-2 d of endDate'
        if any(f=='6-K' for f,_,_,_ in subs(c['cik_str'])): why='files 6-K (foreign issuer, no item codes): no timestamp source'
        no.append(dict(slug=r['slug'],title=t,why=why,company=c['title'])); continue
    x=min(cands,key=lambda z:abs(z[0]-e)); offs.append((x[0]-e)/3600)
    kind='beat_eps' if 'beat quarterly earnings' in t else 'kpi'
    out.append(dict(group='CORP',series=c['title'],kind=kind,ticker=c['ticker'],slug=r['slug'],title=t,R=x[0],basis='EDGAR 8-K Item 2.02 acceptanceDateTime',endd=r['end_date_gamma']))
json.dump(out,open('list_corp2.json','w')); json.dump(no,open('nor_corp2.json','w'),indent=1)
print(len(rows),'events;',len(out),'with R;',len(no),'without'); print(collections.Counter(x['why'][:45] for x in no).most_common(8))
offs.sort(); n=len(offs); print('acceptance minus endDate hours: p10 %.1f median %.1f p90 %.1f'%(offs[n//10],offs[n//2],offs[9*n//10]))
print(collections.Counter(x['kind'] for x in out))
