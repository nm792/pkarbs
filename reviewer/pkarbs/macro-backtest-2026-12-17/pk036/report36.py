import json,sys,collections,datetime as dt,random,re
sys.path.insert(0,'.'); sys.path.insert(0,'..'); import uncapped as U
R=json.load(open(sys.argv[1])); rows=R['rows']; meta=R['meta']['events']; SPAN=U.SPAN
corp={x['slug']:x for x in json.load(open('list_corp.json'))}
def grp(slug):
    m=meta[slug]; r=m['region']
    if r.startswith('US:'): return 'US'
    if r.startswith('CB official'): return 'CB_official'
    if r.startswith('CB nominal'): return 'CB_nominal'
    if r.startswith('NON-US'): return 'NONUS'
    return 'CORP'
def sel(mode,L,groups,valid=True):
    return [x for x in rows[f'{mode}|L{L}'] if grp(x['title_slug']) in groups and (x['valid'] or not valid)]
def line(name,mode,L,groups,valid=True):
    a=U.agg(sel(mode,L,groups,valid)); return a
print('## reconciliation (events scored = event with at least one resolved binary market with a tape; valid = burst test)')
cnt=collections.defaultdict(lambda:[0,0,0])
for s,m in meta.items():
    g=grp(s); c=cnt[g]; c[0]+=1; c[1]+=m['has_tape']; c[2]+=m['valid']
for g,c in cnt.items(): print(g,'scored',c[0],'with tape',c[1],'valid',c[2])
sets=[('PK-031 set: US + CB official clock (excl RBI, BoK)',['US','CB_official']),
 ('+ non-US macro (all regions)',['US','CB_official','NONUS']),
 ('+ CB nominal clocks (RBI, BoK, BoJ, PBoC, Copom)',['US','CB_official','NONUS','CB_nominal']),
 ('+ corporate (EPS beat + KPI)',['US','CB_official','NONUS','CB_nominal','CORP'])]
print('\n## headline $/calendar day (valid events; sum over groups), per mode and L')
for nm,g in sets:
    print(nm)
    for mode in ('A','B','B2','B3','BASE200'):
        print('  ',mode,' | '.join(f"L{L}: {line(nm,mode,L,g)['per_cal_day']} (n={line(nm,mode,L,g)['events']}, ${line(nm,mode,L,g)['pnl']})" for L in (2,5,15,60)))

ALL=['US','CB_official','NONUS','CB_nominal','CORP']
print('\n## per-region lines (valid; L2 B total/day | A | B3 | L5 B/day | L15 B/day | L60 B/day), events scored/valid/with fills')
reg=collections.defaultdict(list)
for x in rows['B|L2']: reg[meta[x['title_slug']]['region']].append(x['title_slug'])
def regline(r):
    out=[]
    sl=set(reg[r]); 
    def a(mode,L): return U.agg([x for x in rows[f'{mode}|L{L}'] if x['title_slug'] in sl and x['valid']])
    b=a('B',2); return f"{r} | scored {len(sl)} valid {b['events']} fills {b['with_fills']} | B ${b['pnl']} ({b['per_cal_day']}/d) | A ${a('A',2)['pnl']} ({a('A',2)['per_cal_day']}/d) | B3 ${a('B3',2)['pnl']} ({a('B3',2)['per_cal_day']}/d) | B L5 {a('B',5)['per_cal_day']} L15 {a('B',15)['per_cal_day']} L60 {a('B',60)['per_cal_day']} | per event ${b['per_event']}"
for r in sorted(reg): print(regline(r))
print('\n## Fed 29 Jul 2026 share (valid-R)')
for nm,g in [('PK-031 set',['US','CB_official']),('all groups',ALL)]:
    for mode in ('A','B','B2','B3'):
        r=sorted(sel(mode,2,g),key=lambda x:-x['pnl']); tot=sum(x['pnl'] for x in r)
        top=[x for x in r if x['title_slug']=='fed-decision-in-july-181'][0]
        print(nm,mode,'L2 total $%d ($%.1f/day); fed-decision-in-july-181 $%d = %.1f%%; ex-top1 $%.1f/day, ex-top5 $%.1f/day, ex-top10 $%.1f/day; top5 slugs %s'%(tot,tot/SPAN,top['pnl'],100*top['pnl']/tot,(tot-r[0]['pnl'])/SPAN,(tot-sum(x['pnl'] for x in r[:5]))/SPAN,(tot-sum(x['pnl'] for x in r[:10]))/SPAN,[(x['title_slug'][:30],round(x['pnl'])) for x in r[:5]]))
