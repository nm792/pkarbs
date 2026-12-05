import io, json, os, sys, tempfile, time, unittest.mock as um
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bls_poll as b
class R:
    def __init__(s, body): s.b = body; s.status = 200; s.headers = {'Date': 'Thu, 10 Dec 2026 13:30:00 GMT'}
    def read(s): return s.b
    def __enter__(s): return s
    def __exit__(s, *a): pass
calls = []
def fake(req, timeout):
    calls.append(json.loads(req.data)); v = '1' if len(calls) < 3 else '2'
    return R(json.dumps({'status': 'REQUEST_SUCCEEDED', 'Results': {'series': [{'seriesID': 'X', 'data': [{'year': '2026', 'period': 'M10', 'value': v}]}]}}).encode())
d = tempfile.mkdtemp(); kf = os.path.join(d, 'k'); open(kf, 'w').write('BLS_KEY=' + 'a' * 32 + '\n')
ok = 0
with um.patch('urllib.request.urlopen', fake):
    now = time.time(); s = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now + 1)); e = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now + 5))
    out = io.StringIO()
    with um.patch('sys.stdout', out): b.main(['--key-file', kf, '--series', 'X', '--start', s, '--end', e, '--out', d, '--interval', '0.5', '--max-polls', '5'])
rows = [json.loads(l) for f in os.listdir(d) if f.endswith('.jsonl') for l in open(os.path.join(d, f))]
assert len(rows) == 5, len(rows); ok += 1                                  # max-polls cap respected
assert rows[0]['changed'] is False and rows[-1]['changed'] is True; ok += 1  # change detected
assert all(c['registrationkey'] == 'a' * 32 for c in calls); ok += 1       # key sent in body
blob = open(os.path.join(d, [f for f in os.listdir(d) if f.endswith('.jsonl')][0])).read() + out.getvalue()
assert 'a' * 32 not in blob; ok += 1                                       # key never logged
print('ALL PASS %d' % ok)
