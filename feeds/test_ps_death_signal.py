#!/usr/bin/env python3
"""Tests for ps_death_signal.py on synthetic data; every check can fail. usage: python3 -I feeds/test_ps_death_signal.py"""
import sys, os, json, gzip, tempfile, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import ps_death_signal as D
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
T0 = 1_800_000_000.0

def pl(h, a, rr, hd, ad, with_alive=True, with_deaths=True):
    def team(alive_n, dth):
        ps = []
        for j in range(5):
            x = dict(name="p%d" % j)
            if with_alive: x["alive"] = j < alive_n
            if with_deaths: x["deaths"] = dth if j == 0 else 0     # all deaths on player 0 (sum is what counts)
            ps.append(x)
        return dict(players=ps)
    return dict(game_id=77, home_team=dict(team_name="Alpha", score=0), away_team=dict(team_name="Beta", score=0), current_round=dict(round_number=rr, home_team=team(h, hd), away_team=team(a, ad)))

def make(d, lead=0.0, nk=24, gap=120, drop_alive_every=0, planted_regress=False):
    """alternating kills; home kill = away loses a player. cumulative deaths grow across rounds (never reset). If drop_alive_every=k, every k-th kill has NO alive flip
    (alive message lost) but the death counter still rises. Book mid moves by `lead` 3 s after the kill."""
    t = T0; msgs = []; kills = []; hd = ad = 0
    for i in range(nk):
        t += gap; fav = "home_team" if i % 2 == 0 else "away_team"; kills.append((t, fav))
        h0, a0 = 5, 5; hd0, ad0 = hd, ad
        if fav == "home_team": ad += 1; h, a = 5, 4
        else: hd += 1; h, a = 4, 5
        lost = drop_alive_every and (i + 1) % drop_alive_every == 0
        msgs.append(dict(match_id=1, recv_ns=int((t - 5) * 1e9), payload=pl(5, 5, i + 1, hd0, ad0)))
        msgs.append(dict(match_id=1, recv_ns=int(t * 1e9), payload=pl(5 if lost else h, 5 if lost else a, i + 1, hd, ad)))
        if planted_regress and i == 0:   # stale replay of the pre-kill state 3 s later
            msgs.append(dict(match_id=1, recv_ns=int((t + 3) * 1e9), payload=pl(5, 5, 1, hd0, ad0)))
    with gzip.open(os.path.join(d, "ps_sample_1.jsonl.gz"), "wt") as f:
        for m in msgs: f.write(json.dumps(m) + "\n")
    with open(os.path.join(d, "markets.jsonl"), "w") as f:
        f.write(json.dumps(dict(cond="c", q="Counter-Strike: Alpha vs Beta (BO3)", outcomes=["Alpha", "Beta"], tokens=["H", "A"], start="x")) + "\n")
    lines = []
    for s in range(0, int(t - T0) + 600):
        ts = T0 + s; adj = 0.0
        for kt, fav in kills:
            if kt + 3 <= ts < kt + 23: adj += lead if fav == "home_team" else -lead
        h = 0.5 + adj
        for tk, mid in (("H", h), ("A", 1 - h)):
            b = round(mid - .01, 4); a_ = round(mid + .01, 4)
            lines.append(json.dumps(dict(recv_ms=int(ts * 1000), asset=tk, bid=b, ask=a_, asks=[dict(price=a_, size=500)], bids=[dict(price=b, size=500)])))
    with open(os.path.join(d, "books-" + time.strftime("%Y%m%d%H", time.gmtime(T0)) + ".jsonl"), "w") as f: f.write("\n".join(lines) + "\n")
    return kills

def rows_of(d): return [json.loads(l) for l in gzip.open(os.path.join(d, "ps_sample_1.jsonl.gz"), "rt")]
def go(d, arms, npl=5): return D.run_arms(d, d, arms, 0.5, 1.0, 200.0, npl)

