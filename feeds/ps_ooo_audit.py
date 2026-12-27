#!/usr/bin/env python3
"""READ-ONLY audit of PandaScore CS2 low-latency samples: out-of-order messages, state regressions, how many scorer kills may be false, and the `latency` field.
usage: python3 -I feeds/ps_ooo_audit.py SAMPLEDIR [--inventory inventory.json] [--tour-map map.json] [--out result.json]
SAMPLEDIR = ps_sample_<match_id>.jsonl.gz (one CS2 match each, rows {match_id, recv_ns, payload, label, slug}), the same folder ps_kills_vs_pmcs2.py reads.
--inventory : P268 inventory.json; matches with paired=true form the SUBSET `paired` (the matches behind the 0.6c residual).
--tour-map  : {match_id: tournament name}; the capture rows carry NO tournament, so without it the latency table groups under "UNMAPPED".
Facts used (PandaScore reply 7 Dec 2026): updated_at = time PandaScore SENDS the message; messages can arrive out of order; `latency` = [{field, delay_ms}] relative to the fastest field.
DEFINITIONS (all per match, arrival = recv_ns order, same as the scorer audit_ps_inround.events):
  ua_inversion : message whose updated_at is older than the newest updated_at already received in the match (arrived late by send time).
  alive_rise   : same game_id and round_number as the previous message, a team's alive count goes UP (impossible in a round: a stale state arrived).
  score_fall / round_fall : round score or round_number goes DOWN inside a game.
  kill K       : scorer rule (alive count drops, same game and round). Level key = (game, round, victim team, alive count after).
  dup_level    : K whose level key was already counted by an earlier K = a kill counted twice (provably false).
  not_in_ref   : K whose level key never occurs when the same messages are re-ordered by updated_at (provably phantom under send-time order).
  after_regression : K in a round that already had an alive_rise/ua_inversion before it (baseline stale, kill timing or count doubtful).
  Kept kills = dedup(K, 15 s), exactly what the scorer uses. possibly_false LOWER bound = dup_level OR not_in_ref; UPPER bound = LOWER OR after_regression OR late message.
Every number printed here is a count over the files given; cite the run, output file and commit when relaying."""
import sys, os, re, json, gzip, glob, math, collections, calendar, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_ps_inround import events as scorer_events, dedup

TEAMS = ("home_team", "away_team")


def parse_ts(s):
    """ISO 8601 '2026-06-15T12:32:03.966841Z' -> epoch seconds (float) or None."""
    if not isinstance(s, str): return None
    m = re.match(r"(\d{4})-(\d\d)-(\d\d)[T ](\d\d):(\d\d):(\d\d)(\.\d+)?", s)
    if not m: return None
    t = calendar.timegm(tuple(int(x) for x in m.groups()[:6]) + (0, 0, 0))
    return t + (float(m.group(7)) if m.group(7) else 0.0)


def pct(xs, q):
    """nearest-rank percentile, q in 0..100; None if empty."""
    if not xs: return None
    s = sorted(xs); k = max(1, math.ceil(q / 100.0 * len(s)))
    return s[k - 1]


def alive_counts(p):
    cr = p.get("current_round") or {}; al = {}
    for tm in TEAMS:
        pl = (cr.get(tm) or {}).get("players") or []
        al[tm] = sum(bool(x.get("alive")) for x in pl) if pl else None
    return al


def snap(d):
    """per-message state; None if the message has no current_round/game_id (status-only message)."""
    p = d["payload"]; cr = p.get("current_round") or {}; gid = p.get("game_id")
    if gid is None or not cr: return None
    sc = ((p.get("home_team") or {}).get("score"), (p.get("away_team") or {}).get("score"))
    return dict(gid=gid, rnd=cr.get("round_number"), al=alive_counts(p), sc=sc, t=d["recv_ns"] / 1e9, ua=parse_ts(p.get("updated_at")))


