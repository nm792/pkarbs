"""Settle Nautilus paper fills at each token's own resolution. Input: a Nautilus order fills report CSV (generate_order_fills_report).
Per fill: P&L = filled_qty x (settle - avg_px) - commissions, where settle = the token's own final outcomePrice from gamma once the market is
closed (1 or 0), else the fill is OPEN and not scored. Fills, prices and commissions are Nautilus's; only the settlement value is read here.
Usage: python3 settle.py fills.csv[,fills2.csv...] [label] -> one JSON line per strategy family (MENTIONS, MECE, LATE): fills, settled, open, cost, fees, pnl, pnl_per_settled, wins."""
import csv, gzip, json, re, sys, urllib.request
def gamma_market(cond):
    req = urllib.request.Request('https://gamma-api.polymarket.com/markets?condition_ids=' + cond, headers={'Accept-Encoding': 'gzip', 'User-Agent': 'paper-score'})
    raw = urllib.request.urlopen(req, timeout=30).read()
    try: raw = gzip.decompress(raw)
    except OSError: pass
    d = json.loads(raw); return d[0] if d else None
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
        rows += list(csv.DictReader(op(p, 'rt')))
    cache, fam = {}, {}
    for r in rows:
        q = float(r.get('filled_qty') or 0)
        if q <= 0: continue
        cond, tok = r['instrument_id'].split('.')[0].split('-')
        if cond not in cache: cache[cond] = gamma_market(cond)
        v = settle_value(cache[cond], tok)
        f = fam.setdefault(r['strategy_id'].split('-')[0], dict(fills=0, settled=0, open=0, cost=0.0, fees=0.0, pnl=0.0, wins=0))
        px, c = float(r['avg_px']), comm(r.get('commissions'))
        f['fills'] += 1; f['cost'] += q * px; f['fees'] += c
        if v is None: f['open'] += 1; continue
        f['settled'] += 1; f['pnl'] += q * (v - px) - c; f['wins'] += v == 1.0
    for k, f in sorted(fam.items()):
        f['pnl_per_settled'] = f['pnl'] / f['settled'] if f['settled'] else 0.0
        print(json.dumps(dict(label=label, family=k, **{x: round(y, 2) if isinstance(y, float) else y for x, y in f.items()})))
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else '')
