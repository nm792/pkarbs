"""MECE paper re-score: split every MECE set (a 'fire') pre-game vs in-play, with SELL fills handled as sells (settle.py rule), and test candidate fixes offline.
Usage: python3 mece_rescore.py --fills f1.csv[,f2.csv] [--decisions d1.jsonl[,d2]] [--universe universe.json[,..]] [--books 'dir/books-*.jsonl.gz'] [--k 1,2,3] [--age 0,5,30]
  fills.csv      Nautilus order fills reports, ONE file per run (current + fills-prev-*.csv; never two hourly copies of the same run: that double counts).
  decisions.jsonl MECE fire rows (strategy, t, shares, asks) from the same run; universe.json gives each set's NO token ids in leg order (strategy MECE-%03d = index).
  --books        recorder files (recv_ms, asset, asks/bids) of the same run. Needed only for variant C.
Per fire: legs filled, balanced (all legs same filled qty), shares sold at flatten, settled P&L (every leg token settled, else OPEN), start time from gamma
(market gameStartTime, else event startTime; none = UNKNOWN, reported separately, never folded into pre-game). In-play = first BUY fill at or after start.
Variants (each is a FILTER on realised fires; a filter can only drop fires, so it cannot invent P&L):
  A  no in-play buys                : keep PREGAME fires.
  B  all-legs-equal (HINDSIGHT)     : keep fires whose legs ended with equal fills. Upper bound only, uses the outcome; not a tradable rule.
  C  depth rule (needs books)       : keep a fire only if, at decision time, every leg's own ask depth at or below its limit >= k x shares and each leg's book has
                                      not changed for >= age seconds. Uses only information at decision time.
Output: JSON lines (fires, buckets, variants). Fees: Nautilus commissions. Gaps: fires with a leg token that has no fill row cannot be seen from fills alone; with
--decisions the leg count is known and a fire with fewer filled legs than decided is flagged zero_fill_legs."""
import argparse, csv, glob, gzip, json, re, sys, bisect, datetime as dt
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
import settle as S

GAP_S = 30.0


def _ts(r):
    for k in ('ts_last', 'ts_init', 'ts_event', 'ts_accepted'):
        v = r.get(k)
        if v not in (None, ''):
            try:
                x = float(v); return x / 1e9 if x > 1e15 else x / 1e3 if x > 1e11 else x
            except ValueError:
                return dt.datetime.fromisoformat(v.replace('Z', '+00:00')).timestamp()
    return None


def load_fills(paths):
    out = []
    for p in paths:
        op = gzip.open if p.endswith('.gz') else open
        for r in csv.DictReader(op(p, 'rt')):
            q = float(r.get('filled_qty') or 0)
            if q <= 0 or not (r.get('strategy_id') or '').startswith('MECE'):
                continue
            cond, tok = r['instrument_id'].split('.')[0].split('-')
            out.append(dict(file=p, sid=r['strategy_id'], cond=cond, tok=tok, q=q, px=float(r['avg_px']), c=S.comm(r.get('commissions')),
                            sell=r.get('side') == 'SELL', ts=_ts(r)))
    return out


def make_fires(fills):
    """Group BUY fills of one (file, strategy) into fires (gap > GAP_S starts a new one); each SELL joins the latest fire that began before it."""
    by = {}
    for f in fills:
        by.setdefault((f['file'], f['sid']), []).append(f)
    fires = []
    for (fl, sid), rows in by.items():
        rows.sort(key=lambda r: (r['ts'] if r['ts'] is not None else 0, r['sell']))
        cur = []
        for r in rows:
            if not r['sell']:
                if not cur or r['ts'] - cur[-1]['t1'] > GAP_S:
                    cur.append(dict(file=fl, sid=sid, buys=[], sells=[], t0=r['ts'], t1=r['ts']))
                cur[-1]['buys'].append(r); cur[-1]['t1'] = r['ts']
            elif cur:
                cur[-1]['sells'].append(r)
            else:
                cur.append(dict(file=fl, sid=sid, buys=[], sells=[r], t0=r['ts'], t1=r['ts'], orphan_sell=True))
        fires += cur
    return fires


def start_time(m):
    if not m:
        return None
    for v in (m.get('gameStartTime'), ((m.get('events') or [{}])[0]).get('startTime')):
        if v:
            try:
                return dt.datetime.fromisoformat(v.replace('Z', '+00:00').replace(' ', 'T', 1) if 'T' not in v else v.replace('Z', '+00:00')).timestamp()
            except ValueError:
                pass
    return None


def score(fires, gamma=S.gamma_market):
    cache = {}
    def gm(c):
        if c not in cache:
            cache[c] = gamma(c)
        return cache[c]
    for f in fires:
        legs = {}
        for r in f['buys']:
            legs.setdefault((r['cond'], r['tok']), 0.0); legs[(r['cond'], r['tok'])] += r['q']
        f['legs'] = len(legs); q = list(legs.values())
        f['balanced'] = bool(q) and max(q) - min(q) < 1e-6
        f['sets'] = min(q) if q else 0.0
        f['sold'] = sum(r['q'] for r in f['sells'])
        f['cost'] = sum(r['q'] * r['px'] for r in f['buys'])
        vals, pnl, open_ = [], 0.0, False
        for r in f['buys'] + f['sells']:
            v = S.settle_value(gm(r['cond']), r['tok'])
            if v is None:
                open_ = True; break
            q_ = -r['q'] if r['sell'] else r['q']
            pnl += q_ * (v - r['px']) - r['c']
        f['open'] = open_; f['pnl'] = None if open_ else pnl
        st = [start_time(gm(c)) for c, _ in legs]
        st = [x for x in st if x]
        f['start'] = min(st) if st else None
        f['phase'] = 'UNKNOWN' if f['start'] is None or f['t0'] is None else ('INPLAY' if f['t0'] >= f['start'] else 'PREGAME')
    return fires