def kills_of(snaps):
    """scorer rule on a snapshot list -> list of (t, fav_team, gid, rnd, level_key, idx). Mirrors audit_ps_inround.events K branch."""
    out = []; prev = None
    for i, c in enumerate(snaps):
        if prev and prev["gid"] == c["gid"] and prev["rnd"] == c["rnd"]:
            for tm in TEAMS:
                a, b = prev["al"][tm], c["al"][tm]
                if a is not None and b is not None and b < a:
                    out.append((c["t"], "away_team" if tm == "home_team" else "home_team", c["gid"], c["rnd"], (c["gid"], c["rnd"], tm, b), i))
        prev = c
    return out


def audit_match(msgs):
    """msgs: list of row dicts in ARRIVAL order. Returns a per-match dict of counts + the kept-kill flags."""
    rows = [d for d in msgs if isinstance(d.get("payload"), dict) and "recv_ns" in d]
    rows.sort(key=lambda d: d["recv_ns"])
    snaps = [s for s in (snap(d) for d in rows) if s]
    # parity with the scorer: same K list (time, team, game, round) as audit_ps_inround.events
    sk = [(e[0], e[2], e[3], e[4]) for e in scorer_events(rows) if e[1] == "K"]
    mk = [(k[0], k[1], k[2], k[3]) for k in kills_of(snaps)]
    parity = (sk == mk)
    res = dict(msgs=len(rows), state_msgs=len(snaps), parity_with_scorer=parity)
    # ua inversions + regressions
    newest = None; inv = set(); rise = set(); sfall = 0; rfall = 0; stale_rounds = set(); lag = []
    maxrnd = {}; prev = None
    for i, s in enumerate(snaps):
        if s["ua"] is not None:
            if newest is not None and s["ua"] < newest - 1e-9: inv.add(i); stale_rounds.add((s["gid"], s["rnd"]))
            newest = s["ua"] if newest is None else max(newest, s["ua"])
            lag.append(s["t"] - s["ua"])
        if prev and prev["gid"] == s["gid"]:
            if prev["rnd"] == s["rnd"]:
                for tm in TEAMS:
                    a, b = prev["al"][tm], s["al"][tm]
                    if a is not None and b is not None and b > a: rise.add(i); stale_rounds.add((s["gid"], s["rnd"]))
            if None not in prev["sc"] + s["sc"] and any(s["sc"][j] < prev["sc"][j] for j in (0, 1)): sfall += 1
            if prev["rnd"] is not None and s["rnd"] is not None and s["rnd"] < prev["rnd"]: rfall += 1
        prev = s
    res.update(ua_inversions=len(inv), alive_rises=len(rise), score_falls=sfall, round_falls=rfall,
               rise_without_ua_inversion=len([i for i in rise if i not in inv]), lag_s=lag)
    # reference: same snapshots ordered by updated_at (stable), same kill rule
    ref = sorted([s for s in snaps if s["ua"] is not None], key=lambda s: s["ua"])
    refkeys = set(k[4] for k in kills_of(ref))
    ks = kills_of(snaps)
    seen = set(); flags = []; reg_round = set(); stale_idx = inv | rise
    first_bad = {}   # (gid, rnd) -> earliest message index with a regression
    for i in sorted(stale_idx):
        key = (snaps[i]["gid"], snaps[i]["rnd"]); first_bad.setdefault(key, i)
    for k in ks:
        dup = k[4] in seen; seen.add(k[4])
        nir = (k[4] not in refkeys)
        afterreg = (k[2], k[3]) in first_bad and first_bad[(k[2], k[3])] <= k[5]
        late = (k[5] in inv) or ((k[5] - 1) in inv)
        flags.append(dict(t=k[0], dup=dup, not_in_ref=nir, after_reg=afterreg, late=late))
    res["kills_raw"] = len(ks); res["ref_kills"] = len(kills_of(ref))
    keep = dedup([(f["t"], "K", i) for i, f in enumerate(flags)])
    kept = [flags[e[2]] for e in keep]
    res["_flags"] = kept   # per kept kill: t, dup, not_in_ref, after_reg, late (used by ps_p270_recheck --ooo)
    res["kept"] = len(kept)
    res["kept_dup"] = sum(f["dup"] for f in kept); res["kept_not_in_ref"] = sum(f["not_in_ref"] for f in kept)
    res["kept_after_reg"] = sum(f["after_reg"] for f in kept); res["kept_late"] = sum(f["late"] for f in kept)
    res["kept_lower"] = sum(f["dup"] or f["not_in_ref"] for f in kept)
    res["kept_upper"] = sum(f["dup"] or f["not_in_ref"] or f["after_reg"] or f["late"] for f in kept)
    res["raw_dup"] = sum(f["dup"] for f in flags); res["raw_not_in_ref"] = sum(f["not_in_ref"] for f in flags)
    # latency field
    lat = collections.defaultdict(list); nlat = 0; maxd = []
    for d in rows:
        L = d["payload"].get("latency")
        if not isinstance(L, list): continue
        nlat += 1; mx = 0
        for x in L:
            if isinstance(x, dict) and isinstance(x.get("delay"), (int, float)) and x.get("field"):
                lat[x["field"]].append(x["delay"]); mx = max(mx, x["delay"])
        maxd.append(mx)
    res["msgs_with_latency"] = nlat; res["latency"] = dict(lat); res["latency_max"] = maxd
    return res


