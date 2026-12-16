#!/usr/bin/env python3
"""DEATH-COUNTER kill signal for PandaScore CS2 + cross-check against alive/kills. Read-only, offline.
usage: python3 -I feeds/ps_death_signal.py SAMPLEDIR PMCS2DIR [--L 0.5] [--delay 1.0] [--usd 200] [--nplacebo 20] [--arms alive,death,death_only] [--out result.json]
       python3 -I feeds/ps_death_signal.py --probe-raw RAWDIR [HOURS_FILE]   (no sample rebuild: reads raw capture hours; prints where `deaths` sits and how many messages carry it)
       python3 -I feeds/ps_death_signal.py --probe SAMPLEDIR       (field coverage only: where `deaths` sits, how many messages carry it; run this FIRST)
Same scorer, same pre-set rules and same inputs as P982 (feeds/ps_p270_recheck.py, verdict 395b2f4ca0): this file only swaps WHICH events are scored.
Arms (each scored by ps_p270_recheck.run/report, nothing else changes):
  alive      : P982 events (alive count drops, same game+round, keep one per 15 s)                       -> must reproduce P982 (d_mid +0.09c)
  death      : team death counter (sum of players[].deaths, cumulative, delay 0) rises above the highest value already seen in that game -> kill by the other team; keep one per 15 s
  death_only : death events with NO alive-drop kill by the same favoured team within MATCH_S seconds = what the death counter sees and the kill signal missed (the only part that can ADD information)
Death events use a running maximum per (game, team): a late/stale message (counter lower than the max) can never create or repeat a kill, and is counted as a regression.
Cross-check (per match): deaths_regress, alive_rise, death_without_alive, alive_without_death, matched pairs, lead of the death message over the alive message.
PRE-SET VERDICT (same bar as P982): PASS only if d_mid mean >= 0.3c AND its 95% lower bound > 0 AND above the placebo range AND executable net per share > 0; otherwise FAIL. death_only is judged on the same bar.
`deaths` location in the payload is tried in this order: current_round.<team>.players[].deaths, <team>.players[].deaths, current_round.<team>.deaths, <team>.deaths. If NO message carries it the arm is reported UNAVAILABLE (never 0)."""
import sys, os, re, json, gzip, glob, random, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ps_p270_recheck as P

TEAMS = ("home_team", "away_team")
MATCH_S = 2.0          # a death event and an alive kill by the same favoured team within this many seconds are the same kill
BAR_D_MID_C = 0.3


def _num(x):
    return x if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def team_deaths(p, tm):
    """cumulative deaths of one team in a message, or None if the message does not carry them for every player."""
    cr = p.get("current_round") or {}
    for node in (cr.get(tm) or {}, p.get(tm) or {}):
        pl = node.get("players")
        if isinstance(pl, list) and pl:
            v = [_num(x.get("deaths")) for x in pl if isinstance(x, dict)]
            if v and None not in v: return sum(v)
        t = _num(node.get("deaths"))
        if t is not None: return t
    return None


def snaps(rows):
    """per message in arrival order: time, game, round, alive counts (as P.snaps_of), team deaths, send time."""
    out = []
    for d in sorted((r for r in rows if isinstance(r.get("payload"), dict) and "recv_ns" in r), key=lambda r: r["recv_ns"]):
        p = d["payload"]; cr = p.get("current_round") or {}; g = p.get("game_id")
        if g is None or not cr: continue
        al = {}
        for tm in TEAMS:
            pl = (cr.get(tm) or {}).get("players") or []
            al[tm] = sum(1 for x in pl if x.get("alive")) if pl else None
        out.append(dict(t=d["recv_ns"] / 1e9, g=g, r=cr.get("round_number"), al=al, dt={tm: team_deaths(p, tm) for tm in TEAMS}))
    return out


def probe(rows):
    n = sum(1 for r in rows if isinstance(r.get("payload"), dict) and (r["payload"].get("current_round") or {}) and r["payload"].get("game_id") is not None)
    s = snaps(rows); k = sum(1 for c in s if c["dt"]["home_team"] is not None and c["dt"]["away_team"] is not None)
    return dict(round_messages=n, with_deaths=k)


def find_key_path(o, key="deaths", path=""):
    """JSON path of the first occurrence of `key` anywhere in a payload (lists as [0]); None if absent."""
    if isinstance(o, dict):
        for k, v in o.items():
            if k == key: return path + "." + k
            r = find_key_path(v, key, path + "." + k)
            if r: return r
    elif isinstance(o, list):
        for i, v in enumerate(o[:6]):
            r = find_key_path(v, key, path + "[%d]" % i)
            if r: return r
    return None


