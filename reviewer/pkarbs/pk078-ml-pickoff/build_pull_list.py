import json,csv,sys,collections,datetime as dt
week, evmap, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
csv.field_size_limit(10**9)
# title prefix -> (class, release ISO or '', half window minutes, source of the release instant)
R = [
 ('November Inflation Canada', 'intl macro', '2026-12-15T13:30:00Z', 10, 'Statistics Canada The Daily 08:30:00 ET (agency clock)'),
 ('November Inflation UK', 'intl macro', '2026-12-16T07:00:00Z', 10, 'ONS 07:00:00 UK time (agency clock)'),
 ('Aug-Oct Unemployment Rate - U.K.', 'intl macro', '2026-12-15T07:00:00Z', 10, 'ONS labour market 07:00:00 UK time (agency clock); event map said 13:30Z, which is the US clock and wrong'),
 ('University of Michigan Consumer Sentiment', 'US macro', '2026-12-18T15:00:00Z', 10, 'University of Michigan final release 10:00:00 ET (agency clock)'),
 ('General Mills Q2 organic net sales growth', 'KPI', '2026-12-17T12:02:29Z', 30, 'SEC EDGAR 8-K acceptance 12:02:29Z; wire can precede it, so window is 30 min each side'),
 ('Will Micron Q1 NAND revenue', 'KPI', '2026-12-17T21:02:00Z', 30, 'SEC EDGAR 8-K acceptance 21:02:00Z; wire can precede it'),
 ('Will Micron Q1 DRAM revenue', 'KPI', '2026-12-17T21:02:00Z', 30, 'SEC EDGAR 8-K acceptance 21:02:00Z; wire can precede it'),
 ('Micron Q1 adjusted gross margin', 'KPI', '2026-12-17T21:02:00Z', 30, 'SEC EDGAR 8-K acceptance 21:02:00Z; wire can precede it'),
 ('Will Oracle (ORCL) beat', 'KPI EPS-beat', '2026-12-14T21:15:02Z', 30, 'SEC EDGAR 8-K acceptance 21:15:02Z; held window shows the book moved at 21:05:03.528Z, so pull 30 min each side'),
 ('Bank of Japan Decision', 'intl central bank', '', 0, 'NO FIXED CLOCK: Bank of Japan publishes when the meeting ends. IT: read the time on the Bank of Japan statement page, then pull 10 min each side'),
 ('Central Bank of Chile decision', 'intl central bank', '', 0, 'UNVERIFIED: IT reads the press release time on bcentral.cl, then pulls 10 min each side'),
 ('Central Bank of Colombia decision', 'intl central bank', '', 0, 'UNVERIFIED: IT reads the press release time on banrep.gov.co, then pulls 10 min each side'),
 ('South Korean SA Unemployment', 'intl macro', '', 0, 'UNVERIFIED: Statistics Korea release time; IT reads kostat.go.kr, then pulls 10 min each side'),
 ('Core PCE MoM', 'US macro', '2026-12-23T13:30:00Z', 10, 'BEA 08:30:00 ET (agency clock). FUTURE: pull after 23 Dec 14:00Z'),
 ('Core PCE YoY', 'US macro', '2026-12-23T13:30:00Z', 10, 'BEA 08:30:00 ET. FUTURE'),
 ('PCE YoY', 'US macro', '2026-12-23T13:30:00Z', 10, 'BEA 08:30:00 ET. FUTURE'),
 ('PCE MoM', 'US macro', '2026-12-23T13:30:00Z', 10, 'BEA 08:30:00 ET. FUTURE'),
 ('Canada GDP', 'intl macro', '2026-12-23T13:30:00Z', 10, 'Statistics Canada 08:30:00 ET. FUTURE'),
]
rows=[]
for e in json.load(open(week)):
    hit=[r for r in R if e['title'].startswith(r[0])]
    if not hit: continue
    _,cls,iso,half,src=hit[0]
    for m in e['markets']:
        a=b=''
        if iso:
            t=dt.datetime.fromisoformat(iso.replace('Z','+00:00')); a=(t-dt.timedelta(minutes=half)).strftime('%Y-%m-%dT%H:%M:%SZ'); b=(t+dt.timedelta(minutes=half)).strftime('%Y-%m-%dT%H:%M:%SZ')
        rows.append(dict(event_class=cls,event=e['slug'],event_title=e['title'],outcome=m.get('groupItemTitle') or m['question'],condition_id=m['conditionId'],release_iso=iso,window_start=a,window_end=b,release_source=src,gamma_event_volume_shares=round(float(e['volume'] or 0))))
rows.sort(key=lambda r:(r['release_iso'] or '9',r['event']))
with open(outdir+'/pull-list-free-tier-2026-12-22.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
c=collections.Counter((r['event_class'],r['event']) for r in rows); print(len(rows),'markets',len(c),'events'); print(collections.Counter(k[0] for k in c))
# archive probes: one closed event per class per month, Mar-Nov 2026, first market only (metadata calls cost no rows)
pm=collections.OrderedDict()
for r in csv.DictReader(open(evmap)):
    d=(r['release_utc'] or r['end_date_gamma'])[:7]
    if r['closed']=='True' and '2026-03'<=d<='2026-11' and r['condition_ids']:
        k=(r['category'],d)
        if k not in pm: pm[k]=dict(category=r['category'],month=d,title=r['title'],release_utc=r['release_utc'],end_date_gamma=r['end_date_gamma'],condition_id=r['condition_ids'].split(';')[0])
with open(outdir+'/archive-probes-mar-nov-2026.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(next(iter(pm.values())))); w.writeheader(); w.writerows(pm.values())
print(len(pm),'probes',collections.Counter(k[0] for k in pm))
