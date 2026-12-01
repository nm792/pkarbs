"""P3 (1 Dec): late-resolving replay across every Polymarket Up/Down family, PRINTS ONLY (FLOOR), same rule as the wti-15m evidence
(spec 0cf2f7d98b s.2): at t = end - lead, leader = token with the higher own last print (<= 12 h old); buy it at the earliest BUY print in
[t, end), fill $ = min($200, printed BUY $ at <= fill price + 0.02); skip if fill price > 0.85 or leader print >= 0.90 (spec s.3 bounds).
Hold to resolution; fee 0.01*p*(1-p) per share (crypto_fees_v2 rate on these series; checked per market where listed).
Lead = window/3 (15m -> 5 min = spec arm A; daily -> T-1h primary = spec s.7). Other windows' leads are NEW parameters (Nick's yes needed).
Depth proxy = printed BUY $ within fill+2c in the window (books are not stored historically). Paper only; nothing traded.
Usage: python3 scan.py families.json N_EVENTS > out.jsonl"""
import gzip, json, sys, urllib.request, datetime as dt, concurrent.futures as cf
def g(u):
    r = urllib.request.Request(u, headers={'Accept-Encoding': 'gzip', 'User-Agent': 'late-scan'})
    raw = urllib.request.urlopen(r, timeout=40).read()
    try: raw = gzip.decompress(raw)
    except OSError: pass
    return json.loads(raw)
WIN = {'15m': 900, '5m': 300, 'hourly': 3600, '1h': 3600, '4h': 14400, 'daily': 86400}   # 15m before 5m: '15m' ends with '5m'
def window(series):
    for k, v in WIN.items():
        if series.endswith(k) or ('-%s-' % k) in series or series.startswith(k): return v
    return 86400
def trades(cond):
    """Data API v2 /v2/trades?condition= (v1 retired), cursor pages; condition asserted on every row."""
    out, cur = [], None
    for _ in range(20):
        d = g('https://data-api.polymarket.com/v2/trades?condition=%s&limit=500' % cond + ('&next_cursor=' + cur if cur else ''))
        for x in d.get('data', []):
            assert x['condition_id'] == cond
            out.append(dict(asset=x['token_id'], side=x['side'], price=x['price'], size=x['size'], timestamp=x['timestamp']))
        pg = d.get('pagination') or {}
        cur = pg.get('next_cursor')
        if not pg.get('has_more') or not cur: break
    return out
def replay(e, lead):
    ms = e.get('markets') or []
    if len(ms) != 1: return None
    m = ms[0]
    try:
        toks, px = json.loads(m['clobTokenIds']), [float(x) for x in json.loads(m['outcomePrices'])]
    except Exception: return None
    if sorted(px) != [0.0, 1.0]: return None
    end = dt.datetime.fromisoformat((m.get('endDate') or e['endDate']).replace('Z', '+00:00')).timestamp()
    t = end - lead
    tr = sorted(trades(m['conditionId']), key=lambda x: x['timestamp'])
    last = {}
    for x in tr:
        if x['timestamp'] <= t and t - x['timestamp'] <= 43200: last[x['asset']] = float(x['price'])
    if not last: return dict(skip='no print before t')
    lt = max(last, key=last.get)
    if last[lt] >= 0.90: return dict(skip='leader >= 0.90')
    buys = [x for x in tr if x['asset'] == lt and x['side'] == 'BUY' and t <= x['timestamp'] < end]
    if not buys: return dict(skip='no BUY print in window')
    p0 = float(buys[0]['price'])
    if p0 > 0.85: return dict(skip='fill > 0.85')
    depth = sum(float(x['price']) * float(x['size']) for x in buys if float(x['price']) <= p0 + 0.02)
    usd = min(200.0, depth); sh = usd / p0; won = px[toks.index(lt)] == 1.0
    pnl = sh * ((1.0 if won else 0.0) - p0) - sh * 0.01 * p0 * (1 - p0)
    return dict(p=p0, usd=round(usd, 2), depth=round(depth, 2), won=won, pnl=round(pnl, 2))
def family(series, n):
    lead = window(series) / 3 if window(series) < 86400 else 3600
    evs = g('https://gamma-api.polymarket.com/events?series_slug=%s&closed=true&limit=%d&order=endDate&ascending=false' % (series, n))
    res = []
    with cf.ThreadPoolExecutor(8) as ex:
        for r in ex.map(lambda e: (e, replay(e, lead)), evs):
            if r[1] is not None: res.append(r)
    if not res: return dict(series=series, events=0)
    ends = [dt.datetime.fromisoformat(e['endDate'].replace('Z', '+00:00')).timestamp() for e, _ in res]
    span = (max(ends) - min(ends) + window(series)) / 86400   # days covered by the sampled events
    bets = [r for _, r in res if 'pnl' in r]
    pnl = sum(b['pnl'] for b in bets)
    return dict(series=series, lead_s=lead, events=len(res), span_days=round(span, 2), events_per_day=round(len(res) / span, 1), bets=len(bets),
                won=sum(b['won'] for b in bets), stake=round(sum(b['usd'] for b in bets), 2), pnl=round(pnl, 2), pnl_per_day=round(pnl / span, 2),
                median_depth=sorted(b['depth'] for b in bets)[len(bets) // 2] if bets else 0,
                skips={k: sum(1 for _, r in res if r.get('skip') == k) for k in ('no print before t', 'leader >= 0.90', 'no BUY print in window', 'fill > 0.85')})
if __name__ == '__main__':
    fams = json.load(open(sys.argv[1])); n = int(sys.argv[2])
    for s in fams:
        try: print(json.dumps(family(s, n)), flush=True)
        except Exception as ex: print(json.dumps(dict(series=s, error=repr(ex)[:200])), flush=True)
