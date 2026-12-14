import unittest, json
import build_release_calendar as B
class T(unittest.TestCase):
    def test_exact(self): self.assertEqual(B.r_exact('2026-12-23T13:30:00Z')[0], '2026-12-23T13:30:00Z')
    def test_placeholder_not_guessed(self):
        for h in ('04:59', '23:59', '00:00', '11:59'): self.assertIsNone(B.r_exact('2026-12-23T%s:00Z' % h)[0])
    def test_missing(self): self.assertIsNone(B.r_exact(None)[0])
    def test_row_tokens(self):
        e = dict(id='1', slug='s', endDate='2026-12-23T13:30:00Z', markets=[dict(conditionId='c', question='q', clobTokenIds=json.dumps(['a', 'b']))])
        r = B.row(e, {'macro'}); self.assertEqual(r['markets'][0]['tokens'], ['a', 'b']); self.assertEqual(r['family'], 'macro')
if __name__ == '__main__': unittest.main()
