#!/usr/bin/env python3 -I
"""Release-to-order-ready replay. NO orders, NO network, NO keys in the default mode.

WHY THIS CAN GIVE A USABLE ANSWER: it feeds our own recorded ms book rows (pm_event_books.js format) through the same
steps a live pickoff must do on every book update: parse the row, update the in-memory book, test the signal (winner's
own token, best ask < MAXP), build the $200 order (walk asks, tick-round, size). It times each step with perf_counter_ns
on THIS machine. It measures OUR compute time only: it does NOT measure print-to-us (BEA to our feed), recorder-to-venue
feed lag beyond recv_ms-ts, or send-to-ack. It must be run on Prime to say anything about Prime.
Signing (stage B) is an injected callable: default none; IT may pass --sign to time create_limit_order (never post_order).
"""
import argparse, gzip, glob, json, os, statistics as st, sys, time

MAXP, ORDER_USD, WINDOW_MS = 0.95, 200.0, 10_000


def load_markets(folder):
    m = {}
    for l in open(os.path.join(folder, 'markets.jsonl')):
        if l.strip():
            r = json.loads(l)
            m[r['cond']] = r
    return m


def lines(folder):
    out = []
    for f in sorted(glob.glob(os.path.join(folder, 'books-*.jsonl.gz'))):
        with gzip.open(f, 'rt') as fh:
            out += [l for l in fh if l.strip()]
    return out


def build_order(asks, token, tick, min_size, spend=ORDER_USD, maxp=MAXP):
    """Walk asks (price,size) below maxp up to `spend` USD. Returns order dict or None. Limit price = worst level touched."""
    left, sh, worst = spend, 0.0, None
    for p, s in sorted(asks):
        if p >= maxp or left <= 0:
            break
        take = min(s, left / p)
        sh += take; left -= take * p; worst = p
    if worst is None:
        return None
    px = round(round(worst / tick) * tick, 6)
    size = round(sh, 2)
    if size < min_size:
        return None
    return {'token_id': token, 'price': px, 'size': size, 'side': 'BUY', 'post_only': False}


def replay(raw_lines, markets, winners, release_ms, signer=None, window_ms=WINDOW_MS):
    """winners: {cond: 'Yes'|'No'}. Returns dict(rows=[...per trigger...], n_rows, n_signal)."""
    books, trig, n = {}, [], 0
    for ln in raw_lines:
        t0 = time.perf_counter_ns()
        r = json.loads(ln)                                   # parse
        t1 = time.perf_counter_ns()
        a = r['asset']
        books[a] = r                                         # book update
        t2 = time.perf_counter_ns()
        n += 1
        mk = markets.get(r['cond'])
        if not mk or r['ts'] < release_ms or r['ts'] > release_ms + window_ms:
            continue
        if winners.get(r['cond']) != r['outcome']:
            continue
        asks = [(float(x['price']), float(x['size'])) for x in r['asks']]
        if not asks or min(p for p, _ in asks) >= MAXP:       # signal test
            continue
        t3 = time.perf_counter_ns()
        o = build_order(asks, a, mk['tick'], mk['min_size'])  # order build
        t4 = time.perf_counter_ns()
        if o is None:
            continue
        sign_ns = 0
        if signer:
            s0 = time.perf_counter_ns(); signer(o); sign_ns = time.perf_counter_ns() - s0
        t5 = time.perf_counter_ns()
        trig.append({'cond': r['cond'], 'rel_ms': r['ts'] - release_ms, 'feed_lag_ms': r['recv_ms'] - r['ts'],
                     'parse_us': (t1 - t0) / 1e3, 'update_us': (t2 - t1) / 1e3, 'signal_us': (t3 - t2) / 1e3,
                     'build_us': (t4 - t3) / 1e3, 'sign_us': sign_ns / 1e3,
                     'ready_us': (t5 - t0) / 1e3, 'price': o['price'], 'size': o['size']})
    return {'n_rows': n, 'triggers': trig}


def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * len(v)))] if v else None


def summarize(res):
    t = res['triggers']
    f = lambda k: {'n': len(t), 'median': st.median([x[k] for x in t]) if t else None, 'p95': pct([x[k] for x in t], .95),
                   'max': max([x[k] for x in t]) if t else None}
    return {'n_rows': res['n_rows'], 'n_triggers': len(t), 'ready_us': f('ready_us'), 'parse_us': f('parse_us'),
            'build_us': f('build_us'), 'sign_us': f('sign_us'), 'feed_lag_ms': f('feed_lag_ms')}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder'); ap.add_argument('--release-ms', type=int, required=True)
    ap.add_argument('--winners', required=True, help='json {cond: "Yes"|"No"}')
    ap.add_argument('--repeat', type=int, default=20, help='replays (timing samples are pooled)')
    ap.add_argument('--out', default='-')
    a = ap.parse_args()
    mk, raw, w = load_markets(a.folder), lines(a.folder), json.load(open(a.winners))
    pooled = {'n_rows': 0, 'triggers': []}
    for _ in range(a.repeat):
        r = replay(raw, mk, w, a.release_ms); pooled['n_rows'] += r['n_rows']; pooled['triggers'] += r['triggers']
    s = summarize(pooled); s['repeat'] = a.repeat; s['host'] = os.uname().nodename
    s['distinct_triggers_per_replay'] = len(pooled['triggers']) // a.repeat
    js = json.dumps(s, indent=1)
    (sys.stdout.write(js + '\n') if a.out == '-' else open(a.out, 'w').write(js))


if __name__ == '__main__':
    main()
