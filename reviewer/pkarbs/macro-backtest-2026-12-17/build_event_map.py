"""Event map: every macro release, central-bank decision and company KPI/earnings event with a Polymarket market, 5 Jun 2025 on (closed AND open).
Usage: build_event_map.py OUT_DIR. Read-only network (gamma-api.polymarket.com). Release clock: rule by agency (see CLOCK) applied to the Gamma endDate DATE;
time_basis says how each time was set: AGENCY-CLOCK (standing agency schedule, per-date check pending), CAL-IT (IT central-bank calendar, when it lands), PENDING-EDGAR (company: 8-K acceptance time, not yet sourced), GAMMA-ENDDATE (only the market's own endDate, NOT an official time)."""
import json,subprocess,sys,re,os,csv,collections,datetime as dt
from zoneinfo import ZoneInfo
TAGS=["macro-indicators","kpis","economic-policy","fed","fed-rates","inflation","jobs","gdp","economy","earnings"]
def get(u):
    for i in range(5):
        try: return json.loads(subprocess.run(["curl","-s","--compressed","--max-time","60",u],capture_output=True,text=True).stdout)
        except Exception: pass
    return []
def pull():
    ev={}
    for tag in TAGS:
        for q in ("closed=true&end_date_min=2025-06-01","closed=false"):
            off=0
            while off<6000:
                b=get(f"https://gamma-api.polymarket.com/events?tag_slug={tag}&{q}&limit=100&offset={off}")
                if not isinstance(b,list) or not b: break
                for e in b: ev.setdefault(e['id'],dict(e,_tags=set()))['_tags'].add(tag)
                off+=100
                if len(b)<100: break
    return ev
# (category, series label, regex on slug+title, tz, local hh, mm, agency/source name)
CLOCK=[
 ("us_macro","CPI / prices / eggs",r"cpi|inflation-us|us-inflation|us-annual|us-monthly|inflation-(monthly|annual)|egg|price-of-dozen","America/New_York",8,30,"BLS (bls.gov release schedule 08:30 ET)"),
 ("us_macro","PPI",r"\bppi\b|producer-price","America/New_York",8,30,"BLS 08:30 ET"),
 ("us_macro","Jobs / unemployment / claims",r"jobs-added|how-many-jobs|unemployment-rate|jobless|claims|nonfarm|payroll","America/New_York",8,30,"BLS / DOL 08:30 ET"),
 ("us_macro","PCE / GDP / durables / retail / trade",r"pce|us-gdp|gdp-growth-in-q.*us|durable|retail-sales|trade-balance|housing-starts","America/New_York",8,30,"BEA / Census 08:30 ET"),
 ("us_macro","ISM / JOLTS / sentiment",r"ism-|jolts|consumer-sentiment|michigan|consumer-confidence","America/New_York",10,0,"ISM / BLS / UMich 10:00 ET"),
 ("central_bank","FOMC / Fed rate decision",r"fomc|fed-(decision|rate|interest)|fed-|-fed|federal-reserve|rate-cut|rate-hike|bps|fed-funds","America/New_York",14,0,"Federal Reserve, statement 14:00 ET"),
 ("central_bank","ECB",r"\becb\b|european-central","Europe/Berlin",14,15,"ECB decision 14:15 CET"),
 ("central_bank","Bank of England",r"bank-of-england|\bboe\b","Europe/London",12,0,"BoE decision 12:00 UK"),
 ("central_bank","Bank of Japan",r"bank-of-japan|\bboj\b",None,None,None,"BoJ varies, newswire"),
 ("central_bank","Other central banks",r"bank-of|central-bank|peoples-bank|\brba\b|\bsnb\b|riksbank|rate-decision|banxico|selic|copom","UNKNOWN",None,None,"per-bank published schedule (IT calendar)"),
 ("non_us_macro","Canada",r"canada","America/Toronto",8,30,"Statistics Canada 08:30 ET"),
 ("non_us_macro","UK",r"\buk\b|united-kingdom|uk-","Europe/London",7,0,"ONS 07:00 UK"),
 ("non_us_macro","Eurozone / Germany / France etc",r"eurozone|germany|france|italy|spain","Europe/Berlin",11,0,"Eurostat 11:00 CET (Destatis GDP 08:00 CET: differs by series)"),
 ("non_us_macro","China",r"china","Asia/Shanghai",9,30,"NBS China 09:30 CST"),
 ("non_us_macro","Japan",r"japan","Asia/Tokyo",8,50,"Japan stat 08:50 JST"),
 ("non_us_macro","Other non-US",r"india|korea|mexico|brazil|argentina|australia|turkey|swiss|new-zealand|russia","UNKNOWN",None,None,"per-country agency schedule (calendar pending)"),
 ("corp","Company KPI / earnings number",r"earnings|deliveries|revenue|eps|subscribers|users|shipments|beat|guidance|\bmau\b|\bdau\b|quarterly|\bq[1-4]\b|backlog|margin|growth|rides|rpm|arr|cross-border|comparable|medical-benefit","COMPANY",None,None,"company release; EDGAR 8-K acceptance time (PENDING)")]
