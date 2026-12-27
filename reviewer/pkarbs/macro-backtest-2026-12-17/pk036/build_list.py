"""PK-036 event list builder (non-US macro, central banks incl. RBI/BoK/BoJ/PBoC/Copom, all with an R from a stated source).
Output: list_nonus.json = [{group,series,slug,title,R,basis,note}] and nor_nonus.json = events with NO R and why."""
import csv,json,re,datetime as dt
rows=[r for r in csv.DictReader(open('event-map-polymarket.csv'))]
it=list(csv.DictReader(open('/home/user/rev/it/central_bank_decisions_20250606_20261210.csv')))
def utc(d,t): return dt.datetime.strptime(d+"T"+t,"%Y-%m-%dT%H:%M").replace(tzinfo=dt.timezone.utc).timestamp()
def R_map(s): return dt.datetime.strptime(s,"%Y-%m-%dT%H:%MZ").replace(tzinfo=dt.timezone.utc).timestamp()
def it_match(title,endd):
    t=title.lower().replace('’',"'"); key=None
    if 'bank of brazil' in t or 'copom' in t: key='BCB Copom'
    elif "people's bank of china" in t or 'pboc' in t: key='PBoC'
    elif 'bank of japan' in t: key='Bank of Japan'
    if not key: return None
    cands=[x for x in it if x['bank'].startswith(key)]
    d0=dt.date.fromisoformat(endd[:10])
    if key=='PBoC':
        c2=[x for x in cands if x['date'][:7]==endd[:7]]
        if c2: return c2[0]
    best=min(cands,key=lambda x:abs((dt.date.fromisoformat(x['date'])-d0).days),default=None)
    if best and abs((dt.date.fromisoformat(best['date'])-d0).days)<=5: return best
    return None
OFF={'Argentina':(-3,(16,0)),'Brazil':(-3,(9,0)),'Mexico':(-6,(6,0)),'South Korea':(9,(8,30)),'South Korean':(9,(8,30))}
out=[];no=[]
for r in rows:
    if r['closed']!='True' or r['category'] not in('central_bank','non_us_macro'): continue
    ser=r['series']; title=r['title']; endd=r['end_date_gamma']
    if ser.startswith('Fed multi'): no.append(dict(slug=r['slug'],series=ser,title=title,why='multi-meeting aggregate, no single R')); continue
    if title.startswith('Will Bank of America') or 'Trump' in title or 'Exchange Rate' in title: no.append(dict(slug=r['slug'],series=ser,title=title,why='not a macro/central-bank print (corporate / politics / FX level)')); continue
    grp='CB' if r['category']=='central_bank' else 'NONUS'
    if r['release_utc']:
        nominal=ser in('Reserve Bank of India','Bank of Korea')
        out.append(dict(group=grp,series=ser,slug=r['slug'],title=title,R=R_map(r['release_utc']),basis='NOMINAL clock (IT CSV: convention, not official)' if nominal else 'AGENCY clock (event map; CB: IT calendar 48f19d0505)'));continue
    m=it_match(title,endd)
    if m:
        out.append(dict(group=grp,series=m['bank'],slug=r['slug'],title=title,R=utc(m['date'],m['announcement_time_utc']),basis='IT CSV '+m['date']+' '+m['announcement_time_utc']+('Z NOMINAL' if 'NOMINAL' in m['note'] else 'Z'),note=m['note'][:120]));continue
    if grp=='NONUS':
        ctry=next((k for k in OFF if k.lower() in title.lower()),None)
        if ctry:
            off,(h,mi)=OFF[ctry]; d=dt.date.fromisoformat(endd[:10])
            R=dt.datetime(d.year,d.month,d.day,h,mi,tzinfo=dt.timezone.utc).timestamp()-off*3600
            out.append(dict(group=grp,series=ctry.replace('South Korean','South Korea'),slug=r['slug'],title=title,R=R,basis=f'STANDING local clock {h:02d}:{mi:02d} UTC{off:+d}, date = Gamma endDate (not date-checked)'));continue
    no.append(dict(slug=r['slug'],series=ser,title=title,why='no release-time source (not in IT calendar, no standing clock written)'))
json.dump(out,open('list_nonus.json','w'),indent=1); json.dump(no,open('nor_nonus.json','w'),indent=1)
import collections
print(len(out),'with R'); print(collections.Counter((x['group'],x['series']) for x in out))
print(len(no),'no R'); print(collections.Counter((x['series'],x['why'][:40]) for x in no))