def probe_raw(files, hours=None):
    """read RAW capture hours (pandascore_YYYYMMDDHH.jsonl.gz, one line per message) directly: no sample rebuild needed.
    -> dict(files, rows, cs2_round_messages, with_deaths_parsed, with_deaths_anywhere, first_path, first_message_sample_keys)"""
    out = dict(files=0, rows=0, cs2_round_messages=0, with_deaths_parsed=0, with_deaths_anywhere=0, first_path=None, unreadable=[])
    for f in files:
        m = re.search(r"pandascore_(\d{10})", os.path.basename(f))
        if hours and (not m or m.group(1) not in hours): continue
        out["files"] += 1
        try:
            with gzip.open(f, "rt") as fh:
                for l in fh:
                    try: r = json.loads(l)
                    except Exception: continue
                    out["rows"] += 1; p = r.get("payload")
                    if not isinstance(p, dict) or not (p.get("current_round") or {}) or p.get("game_id") is None: continue
                    out["cs2_round_messages"] += 1
                    if all(team_deaths(p, tm) is not None for tm in TEAMS): out["with_deaths_parsed"] += 1
                    pth = find_key_path(p)
                    if pth:
                        out["with_deaths_anywhere"] += 1
                        if out["first_path"] is None: out["first_path"] = pth
        except (EOFError, OSError): out["unreadable"].append(os.path.basename(f))
    return out


def death_events(sn):
    """-> (events, regressions). event = (t, favoured_team, game, round). Running max per (game, team); counter rises above the max = kills by the other team."""
    mx = {}; ev = []; reg = 0
    for c in sn:
        for tm, other in (("home_team", "away_team"), ("away_team", "home_team")):
            v = c["dt"][tm]
            if v is None: continue
            key = (c["g"], tm); m = mx.get(key)
            if m is None: mx[key] = v; continue          # first sight of the game: baseline only (a mid-game join must not invent kills)
            if v > m:
                ev.append((c["t"], other, c["g"], c["r"])); mx[key] = v
            elif v < m:
                reg += 1
    return ev, reg


def crosscheck(sn, K, DK, regress):
    """K = alive-drop kills (P.kills_and_round_ends), DK = death events. Pairs by favoured team, game, |dt| <= MATCH_S (greedy, nearest)."""
    used = set(); matched = 0; leads = []; only_death = []
    for e in DK:
        best = None
        for i, k in enumerate(K):
            if i in used or k[1] != e[1] or k[2] != e[2]: continue
            dt = e[0] - k[0]
            if abs(dt) <= MATCH_S and (best is None or abs(dt) < abs(best[1])): best = (i, dt)
        if best: used.add(best[0]); matched += 1; leads.append(best[1])
        else: only_death.append(e)
    alive_rise = 0; prev = None
    for c in sn:
        if prev and prev["g"] == c["g"] and prev["r"] == c["r"]:
            for tm in TEAMS:
                a, b = prev["al"][tm], c["al"][tm]
                if a is not None and b is not None and b > a: alive_rise += 1
        prev = c
    return dict(alive_kills=len(K), death_events=len(DK), matched=matched, death_without_alive=len(only_death), alive_without_death=len(K) - len(used),
                deaths_regress=regress, alive_rise=alive_rise,
                death_minus_alive_s_median=(st.median(leads) if leads else None)), only_death


def prep(sd, mk, arm, keep_rows=False, stats=None):
    """drop-in for P.prepare: same match dicts, `kept` = the arm's events. Rows are released at once (memory)."""
    import glob as _g
    out = []
    for f in sorted(_g.glob(os.path.join(sd, "ps_sample_*.jsonl.gz"))):
        rows = []
        try:
            with gzip.open(f, "rt") as fh:
                for l in fh:
                    try: rows.append(json.loads(l))
                    except Exception: pass
        except (EOFError, OSError): pass
        if not rows: continue
        p0 = next((r["payload"] for r in reversed(rows) if isinstance(r.get("payload"), dict) and r["payload"].get("home_team") and r["payload"].get("away_team")), None)
        if not p0: continue
        hn = p0["home_team"].get("team_name"); an = p0["away_team"].get("team_name")
        sn_a = P.snaps_of(rows); K, E = P.kills_and_round_ends(sn_a)
        sn = snaps(rows); DK, reg = death_events(sn); cc, only = crosscheck(sn, K, DK, reg)
        ordn, midg = P.ordinals(rows); ts = [r["recv_ns"] / 1e9 for r in rows if "recv_ns" in r]
        mid_id = re.search(r"ps_sample_(.+)\.jsonl\.gz", os.path.basename(f)).group(1)
        mkt = P.map_tokens(mk, hn, an, midg)
        has = any(c["dt"]["home_team"] is not None for c in sn)
        if stats is not None:
            stats[mid_id] = dict(cc, has_deaths=has, paired=bool(mkt))
        ev = {"alive": K, "death": DK, "death_only": only}[arm]
        out.append(dict(id=mid_id, rows=None, hn=hn, an=an, K=K, kept=P.keep15(ev), E=E, ordn=ordn, midgame=midg, t0=min(ts), t1=max(ts), mk=mkt))
        del rows
    return out


