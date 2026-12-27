import os, json, gzip, tempfile, unittest, datetime as dt
import count_recorded_releases as C
R = '2026-12-16T13:30:00Z'; RMS = C._ms(R)
def mk(root, name, markets=3, rows_from=-1800, rows_to=1800, step=10, pre_tokens=True):
    d = os.path.join(root, name); os.makedirs(d)
    toks = []
    with open(os.path.join(d, 'markets.jsonl'), 'w') as f:
        for i in range(markets):
            t = ['y%d' % i, 'n%d' % i]; toks += t; f.write(json.dumps(dict(cond='c%d' % i, tokens=t, release=R)) + '\n')
    with gzip.open(os.path.join(d, 'books-2026121613.jsonl.gz'), 'wt') as f:
        for s in range(rows_from, rows_to, step):
            for t in toks:
                if not pre_tokens and s <= -60: continue
                f.write(json.dumps(dict(recv_ms=RMS + s * 1000, asset=t)) + '\n')
    return d
class T(unittest.TestCase):
    def test_good_counts(self):
        with tempfile.TemporaryDirectory() as r: self.assertTrue(C.check(mk(r, 'a'))['counts'])
    def test_planted_dead_recorder_late_start_fails(self):
        with tempfile.TemporaryDirectory() as r: self.assertFalse(C.check(mk(r, 'a', rows_from=-30))['counts'])
    def test_stopped_before_print_fails(self):
        with tempfile.TemporaryDirectory() as r: self.assertFalse(C.check(mk(r, 'a', rows_to=5))['counts'])
    def test_no_pre_books_fails(self):
        with tempfile.TemporaryDirectory() as r: self.assertFalse(C.check(mk(r, 'a', pre_tokens=False))['counts'])
    def test_too_few_markets_fails(self):
        with tempfile.TemporaryDirectory() as r: self.assertFalse(C.check(mk(r, 'a', markets=2))['counts'])
    def test_missing_markets_file(self):
        with tempfile.TemporaryDirectory() as r: os.makedirs(os.path.join(r, 'x')); self.assertFalse(C.check(os.path.join(r, 'x'))['counts'])
    def test_main_total(self):
        with tempfile.TemporaryDirectory() as r:
            mk(r, 'a'); mk(r, 'b', rows_from=-30)
            import io, contextlib; b = io.StringIO()
            with contextlib.redirect_stdout(b): C.main([r])
            self.assertIn('RECORDED_RELEASES 1', b.getvalue())
if __name__ == '__main__': unittest.main()