SUMKEYS = ["msgs", "state_msgs", "ua_inversions", "alive_rises", "score_falls", "round_falls", "rise_without_ua_inversion", "kills_raw", "ref_kills",
           "kept", "kept_dup", "kept_not_in_ref", "kept_after_reg", "kept_late", "kept_lower", "kept_upper", "raw_dup", "raw_not_in_ref", "msgs_with_latency"]


def summarise(per, tour=None):
    """per = {match_id: audit_match result}. Returns totals, match counts with any regression, latency tables per tournament."""
    tot = {k: sum(r[k] for r in per.values()) for k in SUMKEYS}
    tot["matches"] = len(per)
    tot["matches_with_ua_inversion"] = sum(r["ua_inversions"] > 0 for r in per.values())
    tot["matches_with_alive_rise"] = sum(r["alive_rises"] > 0 for r in per.values())
    tot["matches_with_any_regression"] = sum((r["ua_inversions"] + r["alive_rises"] + r["score_falls"] + r["round_falls"]) > 0 for r in per.values())
    tot["matches_with_latency"] = sum(r["msgs_with_latency"] > 0 for r in per.values())
    tot["parity_failures"] = [m for m, r in per.items() if not r["parity_with_scorer"]]
    lag = [x for r in per.values() for x in r["lag_s"]]
    tot["recv_minus_updated_at_s"] = dict(n=len(lag), p50=pct(lag, 50), p90=pct(lag, 90), p99=pct(lag, 99), min=min(lag) if lag else None)
    tabs = collections.defaultdict(lambda: dict(matches=0, msgs=0, msgs_with_latency=0, fields=collections.defaultdict(list), maxd=[]))
    for m, r in per.items():
        t = (tour or {}).get(str(m), "UNMAPPED"); g = tabs[t]
        g["matches"] += 1; g["msgs"] += r["msgs"]; g["msgs_with_latency"] += r["msgs_with_latency"]; g["maxd"] += r["latency_max"]
        for f, v in r["latency"].items(): g["fields"][f] += v
    out = {}
    for t, g in sorted(tabs.items()):
        def st(v): return dict(n=len(v), p50=pct(v, 50), p90=pct(v, 90), p99=pct(v, 99), share_nonzero=(sum(1 for x in v if x > 0) / len(v)) if v else None)
        out[t] = dict(matches=g["matches"], msgs=g["msgs"], msgs_with_latency=g["msgs_with_latency"], max_field_delay_ms=st(g["maxd"]),
                      fields={f: st(v) for f, v in sorted(g["fields"].items())})
    return tot, out