print('\n## overlap across groups (L2, B): shared condition ids, shared slugs, same-hour fills')
cid={g:set() for g in ALL}; sl={g:set() for g in ALL}
for s,m in meta.items():
    if m['valid']: cid[grp(s)].update(m['cids']); sl[grp(s)].add(s)
fl={g:[(x['R'],x['title_slug']) for x in rows['B|L2'] if grp(x['title_slug'])==g and x['valid'] and x['fills']] for g in ALL}
for i,a in enumerate(ALL):
    for b in ALL[i+1:]:
        sh=sum(1 for ra,_ in fl[a] for rb,_ in fl[b] if abs(ra-rb)<3600)
        days=len({dt.datetime.fromtimestamp(r,dt.timezone.utc).date() for r,_ in fl[a]}&{dt.datetime.fromtimestamp(r,dt.timezone.utc).date() for r,_ in fl[b]})
        print(a,'x',b,'| shared cids',len(cid[a]&cid[b]),'| shared slugs',len(sl[a]&sl[b]),'| fill pairs within 1h',sh,'| shared fill days',days)
print('\n## decay: first half vs second half of period (combined valid, B L2, $/calendar day over each half-span)')
mid=dt.datetime(2026,3,9,tzinfo=dt.timezone.utc).timestamp()
for nm,g in [('PK-031 set',['US','CB_official']),('all',ALL)]:
    r=sel('B',2,g); h1=[x for x in r if x['R']<mid]; h2=[x for x in r if x['R']>=mid]
    print(nm,'first half n',len(h1),'$%.1f/day'%(sum(x['pnl'] for x in h1)/(SPAN/2)),'| second half n',len(h2),'$%.1f/day'%(sum(x['pnl'] for x in h2)/(SPAN/2)))
print('\n## bootstrap (day-clustered) all groups combined valid, B, by L')
for L in (2,5,15,60): print('L',L,U.boot(sel('B',L,ALL),500))
print('A',[ (L,U.boot(sel('A',L,ALL),500)) for L in (2,5)])
print('\n## nominal-clock groups: where is the tape burst relative to R?')
import glob
for r in ['CB nominal clock: BCB Copom (Brazil)','CB nominal clock: Bank of Japan','CB nominal clock: Bank of Korea','CB nominal clock: PBoC (China LPR)','CB nominal clock: Reserve Bank of India','NON-US macro: South Korea','CB official clock: ECB','CB official clock: SARB (South Africa)']:
    sl=[s for s,m in meta.items() if m['region']==r]
    print(r,len(sl),'events; valid',sum(meta[s]['valid'] for s in sl),'; burst BEFORE R (release earlier than the clock)',sum(1 for s in sl if meta[s]['pre'] and not meta[s]['valid']))

print('\n## CORP detail')
def ktype(t):
    t=t.lower()
    if 'beat quarterly earnings' in t: return 'EPS beat'
    if re.search(r'same store|comparable|comp sales|comps',t): return 'same-store / comparable sales'
    if re.search(r'subscriber|users|payers|customers|members|mau',t): return 'subscribers / users / customers'
    if re.search(r'deliver|shipment|production|barrels|airplane|rooms',t): return 'deliveries / shipments / production'
    if re.search(r'orders|trips|rides|nights|bookings',t): return 'orders / trips / rides / bookings'
    if re.search(r'revenue|sales|growth|margin|provision|income',t): return 'revenue / growth / margin lines'
    return 'other KPI'
ck=collections.defaultdict(list)
for x in rows['B|L2']:
    if meta[x['title_slug']]['kind']=='CORP': ck[ktype(corp[x['title_slug']]['title'])].append(x)
