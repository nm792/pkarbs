import os, subprocess, tempfile, unittest, json
import watch_digest as w

HDR = "| ID | UTC | status | ref | summary |\n|---|---|---|---|---|\n"
def mk(files):
    d = tempfile.mkdtemp()
    for p, c in files.items():
        os.makedirs(os.path.dirname(os.path.join(d, p)), exist_ok=True)
        open(os.path.join(d, p), "w").write(c)
    for c in (["init", "-q", "-b", "reviewer"], ["add", "."], ["-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "x"]):
        subprocess.run(["git", "-C", d, *c], check=True, capture_output=True)
    return d
def run(d):
    st = os.path.join(d, "st.json")
    from io import StringIO; import contextlib
    b = StringIO()
    with contextlib.redirect_stdout(b):
        w.main(["--repo", d, "--state", st, "--no-fetch", "--no-push"])
    return b.getvalue()

class T(unittest.TestCase):
    def test_unacked_detected_and_ignore_list(self):
        d = mk({"reviewer/pkarbs/OUTBOX.md": HDR + "| R-001 | t | answered | x | y |\n| R-100 | t | order | x | y |\n| R-101 | t | order | x | y |\n",
                "reviewer/pkarbs/INBOX.md": HDR + "| R-101 | t | acked | x | y |\n"})
        out = run(d)
        self.assertIn("UNACKED: R-100(order)", out)
        self.assertNotIn("R-001", out); self.assertNotIn("R-101", out)

    def test_clean_state_says_none(self):  # can fail: would not say none if detection were broken
        d = mk({"reviewer/pkarbs/OUTBOX.md": HDR + "| R-100 | t | order | x | y |\n",
                "reviewer/pkarbs/INBOX.md": HDR + "| R-100 | t | acked | x | y |\n"})
        self.assertIn("UNACKED: none", run(d))

    def test_new_row_decision_and_open_orders_then_same(self):
        d = mk({"reviewer/pkarbs/OUTBOX.md": HDR + "| R-100 | t | order | x | y |\n",
                "reviewer/pkarbs/INBOX.md": HDR + "| R-100 | t | acked | x | y |\n", "reviewer/OPEN-ORDERS.md": "a"})
        self.assertTrue(run(d).startswith("CHANGED"))
        self.assertTrue(run(d).startswith("same"))
        open(os.path.join(d, "reviewer/pkarbs/OUTBOX.md"), "a").write("| R-102 | t | order | x | y |\n")
        open(os.path.join(d, "reviewer/DECISION-2026-12-10-x.md"), "w").write("go")
        open(os.path.join(d, "reviewer/OPEN-ORDERS.md"), "w").write("b")
        out = run(d)
        self.assertTrue(out.startswith("CHANGED"))
        self.assertIn("OUTBOX new/changed: R-102", out)
        self.assertIn("DECISION new/changed: reviewer/DECISION-2026-12-10-x.md", out)
        self.assertIn("OPEN-ORDERS: CHANGED", out)
        self.assertTrue(os.path.exists(os.path.join(d, "it/WATCH-DIGEST.md")))

    def test_changed_row_text_flags(self):
        d = mk({"reviewer/pkarbs/OUTBOX.md": HDR + "| R-100 | t | order | x | y |\n", "reviewer/pkarbs/INBOX.md": HDR + "| R-100 | t | acked | x | y |\n"})
        run(d)
        open(os.path.join(d, "reviewer/pkarbs/OUTBOX.md"), "a").write("| R-100 | t2 | REPEAT | x | y |\n")
        self.assertIn("OUTBOX new/changed: R-100", run(d))

if __name__ == "__main__":
    unittest.main()