def load_sample(f):
    out = []
    try:
        with gzip.open(f, "rt") as fh:
            for l in fh:
                try: out.append(json.loads(l))
                except Exception: pass
    except (EOFError, OSError): pass
    return out


def run(sampledir, inventory=None, tour_map=None):
    per = {}
    for f in sorted(glob.glob(os.path.join(sampledir, "ps_sample_*.jsonl.gz"))):
        mid = re.search(r"ps_sample_(.+)\.jsonl\.gz", os.path.basename(f)).group(1)
        per[mid] = audit_match(load_sample(f))
    tour = json.load(open(tour_map)) if tour_map else None
    all_t, all_l = summarise(per, tour)
    res = dict(all=all_t, latency_by_tournament=all_l, per_match={m: {k: v for k, v in r.items() if k not in ("lag_s", "latency", "latency_max", "_flags")} for m, r in per.items()})
    if inventory:
        inv = json.load(open(inventory)); paired = set(str(m["match_id"]) for m in inv["matches"] if m.get("paired"))
        sub = {m: r for m, r in per.items() if m in paired}
        res["paired"], res["paired_latency_by_tournament"] = summarise(sub, tour)
        res["paired_matches_missing_from_samples"] = sorted(paired - set(per))
    return res


def show(tag, t):
    print("== %s: %d matches, %d messages (%d with state)" % (tag, t["matches"], t["msgs"], t["state_msgs"]))
    print("   ua_inversions %d (matches %d) | alive_rises %d (matches %d; %d without ua inversion) | score_falls %d | round_falls %d | any regression in %d matches"
          % (t["ua_inversions"], t["matches_with_ua_inversion"], t["alive_rises"], t["matches_with_alive_rise"], t["rise_without_ua_inversion"], t["score_falls"], t["round_falls"], t["matches_with_any_regression"]))
    print("   raw kills %d (ref by updated_at %d), raw dup_level %d, raw not_in_ref %d" % (t["kills_raw"], t["ref_kills"], t["raw_dup"], t["raw_not_in_ref"]))
    print("   KEPT kills (dedup 15 s) %d: dup %d, not_in_ref %d, after_regression %d, late %d => possibly false LOWER %d / UPPER %d"
          % (t["kept"], t["kept_dup"], t["kept_not_in_ref"], t["kept_after_reg"], t["kept_late"], t["kept_lower"], t["kept_upper"]))
    print("   recv - updated_at (s): %s | parity failures: %d" % (t["recv_minus_updated_at_s"], len(t["parity_failures"])))


def main(argv):
    if not argv: print(__doc__); return 2
    sd = argv[0]; inv = tm = out = None; i = 1
    while i < len(argv):
        if argv[i] == "--inventory": inv = argv[i + 1]
        elif argv[i] == "--tour-map": tm = argv[i + 1]
        elif argv[i] == "--out": out = argv[i + 1]
        i += 2
    res = run(sd, inv, tm)
    show("ALL", res["all"])
    if "paired" in res: show("PAIRED (matches behind the 0.6c)", res["paired"])
    print("latency (ms, relative to fastest field) by tournament, ALL matches:")
    for t, g in res["latency_by_tournament"].items():
        print("  %s: %d matches, %d/%d msgs carry latency; max-field p50/p90/p99 %s/%s/%s" % (t, g["matches"], g["msgs_with_latency"], g["msgs"], g["max_field_delay_ms"]["p50"], g["max_field_delay_ms"]["p90"], g["max_field_delay_ms"]["p99"]))
        for f, v in g["fields"].items(): print("      %-24s n=%d p50=%s p90=%s p99=%s nonzero=%s" % (f, v["n"], v["p50"], v["p90"], v["p99"], None if v["share_nonzero"] is None else round(v["share_nonzero"], 3)))
    if out: json.dump(res, open(out, "w"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
