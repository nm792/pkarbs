"""How often does every leg of a MECE fire fill at the shown ask? Replays recorded own-book files (books-*.jsonl.gz written by mm_live.Recorder) for the sets in
universe.json. At each profitable moment (parent rule M.mece_fire edge test; one per set per 60 s) it sizes the fire, then looks up each leg's own NO book HOLD_MS
later (the latest recorded record at or before t + hold) and asks how many shares each leg would fill at its limit (= the ask shown at t).
Usage: python3 mm_fill_rate.py LOGDIR [--hold-ms 250] [--margins 1,1.5,2,3] ; prints one row per (margin, order type).
INPUTS ARE NOT IN THIS REPO: needs a paper logdir (universe.json + books-*.jsonl.gz) from the box. Without it nothing is measured."""
import argparse, bisect, glob, gzip, json, os, sys
import mm_core as M
import mm_matched as X


def load_books(logdir):
    """-> {asset: ([recv_ms...], [(asks, bids)...])} sorted by time."""
    raw = {}
    for f in sorted(glob.glob(os.path.join(logdir, 'books-*.jsonl.gz'))):
        with gzip.open(f, 'rt') as g:
            for ln in g:
                r = json.loads(ln)
                raw.setdefault(r['asset'], []).append((r['recv_ms'], [(a['price'], a['size']) for a in r['asks']], [(b['price'], b['size']) for b in r['bids']]))
    out = {}
    for a, rows in raw.items():
        rows.sort(key=lambda x: x[0])
        out[a] = ([x[0] for x in rows], [(x[1], x[2]) for x in rows])
    return out


def book_at(books, asset, t_ms):
    """Latest recorded asks at or before t_ms, or None."""
    ts, bk = books.get(asset, ([], []))
    i = bisect.bisect_right(ts, t_ms) - 1
    return bk[i][0] if i >= 0 else None


def depth_at(asks, limit):
    return sum(z for p, z in asks if p <= limit + 1e-9)


def replay(sets, books, hold_ms=250, margins=(1.0, 1.5, 2.0, 3.0), cooldown_ms=60_000, cap=M.MECE_CAP):
    """-> list of dict rows, one per (margin, order_type): fires, balanced, short, zero, balanced_share, expected set edge $ (edge per set x complete sets)."""
    events = []
    for st in sets:
        toks = [l['no_id'].split('-')[1].split('.')[0] for l in st['legs']]
        fee = [float(l.get('fee') or 0) for l in st['legs']]
        times = sorted({t for tk in toks for t in books.get(tk, ([], []))[0]})
        last = -1e18
        for t in times:
            if t - last < cooldown_ms:
                continue
            asks = [book_at(books, tk, t) for tk in toks]
            if any(not a for a in asks):
                continue
            legs = [(a[0][0], a[0][1], r) for a, r in zip(asks, fee)]
            if M.mece_fire(legs, cap) is None:
                continue
            last = t
            events.append((st['slug'], t, toks, fee, legs))
    rows = []
    for margin in margins:
        for ot in ('IOC', 'FOK'):
            n = bal = sho = zer = 0; edge_tot = 0.0
            for slug, t, toks, fee, legs in events:
                f = X.matched_fire(legs, cap, margin)
                if f is None:
                    continue
                sh, cost, edge = f
                filled = []
                for tk, (lim, _, _) in zip(toks, legs):
                    a = book_at(books, tk, t + hold_ms)
                    filled.append(X.leg_fill(ot, sh, depth_at(a or [], lim)))
                n += 1
                c = X.classify(filled, sh)
                bal += c == 'balanced'; sho += c == 'short'; zer += c == 'zero'
                edge_tot += min(filled) * edge
            rows.append(dict(margin=margin, order=ot, fires=n, balanced=bal, short=sho, zero=zer, balanced_share=round(bal / n, 4) if n else None, edge_usd=round(edge_tot, 2)))
    return rows


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('logdir'); ap.add_argument('--hold-ms', type=int, default=250); ap.add_argument('--margins', default='1,1.5,2,3')
    a = ap.parse_args()
    u = json.load(open(os.path.join(a.logdir, 'universe.json')))
    for r in replay(u['mece'], load_books(a.logdir), a.hold_ms, tuple(float(x) for x in a.margins.split(','))):
        print(json.dumps(r))