def verdict(res):
    """pre-set bar. returns (PASS|FAIL|UNAVAILABLE, reason)."""
    if not res or not res.get("decomposition", {}).get("d_mid_c", {}).get("n"): return "UNAVAILABLE", "no scored events"
    d = res["decomposition"]; dm = d["d_mid_c"]; ex = res["executable"].get("net_c_per_share_all", {})
    lo = (dm.get("ci95") or [None])[0]; pr = d.get("placebo_d_mid_range_c") or [0, 0]
    ok = dm["mean"] >= BAR_D_MID_C and lo is not None and lo > 0 and dm["mean"] > pr[1] and ex.get("mean", -1) > 0
    return ("PASS" if ok else "FAIL"), "d_mid %.3fc (lower %s, placebo max %.3fc, bar %.1fc), executable net %s c/share" % (dm["mean"], lo, pr[1], BAR_D_MID_C, ex.get("mean"))


def run_arms(sd, pd, arms, L, delay, usd, npl):
    result = {}; stats = {}; orig = P.prepare
    try:
        for arm in arms:
            P.prepare = (lambda a: lambda s, m, keep_rows=True: prep(s, m, a, stats=stats))(arm)
            try:
                M, jobs, bo = P.run(sd, pd, L, delay, usd, npl, False)
                res = P.report(M, jobs, bo, L, delay, usd)
            except ValueError:      # no matches with events and markets for this arm (max()/min() of empty)
                result[arm] = dict(kept_kills=0, verdict=dict(result="UNAVAILABLE", why="no scored events for this arm")); continue
            v, why = verdict(res); res["verdict"] = dict(result=v, why=why, bar="d_mid>=0.3c, 95% lower>0, above placebo max, executable net>0"); result[arm] = res
    finally:
        P.prepare = orig
    agg = {}
    for k in ("alive_kills", "death_events", "matched", "death_without_alive", "alive_without_death", "deaths_regress", "alive_rise"):
        agg[k] = sum(s[k] for s in stats.values())
    agg["matches"] = len(stats); agg["matches_with_deaths_field"] = sum(1 for s in stats.values() if s["has_deaths"])
    result["crosscheck_all_matches"] = agg
    return result


def main(a):
    if len(a) < 1: print(__doc__); return 2
    if a[0] == "--probe-raw":      # usage: --probe-raw RAWDIR [HOURS_FILE]  (HOURS_FILE: one YYYYMMDDHH per line)
        hrs = set(open(a[2]).read().split()) if len(a) > 2 else None
        print(json.dumps(probe_raw(sorted(glob.glob(os.path.join(a[1], "pandascore_*.jsonl.gz"))), hrs))); return 0
    if a[0] == "--probe":
        tot = dict(matches=0, with_deaths_matches=0, round_messages=0, with_deaths=0)
        for f in sorted(glob.glob(os.path.join(a[1], "ps_sample_*.jsonl.gz"))):
            try: rows = [json.loads(l) for l in gzip.open(f, "rt")]
            except Exception: continue
            p = probe(rows); tot["matches"] += 1; tot["round_messages"] += p["round_messages"]; tot["with_deaths"] += p["with_deaths"]; tot["with_deaths_matches"] += p["with_deaths"] > 0
        print(json.dumps(tot)); return 0
    g = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    arms = g("--arms", "alive,death,death_only").split(",")
    res = run_arms(a[0], a[1], arms, g("--L", 0.5), g("--delay", 1.0), g("--usd", 200.0), g("--nplacebo", 20))
    for k in arms: print(k, res[k]["verdict"])
    print("crosscheck", json.dumps(res["crosscheck_all_matches"]))
    if "--out" in a: json.dump(res, open(a[a.index("--out") + 1], "w"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
