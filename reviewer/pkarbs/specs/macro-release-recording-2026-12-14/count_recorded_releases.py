#!/usr/bin/env python3
"""Count recorded macro releases (gate 3). Read-only.
Usage: count_recorded_releases.py ROOT [--min-markets 3] [--min-rows 100] [--min-pre 600] [--min-post 120] [--json]
ROOT holds one dir per release, each written by it/pm_event_books.js: markets.jsonl (rows with 'release' ISO) and books-*.jsonl[.gz]
(rows with recv_ms, asset). A release COUNTS only if ALL hold (so a dead recorder cannot count):
 markets >= min-markets; both tokens of >= 90% of markets have >= 1 row at or before R-60 s; rows in [R, R+10 s] >= min-rows? no: rows in [R-pre, R+post] >= min-rows;
 last row >= R+post seconds after R; first row <= R-pre seconds before R. Prints one line per dir and a final 'RECORDED_RELEASES n' line."""
import sys, os, json, gzip, glob, argparse, datetime as dt

def _open(p):
    return gzip.open(p, 'rt') if p.endswith('.gz') else open(p)

def _ms(iso):
    return int(dt.datetime.strptime(iso, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp() * 1000)

def check(d, min_markets=3, min_rows=100, min_pre=600, min_post=120):
    mf = os.path.join(d, 'markets.jsonl')
    if not os.path.exists(mf):
        return dict(dir=d, counts=False, why='no markets.jsonl')
    mk = [json.loads(l) for l in open(mf) if l.strip()]
    if not mk:
        return dict(dir=d, counts=False, why='empty markets.jsonl')
    R = _ms(mk[0]['release'])
    toks = {t for m in mk for t in m['tokens']}
    first = {}; n = 0; lo = None; hi = None
    for f in sorted(glob.glob(os.path.join(d, 'books-*.jsonl*'))):
        with _open(f) as fh:
            for l in fh:
                try: r = json.loads(l)
                except Exception: continue
                t = r.get('recv_ms'); a = r.get('asset')
                if t is None or a not in toks: continue
                n += 1; lo = t if lo is None or t < lo else lo; hi = t if hi is None or t > hi else hi
                if t <= R - 60000 and a not in first: first[a] = t
    why = []
    if len(mk) < min_markets: why.append('markets %d < %d' % (len(mk), min_markets))
    if len(first) < 0.9 * len(toks): why.append('tokens with a pre-R book %d of %d' % (len(first), len(toks)))
    if n < min_rows: why.append('rows %d < %d' % (n, min_rows))
    if lo is None or lo > R - min_pre * 1000: why.append('first row not >= %d s before R' % min_pre)
    if hi is None or hi < R + min_post * 1000: why.append('last row not >= %d s after R' % min_post)
    return dict(dir=d, release=mk[0]['release'], markets=len(mk), tokens=len(toks), rows=n, counts=not why, why='; '.join(why))

def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('--min-markets', type=int, default=3)
    ap.add_argument('--min-rows', type=int, default=100); ap.add_argument('--min-pre', type=int, default=600); ap.add_argument('--min-post', type=int, default=120)
    ap.add_argument('--json', action='store_true'); a = ap.parse_args(argv)
    res = [check(os.path.join(a.root, x), a.min_markets, a.min_rows, a.min_pre, a.min_post) for x in sorted(os.listdir(a.root)) if os.path.isdir(os.path.join(a.root, x))]
    for r in res: print(json.dumps(r) if a.json else '%s release=%s markets=%s rows=%s counts=%s %s' % (os.path.basename(r['dir']), r.get('release'), r.get('markets'), r.get('rows'), r['counts'], r['why']))
    print('RECORDED_RELEASES %d' % sum(r['counts'] for r in res))
    return 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
