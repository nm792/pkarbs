#!/usr/bin/env python3
"""Tests for ps_p270_recheck.py on synthetic data; every check can fail. usage: python3 -I feeds/test_ps_p270_recheck.py [MODULE_PATH]"""
import sys, os, json, gzip, tempfile, time, importlib.util
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "ps_p270_recheck.py")
spec = importlib.util.spec_from_file_location("r", path); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
import ps_kills_vs_pmcs2 as k
fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
T0 = 1_800_000_000.0

def make(d, lead=0.0, sp_in=0.01, sp_out=0.01, decay_at=5.0, nk=24, gap=120, depth=None, flip=False):
    """alternating home/away kills every `gap` s. Mid 0.5 +/- lead (rise 3 s after kill, kept 20 s). Half-spread is sp_in for decay_at s after the kill, then sp_out.
    depth = list of (price offset, size) ask ladder beyond the top; top ask size 500."""
    t = T0; msgs = []; kills = []
    def pl(h, a, rr): return dict(game_id=77, current_round=dict(round_number=rr, home_team=dict(players=[dict(alive=j < h) for j in range(5)]), away_team=dict(players=[dict(alive=j < a) for j in range(5)])), home_team=dict(team_name="Alpha", score=0), away_team=dict(team_name="Beta", score=0))
    for i in range(nk):
        t += gap; fav = "home_team" if i % 2 == 0 else "away_team"; kills.append((t, fav)); hp, ap = (5, 4) if fav == "home_team" else (4, 5)
        msgs.append(dict(match_id=1, recv_ns=int((t - 5) * 1e9), payload=pl(5, 5, i + 1)))
        msgs.append(dict(match_id=1, recv_ns=int(t * 1e9), payload=pl(hp, ap, i + 1)))
    with gzip.open(os.path.join(d, "ps_sample_1.jsonl.gz"), "wt") as f:
        for m in msgs: f.write(json.dumps(m) + "\n")
    with open(os.path.join(d, "markets.jsonl"), "w") as f:
        f.write(json.dumps(dict(cond="c", q="Counter-Strike: Alpha vs Beta (BO3)", outcomes=["Alpha", "Beta"], tokens=["H", "A"], start="x")) + "\n")
    lines = []
    for s in range(0, int(t - T0) + 600):
        ts = T0 + s; adj = 0.0; hs = sp_out
        for kt, fav in kills:
            if kt + 3 <= ts < kt + 23: adj += lead if fav == "home_team" else -lead
            if kt <= ts < kt + decay_at: hs = sp_in
        h = 0.5 + adj
        for tk, mid in (("H", h), ("A", 1 - h)):
            b = round(mid - hs, 4); a = round(mid + hs, 4)
            asks = [dict(price=a, size=500)] + [dict(price=round(a + o, 4), size=sz) for o, sz in (depth or [])]
            bids = [dict(price=b, size=500)] + [dict(price=round(b - o, 4), size=sz) for o, sz in (depth or [])]
            lines.append(json.dumps(dict(recv_ms=int(ts * 1000), asset=tk, bid=b, ask=a, asks=asks, bids=bids)))
    with open(os.path.join(d, "books-" + time.strftime("%Y%m%d%H", time.gmtime(T0)) + ".jsonl"), "w") as f: f.write("\n".join(lines) + "\n")
    return kills

def go(d, **kw):
    M, jobs, bo = r.run(d, d, L=0.5, delay=1.0, usd=kw.get("usd", 200.0), nplacebo=kw.get("npl", 5), use_ooo=kw.get("ooo", False))
    return r.report(M, jobs, bo, 0.5, 1.0, kw.get("usd", 200.0)), M, jobs

