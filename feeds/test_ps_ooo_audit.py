#!/usr/bin/env python3
"""Tests for ps_ooo_audit.py on synthetic matches with PLANTED disorder; each check can fail (mutant: pass a mutated module path as argv[1]).
usage: python3 -I feeds/test_ps_ooo_audit.py [MODULE_PATH]"""
import sys, os, json, gzip, tempfile, importlib.util, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "ps_ooo_audit.py")
spec = importlib.util.spec_from_file_location("ooo", path); o = importlib.util.module_from_spec(spec); spec.loader.exec_module(o)
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
T0 = 1_800_000_000
def iso(t): return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(int(t))) + ".%06dZ" % int((t % 1) * 1e6)
def msg(recv, ua, away_alive, rnd=3, gid=1, home_alive=5, sc=(0, 0), lat=None):
    pl = dict(game_id=gid, updated_at=iso(ua), home_team=dict(team_name="A", score=sc[0]), away_team=dict(team_name="B", score=sc[1]),
              current_round=dict(round_number=rnd, home_team=dict(players=[dict(alive=i < home_alive) for i in range(5)]),
                                 away_team=dict(players=[dict(alive=i < away_alive) for i in range(5)])))
    if lat is not None: pl["latency"] = lat
    return dict(match_id=1, recv_ns=int((T0 + recv) * 1e9), payload=pl)
