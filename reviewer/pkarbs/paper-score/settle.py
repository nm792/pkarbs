"""Settle Nautilus paper fills at each token's own resolution. Input: a Nautilus order fills report CSV (generate_order_fills_report).
Per fill: P&L = filled_qty x (settle - avg_px) - commissions, where settle = the token's own final outcomePrice from gamma once the market is
closed (1 or 0), else the fill is OPEN and not scored. Fills, prices and commissions are Nautilus's; only the settlement value is read here.
Usage: python3 settle.py fills.csv[,fills2.csv...] [label] -> one JSON line per strategy family (MENTIONS, MECE, LATE): fills, then settled/open TRADES (a MECE trade = one set, scored only when all its legs settled; others = one fill), settled, open, cost, fees, pnl, pnl_per_settled, wins."""
import csv, gzip, json, re, sys, urllib.request
def _get(url):
    req = urllib.request.Request(url, headers={'Accept-Encoding': 'gzip', 'User-Agent': 'paper-score'})
    raw = urllib.request.urlopen(req, timeout=30).read()
    try: raw = gzip.decompress(raw)
    except OSError: pass
    return json.loads(raw)
def gamma_market(cond):
    # gamma /markets leaves closed markets out unless closed=true is asked for, so ask both ways
    d = _get('https://gamma-api.polymarket.com/markets?condition_ids=' + cond) or _get('https://gamma-api.polymarket.com/markets?closed=true&condition_ids=' + cond)
    return d[0] if d else None
def settle_value(m, tok):
    if not m or not m.get('closed'): return None
    toks, px = json.loads(m['clobTokenIds']), [float(x) for x in json.loads(m['outcomePrices'])]
    v = px[toks.index(tok)]
    return v if v in (0.0, 1.0) else None
def comm(s):
    return sum(float(x) for x in re.findall(r'([0-9.]+) [A-Za-z]+', s or ''))
def main(path, label=''):
    rows = []
    for p in path.split(','):
        op = gzip.open if p.endswith('.gz') else open
        rows += [dict(r, _file=p) for r in csv.DictReader(op(p, 'rt'))]   # strategy ids restart per run: a set is (file, strategy_id)
    cache, fam, per = {}, {}, {}
    for r in rows:
        q = float(r.get('filled_qty') or 0)
        if q <= 0: continue
        cond, tok = r['instrument_id'].split('.')[0].split('-')
        if cond not in cache: cache[cond] = gamma_market(cond)
        v = settle_value(cache[cond], tok)
        px, c = float(r['avg_px']), comm(r.get('commissions'))
        if r.get('side') == 'SELL':
            q = -q          # 3 Dec fix: a SELL fill (MECE flatten, since 2580bcf18b) reduces the position; before this it was scored as a buy
        per.setdefault((r['_file'], r['strategy_id']), []).append((q, px, c, v))
    for sid, fl in per.items():
        k = sid[1].split('-')[0]
        f = fam.setdefault(k, dict(fills=0, settled=0, open=0, cost=0.0, fees=0.0, pnl=0.0, wins=0))
        f['fills'] += len(fl); f['cost'] += sum(q * px for q, px, _, _ in fl if q > 0); f['fees'] += sum(c for _, _, c, _ in fl)
        if k == 'MECE':
            # a MECE set is one trade (all NO legs of one event); it is scored only when every leg it bought has settled
            if any(v is None for *_, v in fl): f['open'] += 1; continue
            p = sum(q * (v - px) - c for q, px, c, v in fl); f['settled'] += 1; f['pnl'] += p; f['wins'] += p > 0
        else:
            for q, px, c, v in fl:
                if v is None: f['open'] += 1; continue
                f['settled'] += 1; f['pnl'] += q * (v - px) - c; f['wins'] += (v == 1.0) == (q > 0)
    for k, f in sorted(fam.items()):
        f['pnl_per_settled'] = f['pnl'] / f['settled'] if f['settled'] else 0.0
        print(json.dumps(dict(label=label, family=k, **{x: round(y, 2) if isinstance(y, float) else y for x, y in f.items()})))
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
