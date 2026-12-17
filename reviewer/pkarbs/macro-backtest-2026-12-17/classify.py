import json,re,collections,sys
T=[("us_cpi_prices",r"cpi|inflation-us|us-inflation|us-annual|us-monthly|inflation-(monthly|annual)|egg|ppi|price-of-"),
 ("us_jobs",r"jobs-added|how-many-jobs|unemployment|nonfarm|payroll|jobless|claims"),
 ("us_pce_gdp",r"pce|gdp"),
 ("us_surveys_other",r"ism-|jolts|retail-sales|consumer-sentiment|housing|durable|industrial-production|michigan|pmi|confidence"),
 ("fed_fomc",r"fomc|fed-|-fed|federal-reserve|rate-cut|rate-hike|interest-rate|bps|dot-plot"),
 ("other_central_banks",r"bank-of|ecb|boe|boj|pboc|peoples-bank|rba|snb|riksbank|central-bank|rate-decision"),
 ("non_us_macro",r"uk|canada|japan|china|korea|eurozone|germany|india|brazil|argentina|mexico|australia|france|italy|spain|turkey|russia|swiss|new-zealand"),
 ("corp_kpi_earnings",r"earnings|deliveries|revenue|eps|subscribers|users|shipments|beat|guidance|mau|dau|quarterly|q[1-4]")]
def typ(e):
    s=e['slug'].lower()+" "+(e['title'] or '').lower()
    k="kpis" in e['tags'] or "earnings" in e['tags']
    for n,p in T:
        if re.search(p,s): 
            if n=="corp_kpi_earnings" or not k or n.startswith("us_") or n.startswith("fed") : return n
            return n
    return "kpi_other" if k else "not_a_release"
def tod(e):
    t=(e['end'] or '')[11:16]
    return "date-only" if t in("00:00","23:59","03:59","04:59","11:59","15:59","16:00","05:00","04:00") else "intraday"
if __name__=="__main__":
    ev=[e for e in json.load(open(sys.argv[1])) if e['markets']]
    c=collections.defaultdict(lambda:[0,0,[],0])
    for e in ev:
        t=typ(e); x=c[t]; x[0]+=1; x[1]+=len(e['markets']); x[2].append(e['end'][:10]); x[3]+= tod(e)=="intraday"
    print("type | events | markets | first | last | intraday endDate time")
    for t,x in sorted(c.items(),key=lambda kv:-kv[1][0]): print(t,x[0],x[1],min(x[2]),max(x[2]),x[3])