# 1. clean monotone round: 5,4,3 -> 2 kills, nothing flagged
r = o.audit_match([msg(0, 0, 5), msg(20, 20, 4), msg(40, 40, 3)])
chk("clean: 2 raw kills, 0 flagged", r["kills_raw"] == 2 and r["ua_inversions"] == 0 and r["alive_rises"] == 0 and r["kept_upper"] == 0, (r["kills_raw"], r["kept_upper"]))
chk("clean: parity with scorer", r["parity_with_scorer"])
# 2. stale state replayed (ua monotone, alive rises): 5,4,5,4,3 -> second 5->4 is a DUPLICATE kill
r = o.audit_match([msg(0, 0, 5), msg(20, 20, 4), msg(40, 40, 5), msg(60, 60, 4), msg(80, 80, 3)])
chk("replay: alive_rises=1, ua_inversions=0", r["alive_rises"] == 1 and r["ua_inversions"] == 0, (r["alive_rises"], r["ua_inversions"]))
chk("replay: 3 raw kills, 1 dup_level (the repeated 5->4)", r["kills_raw"] == 3 and r["raw_dup"] == 1, (r["kills_raw"], r["raw_dup"]))
chk("replay: kept dup 1, lower bound 1", r["kept"] == 3 and r["kept_dup"] == 1 and r["kept_lower"] == 1, (r["kept"], r["kept_dup"], r["kept_lower"]))
chk("replay: parity with scorer", r["parity_with_scorer"])
# 3. send-time inversion: true order 5,4,3,2 (ua), arrival 5,3,4,2 -> 1 ua inversion, 1 alive_rise; arrival kills 5->3, 4->2 vs ref kills 4,3,2
r = o.audit_match([msg(0, 0, 5), msg(20, 40, 3), msg(40, 20, 4), msg(60, 60, 2)])
chk("ooo: ua_inversions=1 alive_rises=1 rise_without_ua_inversion=0", r["ua_inversions"] == 1 and r["alive_rises"] == 1 and r["rise_without_ua_inversion"] == 0, (r["ua_inversions"], r["alive_rises"]))
chk("ooo: ref has 3 kills, arrival has 2", r["ref_kills"] == 3 and r["kills_raw"] == 2, (r["ref_kills"], r["kills_raw"]))
chk("ooo: kill 5->3 (level 3) is real in ref; none phantom", r["raw_not_in_ref"] == 0, r["raw_not_in_ref"])
# 4. phantom: arrival-order kill whose level never exists in ua order. true ua: 5,5,4 ; arrival 5, 4(ua late=t40), 5(ua t20)?  use 3-leg: ua order 5@0,3@20,4@40 is invalid; build phantom by ua order 4@10,5@20 (rising in send order) arriving 5,4.
r = o.audit_match([msg(0, 20, 5), msg(20, 10, 4)])
chk("phantom: arrival kill 5->4 not in ua-order reference", r["raw_not_in_ref"] == 1 and r["ref_kills"] == 0 and r["kept_lower"] == 1, (r["raw_not_in_ref"], r["ref_kills"], r["kept_lower"]))
# 5. different rounds/games never compared: alive 5 after 0 in a NEW round is not a rise
r = o.audit_match([msg(0, 0, 1, rnd=3), msg(20, 20, 0, rnd=3), msg(40, 40, 5, rnd=4), msg(60, 60, 4, rnd=4)])
chk("new round resets without flags", r["alive_rises"] == 0 and r["kills_raw"] == 2 and r["kept_upper"] == 0, (r["alive_rises"], r["kills_raw"], r["kept_upper"]))
# 6. score / round falls
r = o.audit_match([msg(0, 0, 5, rnd=4, sc=(3, 3)), msg(20, 20, 5, rnd=3, sc=(2, 3))])
chk("score_fall and round_fall counted", r["score_falls"] == 1 and r["round_falls"] == 1, (r["score_falls"], r["round_falls"]))
# 7. 15 s dedup: two kills 5 s apart -> kept 1
r = o.audit_match([msg(0, 0, 5), msg(5, 5, 4), msg(10, 10, 3)])
chk("dedup 15s keeps 1 of 2 raw kills", r["kills_raw"] == 2 and r["kept"] == 1, (r["kills_raw"], r["kept"]))
# 8. latency field and percentiles
L1 = [dict(field="player_alive", delay=0), dict(field="player_armor", delay=13004)]
L2 = [dict(field="player_alive", delay=100), dict(field="player_armor", delay=200)]
r = o.audit_match([msg(0, 0, 5, lat=L1), msg(20, 20, 4, lat=L2), msg(40, 40, 3)])
chk("latency: 2 of 3 msgs carry it; fields tabulated", r["msgs_with_latency"] == 2 and r["latency"]["player_alive"] == [0, 100] and r["latency"]["player_armor"] == [13004, 200], r["latency"])
chk("latency: max-field delay per message", r["latency_max"] == [13004, 200], r["latency_max"])
chk("pct nearest rank", o.pct([1, 2, 3, 4], 50) == 2 and o.pct([1, 2, 3, 4], 90) == 4 and o.pct([], 50) is None)
chk("parse_ts", abs(o.parse_ts("2026-06-15T12:32:03.966841Z") - 1781526723.966841) < 1e-6, o.parse_ts("2026-06-15T12:32:03.966841Z"))
# 9. end to end: files, tournament map, inventory subset
with tempfile.TemporaryDirectory() as d:
    def wr(mid, ms):
        with gzip.open(os.path.join(d, "ps_sample_%s.jsonl.gz" % mid), "wt") as f:
            for m in ms: m = dict(m, match_id=mid); f.write(json.dumps(m) + "\n")
    wr("11", [msg(0, 0, 5, lat=L1), msg(20, 20, 4, lat=L1), msg(40, 40, 5, lat=L1), msg(60, 60, 4, lat=L1)])   # replay: 1 dup
    wr("22", [msg(0, 0, 5, lat=L2), msg(20, 20, 4, lat=L2)])                                                   # clean
    json.dump({"11": "Tour X", "22": "Tour Y"}, open(os.path.join(d, "tm.json"), "w"))
    json.dump({"matches": [dict(match_id="11", paired=True), dict(match_id="22", paired=False), dict(match_id="33", paired=True)]}, open(os.path.join(d, "inv.json"), "w"))
    res = o.run(d, os.path.join(d, "inv.json"), os.path.join(d, "tm.json"))
    chk("e2e: all totals", res["all"]["matches"] == 2 and res["all"]["raw_dup"] == 1 and res["all"]["matches_with_alive_rise"] == 1, res["all"]["raw_dup"])
    chk("e2e: paired subset = match 11 only, 33 reported missing", res["paired"]["matches"] == 1 and res["paired"]["kept_dup"] == 1 and res["paired_matches_missing_from_samples"] == ["33"], res["paired_matches_missing_from_samples"])
    chk("e2e: per-tournament latency", set(res["latency_by_tournament"]) == {"Tour X", "Tour Y"} and res["latency_by_tournament"]["Tour X"]["fields"]["player_armor"]["p50"] == 13004)
    chk("e2e: no tour map -> UNMAPPED", set(o.run(d)["latency_by_tournament"]) == {"UNMAPPED"})
    chk("e2e: parity failures empty", res["all"]["parity_failures"] == [])
print("FAILS: %d %s" % (len(fails), fails)); sys.exit(1 if fails else 0)
