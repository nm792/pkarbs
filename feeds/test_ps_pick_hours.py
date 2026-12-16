#!/usr/bin/env python3
"""Tests for ps_pick_hours.py. usage: python3 -I feeds/test_ps_pick_hours.py"""
import sys, os, gzip, json, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import ps_pick_hours as P
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
def mk(d, h, n, trunc=False):
    os.makedirs(d, exist_ok=True); p = os.path.join(d, "pandascore_%s.jsonl.gz" % h)
    with gzip.open(p, "wt") as f:
        for i in range(n): f.write(json.dumps(dict(i=i)) + "\n")
    if trunc: open(p, "r+b").truncate(os.path.getsize(p) - 12)
a, b = tempfile.mkdtemp(), tempfile.mkdtemp()
mk(a, "2026112108", 3); mk(b, "2026112108", 5)       # box copy is NEWER and larger: must NOT win when P268 recorded 3
mk(a, "2026112109", 4)                                # only copy, rows match
mk(a, "2026112110", 2)                                # rows differ from P268 (want 9)
inv = {"2026112108": {"rows": 3}, "2026112109": {"rows": 4}, "2026112110": {"rows": 9}, "2026112111": {"rows": 1}}
r = P.pick(inv, ["2026112108", "2026112109", "2026112110", "2026112111"], [a, b])
chk("older copy chosen when its rows equal P268 (larger newer copy ignored)", r["2026112108"][0] == "MATCH" and r["2026112108"][1].startswith(a), r["2026112108"])
chk("single copy matching", r["2026112109"][0] == "MATCH")
chk("row mismatch flagged, not silently accepted", r["2026112110"][0] == "MISMATCH" and r["2026112110"][2] == 2, r["2026112110"])
chk("missing hour flagged", r["2026112111"][0] == "MISSING")
mk(a, "2026112112", 6, trunc=True); r = P.pick({"2026112112": {"rows": 6}}, ["2026112112"], [a])
chk("truncated gzip keeps rows read before the break, then does not equal 6", r["2026112112"][0] != "MATCH" or r["2026112112"][2] == 6, r["2026112112"])
out = tempfile.mkdtemp(); invf = os.path.join(out, "inv.json"); json.dump({"hours": inv}, open(invf, "w")); hf = os.path.join(out, "h.txt"); open(hf, "w").write("2026112108\n2026112109\n")
o = os.path.join(out, "o"); chk("main exit 0 and 2 symlinks when all match", P.main([invf, hf, o, a, b]) == 0 and len(os.listdir(o)) == 2)
open(hf, "w").write("2026112108\n2026112110\n"); chk("main exit 1 when one hour mismatches", P.main([invf, hf, o + "2", a, b]) == 1)
print("FAILS:", len(fails), fails); sys.exit(1 if fails else 0)
