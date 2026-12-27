#!/usr/bin/env python3
"""PK-078 MarketLens pull. Read-only: downloads order-book history, places no orders, needs only MARKETLENS_API_KEY.
Runs where the key lives (Prime). Written against the marketlens SDK 1.8.15 docs; NOT run against the live API from the
PK session (its network refuses api.marketlens.trade). If a call fails, the exact call and error go to errors.jsonl:
send that file back. IT's own 19 Dec pull script gives the same file format and is an accepted substitute.

  pip install marketlens
  python3 ml_pull.py probe  archive-probes-mar-nov-2026.csv  OUT_DIR     # metadata only, costs no rows
  python3 ml_pull.py pull   pull-list-free-tier-2026-12-22.csv OUT_DIR [--max-rows 1200000]

probe: for each condition_id, look the market up and write probes.csv (found, ML id, open/close time, collection tier,
       first and last book time, or the error). Tells us whether the paid archive really holds macro and earnings markets.
pull : for each row with a window, write OUT_DIR/<event>/<condition_id>.jsonl.gz in the 19 Dec format
       (line 1 type=base = full book at window start, then snapshot / delta / trade events in order) and MANIFEST.csv.
       Rows without a window (release time unverified) are skipped and listed. Stops before --max-rows.
"""
import sys, os, csv, json, gzip, hashlib, datetime as dt


def ms(iso):
    return int(dt.datetime.fromisoformat(iso.replace('Z', '+00:00')).timestamp() * 1000)


def window_ok(row):
    """A row is pullable only with both window ends and a window of at most 2 hours that contains the release instant."""
    if not row.get('window_start') or not row.get('window_end') or not row.get('release_iso'):
        return False
    a, b, r = ms(row['window_start']), ms(row['window_end']), ms(row['release_iso'])
    return a < r < b and b - a <= 2 * 3600 * 1000


def dump(x):
    return x.model_dump() if hasattr(x, 'model_dump') else dict(x)


def find_market(client, cond):
    """Condition id -> ML market. Tries the documented filters in turn and records each failed call."""
    tried = []
    for call in (lambda: client.markets.list(platform_market_id=cond, take=1).to_list(),
                 lambda: client.markets.list(condition_id=cond, take=1).to_list(),
                 lambda: [client.markets.get(cond)]):
        try:
            got = call()
            if got:
                return got[0], tried
            tried.append('empty result')
        except Exception as e:  # noqa: BLE001  keep the exact error text for the report
            tried.append('%s: %s' % (type(e).__name__, e))
    return None, tried


def err(out, **kw):
    with open(os.path.join(out, 'errors.jsonl'), 'a') as f:
        f.write(json.dumps(kw, default=str) + '\n')


def probe(client, rows, out):
    with open(os.path.join(out, 'probes.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['category', 'month', 'condition_id', 'found', 'ml_market_id', 'ml_category', 'open_time', 'close_time', 'collection_tier',
                    'book_at_release_as_of', 'error'])
        for r in rows:
            m, tried = find_market(client, r['condition_id'])
            if not m:
                w.writerow([r['category'], r['month'], r['condition_id'], 0, '', '', '', '', '', '', ' | '.join(tried)]); continue
            m = dump(m); as_of = e = ''
            at = r.get('release_utc') or r.get('end_date_gamma')
            try:
                as_of = dump(client.orderbook.get(m['id'], at=ms(at if len(at) > 17 else at.replace('Z', ':00Z')), depth=1, nearest='before')).get('as_of', '')
            except Exception as ex:  # noqa: BLE001
                e = '%s: %s' % (type(ex).__name__, ex)
            w.writerow([r['category'], r['month'], r['condition_id'], 1, m['id'], m.get('category'), m.get('open_time'), m.get('close_time'),
                        m.get('collection_tier'), as_of, e])


def pull(client, rows, out, max_rows):
    total, man = 0, []
    for r in rows:
        if not window_ok(r):
            man.append(dict(r, ml_market_id='', rows=0, sha256='', path='', status='SKIPPED: no verified release time or window')); continue
        if total >= max_rows:
            man.append(dict(r, ml_market_id='', rows=0, sha256='', path='', status='SKIPPED: row budget reached')); continue
        m, tried = find_market(client, r['condition_id'])
        if not m:
            err(out, step='find_market', condition_id=r['condition_id'], tried=tried)
            man.append(dict(r, ml_market_id='', rows=0, sha256='', path='', status='NOT FOUND in ML: ' + ' | '.join(tried))); continue
        mid = dump(m)['id']; a, b = ms(r['window_start']), ms(r['window_end'])
        try:
            base = dump(client.orderbook.get(mid, at=a, depth=100, nearest='before'))
            lines = [json.dumps({'type': 'base', 'book': base, 'market_id': mid, 'condition_id': r['condition_id']}, default=str)]
            for e in client.orderbook.history(mid, after=a, before=b, include_trades=True):
                lines.append(json.dumps(dump(e), default=str))
        except Exception as ex:  # noqa: BLE001
            err(out, step='orderbook', condition_id=r['condition_id'], ml_market_id=mid, after=a, before=b, error='%s: %s' % (type(ex).__name__, ex))
            man.append(dict(r, ml_market_id=mid, rows=0, sha256='', path='', status='ERROR %s: %s' % (type(ex).__name__, ex))); continue
        d = os.path.join(out, r['event']); os.makedirs(d, exist_ok=True)
        p = os.path.join(d, r['condition_id'] + '.jsonl.gz')
        with gzip.open(p, 'wt') as f:
            f.write('\n'.join(lines) + '\n')
        total += len(lines) - 1
        man.append(dict(r, ml_market_id=mid, rows=len(lines) - 1, sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest(),
                        path=os.path.relpath(p, out), status='OK'))
    with open(os.path.join(out, 'MANIFEST.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(man[0])); w.writeheader(); w.writerows(man)
    print('rows pulled', total, 'markets ok', sum(1 for x in man if x['status'] == 'OK'), 'of', len(man))


def main():
    mode, lst, out = sys.argv[1], sys.argv[2], sys.argv[3]
    max_rows = int(sys.argv[sys.argv.index('--max-rows') + 1]) if '--max-rows' in sys.argv else 1_200_000
    os.makedirs(out, exist_ok=True)
    rows = list(csv.DictReader(open(lst)))
    from marketlens import MarketLens
    client = MarketLens()
    (probe(client, rows, out) if mode == 'probe' else pull(client, rows, out, max_rows))


if __name__ == '__main__':
    main()