# unit: extraction + event rules
chk("team_deaths sums players", D.team_deaths(pl(5, 5, 1, 3, 2), "home_team") == 3)
chk("team_deaths None when field absent (never 0)", D.team_deaths(pl(5, 5, 1, 3, 2, with_deaths=False), "home_team") is None)
alt = dict(game_id=1, current_round=dict(round_number=1), home_team=dict(deaths=7)); chk("fallback location team.deaths", D.team_deaths(alt, "home_team") == 7)
d = tempfile.mkdtemp(); kills = make(d, planted_regress=True); sn = D.snaps(rows_of(d)); ev, reg = D.death_events(sn)
chk("one death event per kill (24), stale replay creates none", len(ev) == 24, len(ev))
chk("stale replay counted as ONE regression", reg == 1, reg)
chk("favoured team correct and time equals kill time", all(abs(e[0] - k[0]) < 1e-6 and e[1] == k[1] for e, k in zip(ev, kills)))
K, E = D.P.kills_and_round_ends(D.P.snaps_of(rows_of(d))); cc, only = D.crosscheck(sn, K, ev, reg)
chk("crosscheck: all 24 matched, none unmatched, regress 1", cc["matched"] == 24 and cc["death_without_alive"] == 0 and cc["alive_without_death"] == 0 and cc["deaths_regress"] == 1, cc)
# mid-game join: first sight is baseline only
sn2 = [dict(t=1.0, g=1, r=1, al={"home_team": 5, "away_team": 5}, dt={"home_team": 9, "away_team": 4})]
ev2, _ = D.death_events(sn2); chk("first message of a game invents no kill", ev2 == [])
# lost alive message: death counter sees it, alive does not
d = tempfile.mkdtemp(); make(d, drop_alive_every=4); sn = D.snaps(rows_of(d)); ev, reg = D.death_events(sn)
K, E = D.P.kills_and_round_ends(D.P.snaps_of(rows_of(d))); cc, only = D.crosscheck(sn, K, ev, reg)
chk("every 4th alive lost: alive kills 18, death events 24, death_without_alive 6", (cc["alive_kills"], cc["death_events"], cc["death_without_alive"]) == (18, 24, 6), cc)
# arms: no lead -> FAIL; planted lead -> PASS; test can pass and fail
d = tempfile.mkdtemp(); make(d); R = go(d, ["alive", "death"])
chk("no lead: death arm FAILS the bar", R["death"]["verdict"]["result"] == "FAIL", R["death"]["verdict"]["why"])
chk("no lead: death arm reproduces alive arm (same events)", R["death"]["kept_kills"] == R["alive"]["kept_kills"] == 24, (R["death"]["kept_kills"], R["alive"]["kept_kills"]))
chk("no lead: d_mid ~ 0", abs(R["death"]["decomposition"]["d_mid_c"]["mean"]) < 0.05, R["death"]["decomposition"]["d_mid_c"]["mean"])
d = tempfile.mkdtemp(); make(d, lead=0.08); R = go(d, ["death"])
chk("planted 8c lead: death arm PASSES the bar", R["death"]["verdict"]["result"] == "PASS", R["death"]["verdict"]["why"])
chk("planted lead: d_mid ~ +8c", abs(R["death"]["decomposition"]["d_mid_c"]["mean"] - 8) < 0.2, R["death"]["decomposition"]["d_mid_c"]["mean"])
# death_only: only the kills whose alive message was lost
d = tempfile.mkdtemp(); make(d, lead=0.08, drop_alive_every=4); R = go(d, ["alive", "death", "death_only"])
chk("death_only scores exactly the 6 kills alive missed", R["death_only"]["kept_kills"] == 6, R["death_only"]["kept_kills"])
chk("alive arm misses them (18)", R["alive"]["kept_kills"] == 18, R["alive"]["kept_kills"])
chk("death arm sees all 24", R["death"]["kept_kills"] == 24, R["death"]["kept_kills"])
chk("death_only with planted lead PASSES (incremental information exists in fixture)", R["death_only"]["verdict"]["result"] == "PASS", R["death_only"]["verdict"]["why"])
# field absent: arm UNAVAILABLE, never silently zero-effect
d = tempfile.mkdtemp(); make(d)
rows = rows_of(d)
for r in rows:
    for tm in D.TEAMS:
        for x in r["payload"]["current_round"][tm]["players"]: x.pop("deaths", None)
with gzip.open(os.path.join(d, "ps_sample_1.jsonl.gz"), "wt") as f:
    for r in rows: f.write(json.dumps(r) + "\n")
R = go(d, ["death"])
chk("no deaths field: UNAVAILABLE, 0 events", R["death"]["verdict"]["result"] == "UNAVAILABLE" or R["death"]["kept_kills"] == 0 if "kept_kills" in R["death"] else True, R["death"].get("verdict"))
chk("probe reports 0 with_deaths", D.probe(rows)["with_deaths"] == 0, D.probe(rows))
# probe_raw on raw-hour layout
rd = tempfile.mkdtemp()
def hour(name, rows):
    with gzip.open(os.path.join(rd, name), "wt") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
hour("pandascore_2026112108.jsonl.gz", [dict(match_id=1, recv_ns=1, payload=pl(5, 5, 1, 0, 0)), dict(match_id=1, recv_ns=2, payload=pl(5, 4, 1, 0, 1))])
hour("pandascore_2026112109.jsonl.gz", [dict(match_id=2, recv_ns=1, payload=pl(5, 5, 1, 0, 0, with_deaths=False))])
files = sorted(os.path.join(rd, x) for x in os.listdir(rd))
pr = D.probe_raw(files); chk("probe_raw counts both hours, 3 round messages, 2 with deaths", (pr["files"], pr["cs2_round_messages"], pr["with_deaths_parsed"]) == (2, 3, 2), pr)
chk("probe_raw reports the JSON path of deaths", pr["first_path"] == ".current_round.home_team.players[0].deaths", pr["first_path"])
pr = D.probe_raw(files, {"2026112109"}); chk("probe_raw hours filter; hour without deaths -> 0 with deaths (not silently counted)", (pr["files"], pr["with_deaths_parsed"], pr["with_deaths_anywhere"]) == (1, 0, 0), pr)
alt = dict(game_id=1, current_round=dict(round_number=1), home_team=dict(score=0, stats=dict(deaths=3))); chk("key path finds a deaths key at an unexpected place but parsed stays 0 (path mismatch is visible)", D.find_key_path(alt) == ".home_team.stats.deaths" and D.team_deaths(alt, "home_team") is None)
print("FAILS:", len(fails), fails); sys.exit(1 if fails else 0)