def load_books(pattern):
    """-> {asset: ([recv_s...], [row...])} sorted by time."""
    d = {}
    for p in sorted(glob.glob(pattern)):
        for line in gzip.open(p, 'rt'):
            j = json.loads(line)
            d.setdefault(j['asset'], []).append((j['recv_ms'] / 1000.0, j))
    out = {}
    for a, rows in d.items():
        rows.sort(key=lambda x: x[0]); out[a] = ([x[0] for x in rows], [x[1] for x in rows])
    return out


def depth_at(books, asset, t, limit):
    """-> (shares offered at or below limit in the last book at or before t, seconds since that book changed) or None."""
    if asset not in books:
        return None
    ts, rows = books[asset]
    i = bisect.bisect_right(ts, t) - 1
    if i < 0:
        return None
    return sum(a['size'] for a in rows[i]['asks'] if a['price'] <= limit + 1e-9), t - ts[i]


def attach_decisions(fires, decisions, universe, books):
    """Link each fire to its decision row (same strategy, latest decision at or before the first fill, within 5 s) and apply the depth statistics."""
    dec = {}
    for dpath in decisions:
        for line in open(dpath):
            j = json.loads(line)
            if j.get('strategy', '').startswith('MECE') and 'asks' in j and j.get('action') != 'flatten':
                dec.setdefault((dpath, j['strategy']), []).append(j)
    for f in fires:
        f['dec'] = None
        for (dp, sid), rows in dec.items():
            if sid != f['sid']:
                continue
            c = [r for r in rows if r['t'] <= f['t0'] + 0.5 and f['t0'] - r['t'] <= 5.0]
            if c:
                f['dec'] = max(c, key=lambda r: r['t']); break
        if f['dec']:
            f['zero_fill_legs'] = max(0, f['dec']['legs'] - f['legs'])
            if universe and books is not None:
                idx = int(f['sid'].split('-')[1]); legs = universe[idx]['legs']
                f['depth'] = []
                for l, lim in zip(legs, f['dec']['asks']):
                    f['depth'].append(depth_at(books, l['no_id'].split('-')[1].split('.')[0], f['dec']['t'], lim))
    return fires


def agg(fs):
    sc = [f for f in fs if not f['open']]
    return dict(fires=len(fs), settled=len(sc), open=len(fs) - len(sc), pnl=round(sum(f['pnl'] for f in sc), 2), balanced=sum(f['balanced'] for f in fs),
                pnl_balanced=round(sum(f['pnl'] for f in sc if f['balanced']), 2), pnl_unbalanced=round(sum(f['pnl'] for f in sc if not f['balanced']), 2),
                wins=sum(f['pnl'] > 0 for f in sc))


def variants(fires, ks=(1, 2, 3), ages=(0, 5, 30)):
    out = {'ALL': agg(fires)}
    for ph in ('PREGAME', 'INPLAY', 'UNKNOWN'):
        out['phase_' + ph] = agg([f for f in fires if f['phase'] == ph])
    out['A_no_inplay_buys'] = agg([f for f in fires if f['phase'] == 'PREGAME'])
    out['B_all_legs_equal_HINDSIGHT'] = agg([f for f in fires if f['balanced']])
    have = [f for f in fires if f.get('depth') and all(d is not None for d in f['depth'])]
    if have:
        for k in ks:
            for a in ages:
                keep = [f for f in have if all(d[0] >= k * f['dec']['shares'] and d[1] >= a for d in f['depth'])]
                out['C_k%g_age%g' % (k, a)] = dict(agg(keep), considered=len(have))
    return out


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--fills', required=True); ap.add_argument('--decisions', default=''); ap.add_argument('--universe', default=''); ap.add_argument('--books', default='')
    ap.add_argument('--k', default='1,2,3'); ap.add_argument('--age', default='0,5,30'); ap.add_argument('--detail', action='store_true')
    a = ap.parse_args(argv)
    fires = score(make_fires(load_fills(a.fills.split(','))))
    books = load_books(a.books) if a.books else None
    uni = None
    if a.universe:
        uni = json.load(open(a.universe.split(',')[0])).get('mece')
    if a.decisions:
        attach_decisions(fires, a.decisions.split(','), uni, books)
    res = variants(fires, [float(x) for x in a.k.split(',')], [float(x) for x in a.age.split(',')])
    if a.detail:
        for f in fires:
            print(json.dumps(dict(sid=f['sid'], file=f['file'], t0=f['t0'], phase=f['phase'], legs=f['legs'], sets=f['sets'], balanced=f['balanced'], sold=f['sold'],
                                  zero_fill_legs=f.get('zero_fill_legs'), pnl=f['pnl'], open=f['open'])))
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