BANKS=[("Bank of Canada",r"bank-of-canada|bank of canada","America/Toronto",9,45,"BoC 09:45 ET"),("RBA",r"reserve-bank-of-australia|\brba\b|reserve bank of australia","Australia/Sydney",14,30,"RBA 14:30 Sydney"),
 ("SNB",r"swiss national|\bsnb\b","Europe/Zurich",9,30,"SNB 09:30 CET"),("Reserve Bank of India",r"reserve bank of india|\brbi\b","Asia/Kolkata",10,0,"RBI 10:00 IST"),
 ("Banxico",r"bank of mexico|banxico","America/Mexico_City",13,0,"Banxico 13:00 Mexico City"),("Bank of Korea",r"bank of korea","Asia/Seoul",10,0,"BoK 10:00 KST"),
 ("RBNZ",r"reserve bank of new zealand|rbnz","Pacific/Auckland",14,0,"RBNZ 14:00 NZ"),("Riksbank",r"riksbank","Europe/Stockholm",9,30,"Riksbank 09:30"),("Norges Bank",r"norges","Europe/Oslo",10,0,"Norges 10:00")]
NOTREL=r"chair|powell|lisa-cook|lisa cook|warsh|nominat|announce|replacement|resign|fired|trump|largest|exchange rate|governor"
MULTI=r"in 202[5-9]|by (end|dec|june|july)|how many.*cuts|sep-dec|fed decisions|number of|end of 20"
def classify(e):
    s=(e['slug']+" "+(e['title'] or '')).lower(); k=("kpis" in e['_tags']) or ("earnings" in e['_tags'])
    if re.search(r"fed|fomc|bps|rate-cut|rate-hike",s) and re.search(NOTREL,s) and not re.search(r"dissent|decision",s): return None
    if re.search(r"fed|fomc|bps|rate cut|rate hike",s) and re.search(MULTI,s) and not re.search(r"dissent",s): return ("central_bank","Fed multi-meeting aggregate (no single R)","AGGREGATE",None,None,"not a single release")
    for nm,pat,tz,h,m,src in BANKS:
        if re.search(pat,s) and re.search(r"decision|rate",s): return ("central_bank",nm,tz,h,m,src+" (agency convention; IT calendar overrides)")
    for cat,ser,pat,tz,h,m,src in CLOCK:
        if re.search(pat,s):
            if cat=="corp" and not k: continue
            return cat,ser,tz,h,m,src
    return ("corp","Company KPI (unmatched)","COMPANY",None,None,"company release; EDGAR 8-K (PENDING)") if k else None
def main(out):
    ev=pull(); os.makedirs(out,exist_ok=True); rows=[]; excl=0
    ccsv=os.path.join(out,'central-bank-calendar-IT.csv'); cal={}
    for e in ev.values():
        c=classify(e)
        if not c: excl+=1; continue
        cat,ser,tz,h,m,src=c; end=e.get('endDate') or ''
        R=None;basis="GAMMA-ENDDATE"
        if tz not in(None,"UNKNOWN","COMPANY","AGGREGATE") and end:
            d=dt.date.fromisoformat(end[:10]); R=dt.datetime(d.year,d.month,d.day,h,m,tzinfo=ZoneInfo(tz)).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'); basis="AGENCY-CLOCK (date from Gamma endDate)"
        elif tz=="COMPANY": basis="PENDING-EDGAR"
        elif tz=="AGGREGATE": basis="NO-SINGLE-R"
        elif tz=="UNKNOWN": basis="PENDING-CAL-IT"
        mk=[dict(cid=m_.get('conditionId'),q=m_.get('question'),closed=m_.get('closed'),fee=(m_.get('feeSchedule') or {}).get('rate')) for m_ in e.get('markets',[])]
        rows.append(dict(venue="polymarket",category=cat,series=ser,event_id=e['id'],slug=e['slug'],title=e['title'],closed=e.get('closed'),
            end_date_gamma=end,release_utc=R,time_basis=basis,time_source=src,resolution_source=e.get('resolutionSource') or '',
            resolution_rule=(e.get('description') or '').replace('\n',' ')[:500],n_markets=len(mk),condition_ids=[x['cid'] for x in mk]))
    json.dump(rows,open(os.path.join(out,'event-map-polymarket.json'),'w'))
    with open(os.path.join(out,'event-map-polymarket.csv'),'w',newline='') as f:
        w=csv.writer(f); cols=["venue","category","series","event_id","slug","title","closed","end_date_gamma","release_utc","time_basis","time_source","resolution_source","resolution_rule","n_markets","condition_ids"]
        w.writerow(cols)
        for r in rows: w.writerow([r[c] if c!="condition_ids" else ";".join(r[c]) for c in cols])
    c=collections.Counter((r['category'],r['series'],r['time_basis'].split(' ')[0]) for r in rows)
    print("events total pulled",len(ev),"mapped",len(rows),"not a release",excl)
    for k,v in sorted(c.items()): print(k,v)
if __name__=="__main__": main(sys.argv[1])
