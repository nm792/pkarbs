#!/usr/bin/env python3
"""Score an ODDIN (oddsin.gg) odds-change log against Polymarket own-token books: taker-only, executable, with fees and depth. Offline; NOT RUN until Sean's logs exist.
usage: python3 -I feeds/oddin_vs_pm_score.py ODDS_CSV PMDIR [--L 0.5] [--delay 1.0] [--usd 200] [--theta 0.03] [--nplacebo 20] [--matches-per-month N] [--out result.json]
ODDS_CSV  columns (header required): match_id,game,home,away,ts_ms,odds_home,odds_away[,kind]  one row per odds update, ts_ms = the time ODDIN sent/stamped the update (UTC, ms), decimal odds.
PMDIR     markets.jsonl + books-YYYYMMDDHH.jsonl[.gz] in the pmcs2 schema (rows {recv_ms, asset, bid, ask, bids[], asks[]}); either our own capture or the books Sean lines up, as long as they carry full own-token ladders.
EVENT     de-vigged home probability ph = (1/oh)/(1/oh + 1/oa). An event = ph moves by >= theta (default 0.03) from the previous row of the same match; favoured team = the one whose probability rose. One kept event per 15 s per match.
DECISION  recv = ts_ms + L (feed latency we would see; default 0.5 s, an ASSUMPTION until Sean states his delivery latency); buy the favoured team's OWN token at the ask ladder at recv + delay (CS2/Dota markets 1.0 s); exit at +15 s own bids; taker fee 0.05*p*(1-p) per share on both sides; $200 per trade walks the real ladder; depth is whatever the book rows hold.
SCORER    the unchanged P982 machinery (feeds/ps_p270_recheck.py): d_mid vs event-free placebo, executable net per share and per trade, per match. Bar (fixed before data): d_mid >= 0.3c, 95% lower bound > 0, above placebo max, executable net per share > 0.
SIZING    with --matches-per-month N (an input, never a default): $ per match, $ per month and the gap to the USD 25,000/month floor (about $833/day). The $2,000/day cap (R-034) is stated beside it: net $833/day on $2,000/day deployed needs +41.7% per $ per day."""
import sys, os, re, json, csv, random, statistics as st, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ps_p270_recheck as P
from ps_death_signal import verdict

FLOOR_USD_MONTH = 25000.0; CAP_DAY = 2000.0


def devig(oh, oa):
    a, b = 1.0 / oh, 1.0 / oa
    return a / (a + b)


def read_odds(path):
    by = collections.defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            try: by[r["match_id"]].append(dict(t=float(r["ts_ms"]) / 1000.0, ph=devig(float(r["odds_home"]), float(r["odds_away"])), home=r["home"], away=r["away"], game=r.get("game", "")))
            except Exception: continue
    for v in by.values(): v.sort(key=lambda x: x["t"])
    return by


def events_of(rows, theta, L):
    """-> list of (t_recv, fav_team, game_no=1, round=0)."""
    out = []; prev = None
    for r in rows:
        if prev is not None and abs(r["ph"] - prev["ph"]) >= theta:
            out.append((r["t"] + L, "home_team" if r["ph"] > prev["ph"] else "away_team", 1, 0))
        prev = r
    return out


def prep_factory(odds, theta, L):
    def prep(sd, mk, keep_rows=False):
        out = []
        for mid, rows in sorted(odds.items()):
            K = events_of(rows, theta, L); kept = P.keep15(K)
            mkt = P.map_tokens(mk, rows[0]["home"], rows[0]["away"], False)
            out.append(dict(id=mid, rows=None, hn=rows[0]["home"], an=rows[0]["away"], K=K, kept=kept, E=[], ordn={1: 1}, midgame=False,
                            t0=rows[0]["t"], t1=rows[-1]["t"] + 60.0, mk=mkt))
        return out
    return prep


def score(odds_csv, pmdir, L=0.5, delay=1.0, usd=200.0, theta=0.03, nplacebo=20, matches_per_month=None):
    odds = read_odds(odds_csv); orig = P.prepare
    try:
        P.prepare = prep_factory(odds, theta, L)
        M, jobs, bo = P.run(odds_csv, pmdir, L, delay, usd, nplacebo, False)
        res = P.report(M, jobs, bo, L, delay, usd)
    finally:
        P.prepare = orig
    v, why = verdict(res); res["verdict"] = dict(result=v, why=why)
    ex = res.get("executable", {}); n_m = len(M)
    if ex.get("events_with_trade") and n_m:
        per_match = ex["total_pnl_usd_all"] / n_m
        sz = dict(matches_scored=n_m, trades=ex["events_with_trade"], pnl_usd_total=ex["total_pnl_usd_all"], usd_per_match=per_match, window_days=ex.get("window_days"),
                  cap_note="$%.0f/day cap: net $833/day needs %.1f%% per $ per day on a fully deployed cap" % (CAP_DAY, 100 * (FLOOR_USD_MONTH / 30.0) / CAP_DAY))
        if matches_per_month:
            sz.update(matches_per_month=matches_per_month, usd_per_month=per_match * matches_per_month, floor_usd_per_month=FLOOR_USD_MONTH, gap_to_floor=per_match * matches_per_month - FLOOR_USD_MONTH,
                      breakeven_usd_per_match=FLOOR_USD_MONTH / matches_per_month)
        res["sizing"] = sz
    return res


def main(a):
    if len(a) < 2: print(__doc__); return 2
    g = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    r = score(a[0], a[1], g("--L", 0.5), g("--delay", 1.0), g("--usd", 200.0), g("--theta", 0.03), g("--nplacebo", 20), g("--matches-per-month", None) if "--matches-per-month" in a else None)
    print(json.dumps({k: r[k] for k in ("verdict", "sizing", "decomposition") if k in r}, indent=1, default=str))
    if "--out" in a: json.dump(r, open(a[a.index("--out") + 1], "w"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
