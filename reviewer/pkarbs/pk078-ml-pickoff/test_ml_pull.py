#!/usr/bin/env python3 -I
"""Tests for ml_pull.py with a fake client (no network). Checks the window guard, the row budget, the file format the scorer reads, and that errors are recorded."""
import sys, os, csv, json, gzip, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ml_pull as p, ml_pickoff as s
n = 0
def ok(c, msg):
    global n
    assert c, msg; n += 1

row = dict(event='e', condition_id='0xa', release_iso='2026-12-15T13:30:00Z', window_start='2026-12-15T13:20:00Z', window_end='2026-12-15T13:40:00Z')
ok(p.window_ok(row), 'good window')
ok(not p.window_ok(dict(row, release_iso='')), 'no release time, no pull')
ok(not p.window_ok(dict(row, window_end='2026-12-15T13:25:00Z')), 'release outside the window is refused')
ok(not p.window_ok(dict(row, window_start='2026-12-15T01:00:00Z')), 'window over 2 hours is refused')
R = p.ms(row['release_iso'])

class L(list):
    def to_list(self): return self
class Mk:
    def list(self, **kw):
        if 'condition_id' in kw: raise ValueError('unknown filter')
        return L([{'id': 'ml-' + kw['platform_market_id']}] if kw['platform_market_id'] != '0xmissing' else [])
    def get(self, c): raise KeyError('404 not found')
class Ob:
    def get(self, mid, at, depth, nearest): return {'as_of': at - 5, 'bids': [], 'asks': [{'price': 0.3, 'size': 1000}]}
    def history(self, mid, after, before, include_trades):
        if mid == 'ml-0xboom': raise RuntimeError('403 HISTORY_WINDOW_EXCEEDED')
        return [{'type': 'delta', 't': R + 600, 'side': 'SELL', 'price': 0.3, 'size': 0}, {'type': 'trade', 't': R + 600, 'price': 0.3, 'size': 1000, 'side': 'BUY'},
                {'type': 'delta', 't': R + 5000, 'side': 'SELL', 'price': 0.99, 'size': 5}]
class C: markets = Mk(); orderbook = Ob()

out = tempfile.mkdtemp()
rows = [row, dict(row, condition_id='0xmissing'), dict(row, condition_id='0xboom'), dict(row, condition_id='0xnor', release_iso='', window_start='', window_end=''), dict(row, condition_id='0xc'), dict(row, condition_id='0xb')]
p.pull(C(), rows, out, max_rows=5)
man = {r['condition_id']: r for r in csv.DictReader(open(os.path.join(out, 'MANIFEST.csv')))}
ok(man['0xa']['status'] == 'OK' and man['0xa']['rows'] == '3', 'first market pulled, 3 rows')
ok(man['0xmissing']['status'].startswith('NOT FOUND') and '404' in man['0xmissing']['status'], 'missing market keeps the exact errors')
ok('HISTORY_WINDOW_EXCEEDED' in man['0xboom']['status'], 'API error text kept in the manifest')
ok(man['0xnor']['status'].startswith('SKIPPED: no verified'), 'row without release time skipped')
ok(man['0xb']['status'] == 'SKIPPED: row budget reached', 'row budget stops the pull')
errs = [json.loads(l) for l in open(os.path.join(out, 'errors.jsonl'))]
ok(len(errs) == 2 and errs[1]['after'] == R - 600000, 'errors.jsonl records the call arguments')
ev = s.load_events(os.path.join(out, man['0xa']['path']))
r = s.score_market(ev, R, 'Yes')
ok(r['result'] == 'SCORED' and r['stale_gone_ms'] == 600 and abs(r['lat']['500']['cost_200'] - 200) < 1e-9 and r['lat']['1000']['cost_200'] == 0, 'pulled file scores in ml_pickoff: stale to +600 ms')
print('ok', n, 'checks')
