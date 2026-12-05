#!/usr/bin/env python3
"""bls_poll.py - measure when a BLS release appears on api.bls.gov v2 (read only, paper research).

Usage: bls_poll.py --key-file PATH --start 2026-12-10T13:29:55Z --end 2026-12-10T13:31:00Z \
                   --series CUSR0000SA0,CUUR0000SA0 --out DIR [--interval 1.0] [--test-call]
Each poll is one POST (all series in one request = one query against the daily limit).
Logs one JSON line per poll: send/recv UTC (ns), HTTP status, server Date header, latest period+value per series.
The key is read from the file and never printed or logged.
"""
import argparse, json, os, re, sys, time, urllib.request, datetime as dt

URL = 'https://api.bls.gov/publicAPI/v2/timeseries/data/'

def read_key(path):
    txt = open(path).read()
    m = re.search(r'([0-9a-fA-F]{32})', txt)
    if not m: sys.exit('no 32-hex key found in key file')
    return m.group(1)

def parse_t(s): return dt.datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=dt.timezone.utc).timestamp()

def poll(key, series, year):
    body = json.dumps({'seriesid': series, 'startyear': str(year - 1), 'endyear': str(year),
                       'registrationkey': key}).encode()
    req = urllib.request.Request(URL, data=body, headers={'Content-type': 'application/json', 'User-Agent': 'research-client'})
    t0 = time.time_ns()
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            raw = r.read(); status = r.status; date = r.headers.get('Date')
    except Exception as e:
        return {'send_ns': t0, 'recv_ns': time.time_ns(), 'error': type(e).__name__ + ': ' + str(e)[:200]}
    t1 = time.time_ns()
    rec = {'send_ns': t0, 'recv_ns': t1, 'status': status, 'date': date}
    try:
        j = json.loads(raw)
        rec['bls_status'] = j.get('status'); rec['msg'] = (j.get('message') or [])[:3]
        latest = {}
        for s in j.get('Results', {}).get('series', []):
            d = s.get('data') or []
            if d: latest[s['seriesID']] = [d[0]['year'], d[0]['period'], d[0]['value']]
        rec['latest'] = latest
    except Exception as e:
        rec['parse_error'] = str(e)[:200]
    return rec

def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument('--key-file', required=True); a.add_argument('--series', required=True)
    a.add_argument('--start'); a.add_argument('--end'); a.add_argument('--out', default='.')
    a.add_argument('--interval', type=float, default=1.0); a.add_argument('--max-polls', type=int, default=120)
    a.add_argument('--test-call', action='store_true')
    o = a.parse_args(argv)
    key = read_key(o.key_file); series = o.series.split(',')
    year = dt.datetime.utcnow().year
    if o.test_call:
        r = poll(key, series, year); print(json.dumps(r)); return 0 if r.get('bls_status') == 'REQUEST_SUCCEEDED' else 1
    t_start, t_end = parse_t(o.start), parse_t(o.end)
    os.makedirs(o.out, exist_ok=True)
    path = os.path.join(o.out, 'bls_poll_%s.jsonl' % o.start.replace(':', ''))
    while time.time() < t_start: time.sleep(min(0.2, t_start - time.time()))
    n, first = 0, None
    with open(path, 'a') as f:
        while time.time() < t_end and n < o.max_polls:
            tick = time.time(); r = poll(key, series, year); n += 1
            if first is None and 'latest' in r: first = r['latest']
            r['changed'] = bool(first is not None and r.get('latest') and r['latest'] != first)
            f.write(json.dumps(r) + '\n'); f.flush()
            time.sleep(max(0.0, o.interval - (time.time() - tick)))
    print('BLS POLL DONE %d polls -> %s' % (n, path)); return 0

if __name__ == '__main__': sys.exit(main())
