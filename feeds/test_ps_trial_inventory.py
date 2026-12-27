#!/usr/bin/env python3
"""Tests for ps_trial_inventory.py on synthetic data; each check can fail (mutant: pass a mutated module path as argv[1]).
usage: python3 -I feeds/test_ps_trial_inventory.py [MODULE_PATH]"""
import sys, os, json, gzip, tempfile, importlib.util, time, io, contextlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "ps_trial_inventory.py")
spec = importlib.util.spec_from_file_location("inv", path); inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
T0 = 1_800_000_000
H = time.strftime("%Y%m%d%H", time.gmtime(T0))
def row(mid, t, slug, hn="Alpha", an="Beta", rr=1):
    pl = dict(game_id=1, current_round=dict(round_number=rr, home_team=dict(players=[dict(alive=True)] * 5), away_team=dict(players=[dict(alive=True)] * 5)),
              home_team=dict(team_name=hn, score=0), away_team=dict(team_name=an, score=0))
    return json.dumps(dict(match_id=mid, recv_ns=int(t * 1e9), slug=slug, label=hn + " vs " + an, kind="status", payload=pl)) + "\n"
def write_hour(d, h, lines, truncate=False):
    os.makedirs(d, exist_ok=True); p = os.path.join(d, "pandascore_%s.jsonl.gz" % h)
    with gzip.open(p, "wt") as f: f.writelines(lines)
    if truncate:
        b = open(p, "rb").read(); open(p, "wb").write(b[:-12])
    return p
def write_pm(d, tokens_with_rows):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "markets.jsonl"), "w") as f:
        f.write(json.dumps(dict(cond="c", q="Counter-Strike: Alpha vs Beta (BO3)", outcomes=["Alpha", "Beta"], tokens=["H", "A"], start="x")) + "\n")
    with open(os.path.join(d, "books-%s.jsonl" % H), "w") as f:
        for tk in tokens_with_rows:
            for s in range(0, 60, 5): f.write(json.dumps(dict(recv_ms=int((T0 + s) * 1000), asset=tk, bid=.5, ask=.52, asks=[dict(price=.52, size=10)])) + "\n")
with tempfile.TemporaryDirectory() as tmp:
    a, b = os.path.join(tmp, "local"), os.path.join(tmp, "box")
    full = [row(11, T0 + i, "cs-go") for i in range(30)] + [row(22, T0 + i, "dota-2", "X", "Y") for i in range(10)]
    write_hour(a, H, full[:20], truncate=True)       # local copy: truncated, fewer rows
    write_hour(b, H, full)                           # box copy: complete
    hinfo, ms = inv.scan([a, b], os.path.join(tmp, "split"))
    chk("larger readable copy wins", hinfo[H]["rows"] == 40 and not hinfo[H]["truncated"] and hinfo[H]["copies"] == 2, hinfo[H])
    chk("games separated", ms[("cs2", 11)]["msgs"] == 30 and ms[("dota2", 22)]["msgs"] == 10)
    chk("inround counted", ms[("cs2", 11)]["inround"] == 30)
    chk("split writes CS2 only", sorted(os.listdir(os.path.join(tmp, "split"))) == ["ps_sample_11.jsonl.gz"])
    chk("split file has every row", sum(1 for _ in gzip.open(os.path.join(tmp, "split", "ps_sample_11.jsonl.gz"), "rt")) == 30)
    # truncated alone is flagged, rows before the break kept
    a2 = os.path.join(tmp, "only_trunc"); write_hour(a2, H, [row(11, T0 + i, "cs-go") for i in range(3000)], truncate=True)
    h2, m2 = inv.scan([a2])
    chk("truncated flagged", h2[H]["truncated"] is True, h2[H])
    # pairing: both tokens -> paired; one token -> not paired; none -> not paired
    for name, toks, want in (("both", ["H", "A"], True), ("one", ["H"], False), ("none", [], False)):
        pm = os.path.join(tmp, "pm_" + name); write_pm(pm, toks)
        hi, mm = inv.scan([b]); inv.pair_matches(mm, pm)
        chk("paired=%s when tokens=%s" % (want, toks), mm[("cs2", 11)]["paired"] is want, mm[("cs2", 11)]["pm_rows"])
    # other-teams market must not pair
    pm = os.path.join(tmp, "pm_wrong"); write_pm(pm, ["H", "A"])
    txt = open(os.path.join(pm, "markets.jsonl")).read().replace("Alpha", "Gamma"); open(os.path.join(pm, "markets.jsonl"), "w").write(txt)
    hi, mm = inv.scan([b]); inv.pair_matches(mm, pm)
    chk("wrong-team market does not pair", mm[("cs2", 11)]["paired"] is False)
    s = inv.summarise(hi, mm); d = list(s.values())[0]
    chk("summary counts", d["cs2_matches"] == 1 and d["dota2_matches"] == 1 and d["hours"] == 1, d)
print("ALL PASS" if not fails else "FAILED: " + ", ".join(fails)); sys.exit(1 if fails else 0)
