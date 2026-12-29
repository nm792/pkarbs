import sys, unittest
sys.path.insert(0, '/tmp/w/kpi')
import kpi_ladder as k
R = 1_000_000
def ser(asks_pre, asks_post, t_post=R + 50):
    return [(R - 5000, [(0.1, 10)], asks_pre), (t_post, [(0.1, 10)], asks_post), (R + 5000, [(0.1, 10)], asks_post)]
class T(unittest.TestCase):
    def test_walk_fee(self):
        c, sh, f = k.walk([(0.5, 100)], 25)
        self.assertAlmostEqual(c, 25); self.assertAlmostEqual(sh, 50); self.assertAlmostEqual(f, 0.05 * .25 * 50)
    def test_no_lookahead_entry_uses_book_at_R_plus_L(self):
        s = {'Yes': ser([(0.3, 100)], [(0.97, 100)], t_post=R + 50)}   # stale ask gone by R+50: nothing to buy at R+100
        r = k.score_market(s, R, 'Yes')
        self.assertEqual(r['fills'][(100, 200)]['shares'], 0)
        s = {'Yes': ser([(0.3, 100)], [(0.3, 100)])}
        r = k.score_market(s, R, 'Yes'); self.assertGreater(r['fills'][(100, 200)]['pnl'], 0)
    def test_depth_cap_recorded_only(self):
        s = {'Yes': ser([(0.3, 40)], [(0.3, 40)])}
        f = k.score_market(s, R, 'Yes')['fills'][(100, 200)]
        self.assertAlmostEqual(f['shares'], 40)  # only 40 recorded, $12 spent not $200
    def test_skip_rules(self):
        s = {'Yes': ser([(0.3, 10)], [(0.3, 10)])}
        self.assertTrue(k.score_market(s, R, 'Yes')['fills'][(100, 25)]['skipped'])
        s = {'Yes': ser([(0.3, 100)], [(0.3, 100)])}
        self.assertTrue(k.score_market(s, R, 'Yes', confirmed=False)['fills'][(100, 25)]['skipped'])
    def test_no_token_priced_from_own_book(self):
        s = {'Yes': ser([(0.9, 100)], [(0.9, 100)]), 'No': ser([(0.2, 100)], [(0.2, 100)])}
        y = k.score_market(s, R, 'Yes')['fills'][(100, 25)]; n = k.score_market(s, R, 'No')['fills'][(100, 25)]
        self.assertAlmostEqual(n['shares'], 100)  # own No ask 0.2 x 100 = $20 < cap, depth-limited; self.assertAlmostEqual(y['shares'], 25 / 0.9)
        self.assertEqual(k.score_market({'Yes': s['Yes']}, R, 'No')['result'], 'NO No TOKEN BOOK')
    def test_ladder_event_sum_and_event_cap(self):
        mk = [('b%d' % i, {'Yes': ser([(0.5, 100)], [(0.5, 100)]), 'No': ser([(0.5, 100)], [(0.5, 100)])}, 'Yes' if i == 0 else 'No') for i in range(3)]
        e = k.score_event('x', R, 's', mk)
        self.assertEqual(e['total'][(100, 100)]['fills'], 3)
        e2 = k.score_event('x', R, 's', mk, event_cap=150)
        self.assertAlmostEqual(e2['total'][(100, 100)]['cost'], 150)
    def test_not_covered(self):
        s = {'Yes': [(R + 10, [], [(0.3, 100)])]}
        self.assertTrue(k.score_market(s, R, 'Yes')['result'].startswith('NOT COVERED'))
    def test_risk(self):
        def mk(i):
            d = i * 86400000
            return [('a', {'Yes': [(t + d, b, a) for t, b, a in ser([(0.5, 100)], [(0.5, 100)])]}, 'Yes')]
        evs = [k.score_event('e%d' % i, R + i * 86400000, 's', mk(i)) for i in range(2)]
        r = k.risk(evs, 100, 25, lambda t: t // 86400000)
        self.assertEqual(r['n'], 2); self.assertEqual(r['days_pos'], 2); self.assertEqual(r['max_dd'], 0)
unittest.main(argv=['x'], verbosity=1)