# 1 no lead, static 2c spread: d_mid 0, residual 0
d = tempfile.mkdtemp(); make(d); res, M, jobs = go(d)
dec = res["decomposition"]
chk("own kill count = 24 kept", res["kept_kills"] == 24, res["kept_kills"])
chk("no lead: d_mid ~ 0", abs(dec["d_mid_c"]["mean"]) < 0.05, dec["d_mid_c"]["mean"])
chk("no lead: P270-style residual ~ 0", abs(dec["P270_style_residual_c"]) < 0.05, dec["P270_style_residual_c"])
chk("no lead: gross = -2c", abs(dec["gross_c"]["mean"] + 2) < 0.05, dec["gross_c"]["mean"])
# 2 planted +3c lead
d = tempfile.mkdtemp(); make(d, lead=0.03); res, M, jobs = go(d)
chk("lead 3c: d_mid reads +3c", abs(res["decomposition"]["d_mid_c"]["mean"] - 3) < 0.1, res["decomposition"]["d_mid_c"]["mean"])
chk("lead 3c: placebo d_mid ~ 0", abs(res["decomposition"]["placebo_d_mid_mean_c"]) < 0.2, res["decomposition"]["placebo_d_mid_mean_c"])
# 3 SPREAD DECAY ARTEFACT: half-spread 2c right after kill (5 s... covers entry at +1.5 s), 1c at exit, no price info
d = tempfile.mkdtemp(); make(d, sp_in=0.02, sp_out=0.01, decay_at=5.0); res, M, jobs = go(d)
dec = res["decomposition"]
chk("decay artefact: P270-style residual is POSITIVE (+1c) with zero information", 0.8 < dec["P270_style_residual_c"] < 1.2, dec["P270_style_residual_c"])
chk("decay artefact: d_mid ~ 0 (no information)", abs(dec["d_mid_c"]["mean"]) < 0.05, dec["d_mid_c"]["mean"])
chk("decay artefact: split attributes the residual to spread decay", abs(dec["residual_split"]["spread_decay_c"] - 1.0) < 0.2, dec["residual_split"])
# the scorer shows the same artefact (documents why decomposition is needed)
sd = tempfile.mkdtemp(); os.rename(os.path.join(d, "ps_sample_1.jsonl.gz"), os.path.join(sd, "ps_sample_1.jsonl.gz"))
mk, books = k.load_books(d, T0, T0 + 1e5); Ms = [x for x in (k.load_match(os.path.join(sd, "ps_sample_1.jsonl.gz"), mk, books),) if x]
g = k.summ(k.run(Ms, 0.5), "row", 15.0, "gross")["mean_c"]; sp = k.mean_spread_c(k.run(Ms, 0.5))
chk("scorer residual (gross + spread) is also +ve on the zero-information decay fixture", g + sp > 0.5, g + sp)
# 4 replication of scorer 'state' variant on lead fixture
d = tempfile.mkdtemp(); make(d, lead=0.03); res, M, jobs = go(d)
sd = tempfile.mkdtemp(); os.rename(os.path.join(d, "ps_sample_1.jsonl.gz"), os.path.join(sd, "ps_sample_1.jsonl.gz"))
mk, books = k.load_books(d, T0, T0 + 1e5); Ms = [x for x in (k.load_match(os.path.join(sd, "ps_sample_1.jsonl.gz"), mk, books),) if x]
sc = k.summ(k.run(Ms, 0.5), "state", 15.0, "net03")["mean_c"]
chk("replication: recheck state net03 == scorer state net03 (<0.01c)", abs(res["replicate_state_15s_net03_top"]["mean"] - sc) < 0.01, (res["replicate_state_15s_net03_top"]["mean"], sc))
# 5 depth: top 500 sh at .51; $200 fits in top level -> VWAP = top; thin top (50 sh) -> walks to next level
e = (0, [(0.49, 500)], [(0.51, 50), (0.53, 1000)], True); x = (0, [(0.49, 500), (0.47, 1000)], [(0.51, 500)], True)
ev = r.evaluate(e, x, 200.0)
exp_sh = 50 + (200 - 50 * 0.51) / 0.53
chk("depth walk: $200 buy takes 50 sh at .51 then rest at .53", abs(ev["shares"] - exp_sh) < 1e-6 and ev["vwap"] > 0.51, ev["vwap"])
chk("fees charged on BOTH sides", ev["fee_in"] > 0 and ev["fee_out"] > 0, (ev["fee_in"], ev["fee_out"]))
ev2 = r.evaluate((0, [(0.49, 5)], [(0.51, 100)], True), x, 200.0)
chk("short depth: fill_frac < 1", ev2["fill_frac"] < 0.3, ev2["fill_frac"])
sh, sp_, fe = r.buy([(0.5, 10)], 200.0); chk("buy never spends more than depth", abs(sp_ - 5.0) < 1e-9, sp_)
# 6 net executable on a no-lead book is negative by about spread + fees
d = tempfile.mkdtemp(); make(d); res, M, jobs = go(d); ex = res["executable"]
chk("no lead: executable net is negative (< -2c/share)", ex["net_c_per_share_all"]["mean"] < -2.0, ex["net_c_per_share_all"]["mean"])
chk("no lead: fully filled share 1.0 with 500-share top", ex["share_fully_filled_at_usd"] > 0.99, ex["share_fully_filled_at_usd"])
# 7 big lead makes executable positive (test can pass as well as fail)
d = tempfile.mkdtemp(); make(d, lead=0.08); res, M, jobs = go(d); chk("lead 8c: executable net positive", res["executable"]["net_c_per_share"]["mean"] > 0 if "net_c_per_share" in res["executable"] else res["executable"]["net_c_per_share_all"]["mean"] > 0, res["executable"]["net_c_per_share_all"]["mean"])
# 8 ooo flags: planted stale replay in samples => kill flagged, subset drops it
d = tempfile.mkdtemp(); make(d, lead=0.03)
rows = [json.loads(l) for l in gzip.open(os.path.join(d, "ps_sample_1.jsonl.gz"), "rt")]
# duplicate the first kill message right after itself with a stale pre-kill state then the kill again (5,5 then 5,4): second kill is a dup level
kmsg = rows[1]; stale = json.loads(json.dumps(rows[0])); stale["recv_ns"] = kmsg["recv_ns"] + int(3e9); again = json.loads(json.dumps(kmsg)); again["recv_ns"] = kmsg["recv_ns"] + int(20e9)
rows += [stale, again]; rows.sort(key=lambda z: z["recv_ns"])
for z in rows:   # updated_at = send time = recv time (stale replay keeps its OLD send time)
    z["payload"]["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(z["recv_ns"] / 1e9))
stale["payload"]["updated_at"] = rows[0]["payload"]["updated_at"] if False else time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(kmsg["recv_ns"] / 1e9 - 5))
with gzip.open(os.path.join(d, "ps_sample_1.jsonl.gz"), "wt") as f:
    for z in rows: f.write(json.dumps(z) + "\n")
res, M, jobs = go(d, ooo=True)
chk("ooo planted duplicate kill is flagged: exactly 1 trade dropped by the lower bound", res["executable"]["subsets"]["drop_ooo_lower_bound"]["trades"] == res["executable"]["events_with_trade"] - 1, (res["executable"]["subsets"].get("drop_ooo_lower_bound", {}).get("trades"), res["executable"]["events_with_trade"]))
print("FAILS:", len(fails), fails); sys.exit(1 if fails else 0)
