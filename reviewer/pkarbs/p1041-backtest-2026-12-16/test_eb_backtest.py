#!/usr/bin/env python3
"""Tests for eb_backtest.py on synthetic tapes; every check can fail. usage: python3 -I test_eb_backtest.py"""
import sys, os, json, tempfile, random, inspect, datetime as dt
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import eb_backtest as B
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
chk("entry() has no outcome-like argument", list(inspect.signature(B.entry).parameters) == ["tape", "T", "wait", "band_slack", "until"], list(inspect.signature(B.entry).parameters))
D = dt.datetime(2026, 3, 1, tzinfo=dt.timezone.utc).timestamp()
tape = [[D - 100000, "BUY", 0, 50, 0.10, "a", "w"],      # NO-token buy before: must be ignored
        [D - 50, "SELL", 1, 500, 0.20, "b", "w"],       # sell: ignored
        [D + 5, "BUY", 0, 500, 0.05, "c", "w"],         # NO-token buy after T: ignored (never price from NO)
        [D + 10, "BUY", 1, 40, 0.30, "d", "w"],         # FIRST YES taker buy at/after T=D
        [D + 20, "BUY", 1, 100, 0.31, "e", "w"], [D + 30, "BUY", 1, 100, 0.45, "f", "w"], [D + 5000, "BUY", 1, 999, 0.29, "g", "w"]]
e = B.entry(tape, D, 600)
chk("first YES taker BUY at/after T, price 0.30", e and e["price"] == 0.30 and e["t"] == D + 10, e)
chk("avail = YES buys within wait at <= entry+0.02 (40+100), not the 0.45 or late fill", e["avail"] == 140, e["avail"])
chk("no fill inside the wait window -> no trade", B.entry(tape, D + 100, 600) is None)
chk("until (report time) cuts the window: fill at T+10 kept, later ones dropped", B.entry(tape, D, 600, until=D + 15)["avail"] == 40 and B.entry(tape, D + 15, 600, until=D + 16) is None)
chk("wait boundary: fill at T+5000 excluded when wait 600", B.entry(tape, D + 4000, 600) is None and B.entry(tape, D + 4000, 2000)["price"] == 0.29)
m = dict(slug="x-quarterly-earnings-nongaap-eps-03-01-2026-1", feeSchedule=dict(rate=0.01), end="2026-03-01T14:00:00Z")
tr = B.trade_ret(m, e, 1, 200.0)
chk("size capped by observed depth (140 sh, not 200/0.30=667)", abs(tr["size"] - 140) < 1e-9, tr["size"])
f = 0.01 * 0.3 * 0.7; chk("win: ret = (1 - p - fee)/p", abs(tr["ret"] - (1 - 0.3 - f) / 0.3) < 1e-9 and abs(tr["usd"] - 140 * (1 - 0.3 - f)) < 1e-9, tr)
chk("loss: ret = (0 - p - fee)/p", abs(B.trade_ret(m, e, 0, 200.0)["ret"] + (0.3 + f) / 0.3) < 1e-9)
chk("cut times: D 11Z and report+300", B.cut_time(m, 11.0) == D + 11 * 3600 and B.cut_time(m, None) == D + 14 * 3600 + 300)
# synthetic market sets
def build(n, prob, edge, seed):
    rnd = random.Random(seed); d = tempfile.mkdtemp(); closed = []
    for i in range(n):
        day = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(days=i % 200); slug = "t%d-quarterly-earnings-nongaap-eps-%s-1" % (i, day.strftime("%m-%d-%Y"))
        p = round(rnd.uniform(0.15, 0.45), 2); y = 1 if (edge or rnd.random() < p) else 0     # edge: winner always YES at a cheap ask
        T = day.timestamp() + 11 * 3600
        tp = [[T + 30, "BUY", 1, 500, p, "h%d" % i, "w"]]
        cid = "0x%d" % i; json.dump(tp, open(os.path.join(d, cid + ".json"), "w"))
        closed.append(dict(cid=cid, slug=slug, end=day.strftime("%Y-%m-%dT14:00:00Z"), final=["1", "0"] if y else ["0", "1"], yes_token="Y", feeSchedule=dict(rate=0.01)))
    return closed, d
c, d = build(400, 0.3, False, 1); r = B.run(c, d, 600, 200.0, 2000)["D 11Z | real"]["bands"]["rule 0.03-0.50"]
chk("no edge (outcome ~ price): mean % per $ near -fee, MC p not tiny", abs(r["all"]["pct_per_dollar"]) < 12 and r["all"]["mc2_p"] > 0.05, (r["all"]["pct_per_dollar"], r["all"]["mc2_p"]))
chk("n = 400 trades and halves 200/200", r["all"]["n"] == 400 and r["early"]["n"] == 200 and r["later"]["n"] == 200, (r["all"]["n"], r["early"]["n"]))
c, d = build(400, 0.3, True, 1); r = B.run(c, d, 600, 200.0, 2000)["D 11Z | real"]["bands"]["rule 0.03-0.50"]
chk("planted edge (winner always YES at cheap ask): big positive, MC p ~ 0", r["all"]["pct_per_dollar"] > 100 and r["all"]["mc2_p"] < 0.01, (r["all"]["pct_per_dollar"], r["all"]["mc2_p"]))
# leak check: flipping/shuffling every outcome must not change WHICH trades are taken or at what price (entry cannot see y)
r0 = B.run(c, d, 600, 200.0, 200)["D 11Z | real"]["bands"]["rule 0.03-0.50"]["all"]
rnd = random.Random(9); ys = [x["final"] for x in c]; rnd.shuffle(ys)
for x, y in zip(c, ys): x["final"] = ["0", "1"] if y == ["1", "0"] else ["1", "0"]
r1 = B.run(c, d, 600, 200.0, 200)["D 11Z | real"]["bands"]["rule 0.03-0.50"]["all"]
chk("outcomes flipped+shuffled: same n, same mean entry price, same cost (selection has no outcome input)", (r0["n"], r0["mean_price"], r0["cost_total"]) == (r1["n"], r1["mean_price"], r1["cost_total"]), (r0["n"], r1["n"]))
chk("...but the return changed (the test is not blind)", r0["pct_per_dollar"] != r1["pct_per_dollar"], (r0["pct_per_dollar"], r1["pct_per_dollar"]))
pl = B.run(c, d, 600, 200.0, 200)["D 11Z | placebo_day_before"]
chk("placebo (day before): no fills in synthetic tapes -> 0 entries (rule is clock-driven)", pl["entries"] == 0, pl["entries"])
print("FAILS:", len(fails), fails); sys.exit(1 if fails else 0)