for k,v in sorted(ck.items()):
    va=[x for x in v if x['valid']]; a=U.agg(va)
    ya=U.agg([x for x in rows['A|L2'] if x['title_slug'] in {y['title_slug'] for y in va}]); 
    print(k,'| scored',len(v),'valid',len(va),'fills',a['with_fills'],'| B $%d ($%.1f/day, $%.0f/valid event) | A $%d ($%.1f/day) | stake B $%d'%(a['pnl'],a['per_cal_day'],a['per_event'],ya['pnl'],ya['per_cal_day'],a['stake']))
cc=collections.defaultdict(lambda:[0,0,0.0])
for x in rows['B|L2']:
    m=meta[x['title_slug']]
    if m['kind']!='CORP': continue
    c=cc[m['series']]; c[0]+=1; c[1]+=x['valid']; c[2]+=x['pnl'] if x['valid'] else 0
print('companies with valid events:',sum(1 for v in cc.values() if v[1]),'of',len(cc),'companies scored')
print('top companies by valid-event $ (B, L2):',sorted([(round(v[2]),k,v[0],v[1]) for k,v in cc.items() if v[1]],reverse=True)[:12])
print('corp valid events with pre-release burst (burst BEFORE acceptance time, so R late):',sum(1 for m in meta.values() if m['kind']=='CORP' and m['pre'] and not m['valid']),'of',sum(1 for m in meta.values() if m['kind']=='CORP'))
print('corp events with any tape trade within R-600..R+300:')
nor=json.load(open('nor_corp.json'))
print('no timestamp source:',len(nor),collections.Counter(x['why'][:60] for x in nor).most_common(6))
import itertools
names=collections.Counter(x.get('company') or x['title'].split('(')[-1][:8] for x in nor)
print('sample no-timestamp:',[ (x['title'][:50],x['why'][:40]) for x in nor[:0]])
tw=[x for x in nor if x['why'].startswith('files 6-K')]; print('6-K filers:',sorted({x['company'] for x in tw})[:40])
ni=[x for x in nor if x['why'].startswith('company not')]; print('not identified (n=%d):'%len(ni),sorted({x['title'][:45] for x in ni})[:30])
n2=[x for x in nor if x['why'].startswith('no 8-K')]; print('no 8-K 2.02 within 2d (n=%d):'%len(n2),sorted({x.get('company','') for x in n2})[:30])

print('\n## extras')
eps={s for s,m in meta.items() if m['region']=='CORP EPS beat'}
for mode in ('A','B','B3'):
    for L in (2,5,15,60):
        allr=sel(mode,L,ALL); ex=[x for x in allr if x['title_slug'] not in eps]
        print(mode,'L',L,'all groups $%.1f/day (n=%d, $%d)'%(U.agg(allr)['per_cal_day'],len(allr),U.agg(allr)['pnl']),'| ex EPS-beat $%.1f/day (n=%d)'%(U.agg(ex)['per_cal_day'],len(ex)),'| NONUS+CORP only $%.1f/day'%U.agg(sel(mode,L,['NONUS','CORP']))['per_cal_day'])
a=U.agg(sel('A',2,ALL)); print('A L2 all: per valid event $%.0f; stake $%d; events with fills %d; pct per $ %s'%(a['per_event'],a['stake'],a['with_fills'],a['pct_per_dollar']))
b=U.agg(sel('B',2,ALL)); print('B L2 all: per valid event $%.0f; stake $%d; events with fills %d; pct per $ %s'%(b['per_event'],b['stake'],b['with_fills'],b['pct_per_dollar']))
# series count of valid events with fills by region, combined row count
print('scored events total (all groups, in period):',len(meta),'valid',sum(m['valid'] for m in meta.values()))
# fee05 sensitivity
for mode in ('A','B'):
    a=U.agg(sel(mode,2,ALL)); print(mode,'L2 fee05 $/day',a['per_cal_day05'])
# baseline: cap 200 per region groups
for g in (['US'],['CB_official'],['NONUS'],['CORP']): print('BASE200 L2',g,U.agg(sel('BASE200',2,g))['per_cal_day'],'events',U.agg(sel('BASE200',2,g))['events'])
