import json, os, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(__file__))
import pk_final_poller as p

def sb(state, completed, score="1,0", period=2):
    return json.dumps({"events": [{"id": "7", "shortName": "A @ B", "competitions": [{"competitors": [{"score": score.split(",")[0]}, {"score": score.split(",")[1]}]}],
        "status": {"period": period, "displayClock": "90'", "type": {"state": state, "completed": completed, "detail": "x"}}}]})

class T(unittest.TestCase):
    def test_final_transition(self):
        a, b = p.espn_state(sb("in", False)), p.espn_state(sb("post", True))
        tr = p.transitions(a, b); self.assertEqual(len(tr), 1); self.assertEqual(tr[0][2]["state"], "post")
    def test_clock_only_is_not_transition(self):
        a = p.espn_state(sb("in", False)); b = p.espn_state(sb("in", False)); b["7"]["clock"] = "91'"
        self.assertEqual(p.transitions(a, b), [])
    def test_score_change(self):
        self.assertEqual(len(p.transitions(p.espn_state(sb("in", False)), p.espn_state(sb("in", False, "2,0")))), 1)
    def test_first_poll_no_transition(self):
        self.assertEqual(p.transitions(None, p.espn_state(sb("pre", False))), [])
    def test_bad_json(self):
        self.assertIsNone(p.espn_state("<html>"))
    def test_utc(self):
        self.assertEqual(p.parse_utc("2026-12-29T18:45:00Z"), 1798569900.0)
if __name__ == "__main__": unittest.main()
