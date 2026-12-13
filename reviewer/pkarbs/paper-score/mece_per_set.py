"""Per-set view of the settle.py MECE scoring (same rules as settle.py 9dd1456e23; imports its functions, changes nothing in it).
Usage: python3 -I mece_per_set.py settle.py_dir out.json fills.csv[,fills2.csv...]
Prints per-set P&L (set = (file, strategy_id)), by UTC day of first fill, plus a bootstrap 95% CI of the mean per set (seed 7, 5000 draws).
Every number printed is from the CSVs given; cite run, file, commit and inputs when relaying."""
import sys, os, csv, gzip, json, random
sys.path.insert(0, sys.argv[1])
import settle as S
def main(files, out):
    rows = []
    for p in files.split(','):
        op = gzip.open if p.endswith('.gz') else open
        rows += [dict(r, _file=os.path.basename(p)) for r in csv.DictReader(op(p, 'rt'))]
    cache, per = {}, {}
    for r in rows:
        q = float(r.get('filled_qty') or 0)
        if q <= 0: continue
        cond, tok = r['instrument_id'].split('.')[0].split('-')
        if cond not in cache: cache[cond] = S.gamma_market(cond)
        v = S.settle_value(cache[cond], tok); px, c = float(r['avg_px']), S.comm(r.get('commissions'))
        if r.get('side') == 'SELL': q = -q
        per.setdefault((r['_file'], r['strategy_id']), []).append((q, px, c, v, r['ts_init'][:10]))
    sets = []
    for (f, sid), fl in per.items():
        if sid.split('-')[0] != 'MECE': continue
        if any(x[3] is None for x in fl): continue
        p = sum(q * (v - px) - c for q, px, c, v, _ in fl)
        sets.append(dict(file=f, sid=sid, day=min(x[4] for x in fl), pnl=round(p, 4), cost=round(sum(q * px for q, px, _, _, _ in fl if q > 0), 2), legs=len(fl)))
    pn = [s['pnl'] for s in sets]; n = len(pn); rnd = random.Random(7)
    means = sorted(sum(rnd.choice(pn) for _ in range(n)) / n for _ in range(5000)) if n else []
    summ = dict(n=n, total=round(sum(pn), 2), mean=round(sum(pn) / n, 3) if n else None, wins=sum(x > 0 for x in pn),
                ci95_mean=[round(means[125], 3), round(means[4875], 3)] if n else None,
                best=max(pn) if n else None, worst=min(pn) if n else None, total_ex_best=round(sum(pn) - max(pn), 2) if n else None)
    json.dump(dict(summary=summ, sets=sets), open(out, 'w'), indent=1); print(json.dumps(summ))
if __name__ == '__main__': main(sys.argv[3], sys.argv[2])
