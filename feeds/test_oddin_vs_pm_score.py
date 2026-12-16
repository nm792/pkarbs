#!/usr/bin/env python3
"""Tests for oddin_vs_pm_score.py on synthetic data; every check can fail. usage: python3 -I feeds/test_oddin_vs_pm_score.py"""
import sys, os, json, tempfile, time
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import oddin_vs_pm_score as O
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
T0 = 1_800_000_000.0
def make(d, lead=0.0, nk=24, gap=120, pm_lag=3.0):
    """alternating swings in Oddin's home probability every `gap` s (home 1.6/2.6, then 2.6/1.6, ...); PM mid moves by `lead` pm_lag seconds after the odds row, for 20 s."""
    rows = ["match_id,game,home,away,ts_ms,odds_home,odds_away,kind"]; t = T0; ev = []; state = 0
    rows.append("1,cs2,Alpha,Beta,%d,2.0,2.0,init" % int(T0 * 1000))
    for i in range(nk):
        t += gap; fav = "home_team" if i % 2 == 0 else "away_team"; ev.append((t, fav))
        rows.append("1,cs2,Alpha,Beta,%d,%s,%s,move" % (int(t * 1000), "1.6" if fav == "home_team" else "2.6", "2.6" if fav == "home_team" else "1.6"))
    csvp = os.path.join(d, "odds.csv"); open(csvp, "w").write("\n".join(rows) + "\n")
    open(os.path.join(d, "markets.jsonl"), "w").write(json.dumps(dict(cond="c", q="Counter-Strike: Alpha vs Beta (BO3)", outcomes=["Alpha", "Beta"], tokens=["H", "A"], start="x")) + "\n")
    lines = []
    for s in range(0, int(t - T0) + 600):
        ts = T0 + s; adj = 0.0
        for kt, fav in ev:
            if kt + pm_lag <= ts < kt + pm_lag + 20: adj += lead if fav == "home_team" else -lead
        h = 0.5 + adj
        for tk, mid in (("H", h), ("A", 1 - h)):
            b = round(mid - .01, 4); a = round(mid + .01, 4)
            lines.append(json.dumps(dict(recv_ms=int(ts * 1000), asset=tk, bid=b, ask=a, asks=[dict(price=a, size=500)], bids=[dict(price=b, size=500)])))
    open(os.path.join(d, "books-" + time.strftime("%Y%m%d%H", time.gmtime(T0)) + ".jsonl"), "w").write("\n".join(lines) + "\n")
    return csvp, ev
chk("devig: 2.0/2.0 -> 0.5; 1.6/2.6 -> 0.619", abs(O.devig(2, 2) - .5) < 1e-9 and abs(O.devig(1.6, 2.6) - 0.6190476) < 1e-6)
d = tempfile.mkdtemp(); csvp, ev = make(d)
odds = O.read_odds(csvp); E = O.events_of(odds["1"], 0.03, 0.5)
chk("events: one per swing; first event favours the right team and is at odds time + L", E[0][1] == "home_team" and abs(E[0][0] - (ev[0][0] + 0.5)) < 1e-6, E[:2])
chk("theta works: tiny moves ignored", O.events_of([dict(t=1, ph=.5), dict(t=2, ph=.51)], 0.03, 0) == [])
r = O.score(csvp, d, nplacebo=5, matches_per_month=180)
chk("no lead: verdict FAIL, d_mid ~ 0", r["verdict"]["result"] == "FAIL" and abs(r["decomposition"]["d_mid_c"]["mean"]) < 0.5, (r["verdict"], r["decomposition"]["d_mid_c"]["mean"]))
chk("no lead: executable net negative (about spread + fees)", r["executable"]["net_c_per_share_all"]["mean"] < -1.5, r["executable"]["net_c_per_share_all"]["mean"])
chk("sizing: negative $/month, gap to floor below -25,000", r["sizing"]["usd_per_month"] < 0 and r["sizing"]["gap_to_floor"] < -25000, r["sizing"])
chk("cap note: $833/day on $2,000/day = 41.7% per $ per day", "41.7%" in r["sizing"]["cap_note"], r["sizing"]["cap_note"])
d = tempfile.mkdtemp(); csvp, ev = make(d, lead=0.08)
r = O.score(csvp, d, nplacebo=5, matches_per_month=180)
chk("planted +8c lead (PM moves 3 s after odds): verdict PASS", r["verdict"]["result"] == "PASS", r["verdict"])
chk("planted lead: d_mid ~ +8c and executable net positive", abs(r["decomposition"]["d_mid_c"]["mean"] - 8) < 0.5 and r["executable"]["net_c_per_share_all"]["mean"] > 0, (r["decomposition"]["d_mid_c"]["mean"], r["executable"]["net_c_per_share_all"]["mean"]))
d = tempfile.mkdtemp(); csvp, ev = make(d, lead=0.08, pm_lag=-5.0)       # PM moved 5 s BEFORE Oddin: price leads, feed is late: must fail
r = O.score(csvp, d, nplacebo=5)
chk("PM moves 5 s BEFORE the odds row (feed late): FAIL", r["verdict"]["result"] == "FAIL", (r["verdict"]["why"]))
print("FAILS:", len(fails), fails); sys.exit(1 if fails else 0)
