#!/usr/bin/env python3
"""Offline test for ps_tour_map.build (stub getter). usage: python3 -I feeds/test_ps_tour_map.py [MODULE_PATH]"""
import sys, os, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "ps_tour_map.py")
spec = importlib.util.spec_from_file_location("tm", path); t = importlib.util.module_from_spec(spec); spec.loader.exec_module(t)
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
G = {"1": ({"league": {"name": "ESL"}, "tournament": {"name": "Playoffs", "tier": "a"}}, 200), "2": (None, 404)}
r = t.build(["1", "2"], lambda i: G[i])
chk("labelled match", r["1"] == "ESL / Playoffs (tier a)", r["1"])
chk("failed fetch is shown as UNKNOWN with code", r["2"] == "UNKNOWN (http 404)", r["2"])
chk("missing fields give ?", t.label_of({}) == "? / ? (tier ?)")
print("FAILS: %d" % len(fails)); sys.exit(1 if fails else 0)
