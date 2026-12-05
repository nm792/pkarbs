#!/usr/bin/env python3
"""READ-ONLY inventory of the PandaScore trial data: what exists, what is corrupt, what pairs with Polymarket own-token books.
usage: python3 -I feeds/ps_trial_inventory.py RAWDIR [RAWDIR ...] --pm PMCS2DIR [--split OUTDIR] [--out inventory.json]
RAWDIR = folder(s) holding pandascore_YYYYMMDDHH.jsonl.gz (give the local one AND the box copy; same hour in two dirs = the larger readable one wins).
PMCS2DIR = markets.jsonl + books-YYYYMMDDHH.jsonl[.gz] (the CS2 recorder). Dota is listed but not paired (no Dota recorder layout is assumed).
--split OUTDIR writes ps_sample_<match_id>.jsonl.gz for every CS2 match (the SAMPLEDIR that ps_kills_vs_pmcs2.py reads), streaming, one match open at a time.
Every hour is read tolerantly: a truncated gzip keeps the rows read before the break and is flagged `truncated`. Nothing is deleted or moved.
Output: per-hour table, per-day summary, per-match table with `paired` = both teams' tokens have own-book rows inside the match window."""
import sys, os, re, gzip, json, glob, collections, calendar, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_ps_inround import norm, team_map

HOUR = re.compile(r"pandascore_(\d{10})\.jsonl(\.gz)?$")


def game_of(d):
    s = (str(d.get("slug", "")) + " " + str(d.get("label", ""))).lower()
    if "dota" in s: return "dota2"
    if "cs" in s or "counter" in s: return "cs2"
    return None


def read_hour(path):
    """tolerant read -> (rows, truncated). Rows are parsed dicts that carry match_id, recv_ns, payload."""
    rows = []; trunc = False
    try:
        with gzip.open(path, "rt") as f:
            for l in f:
                try: d = json.loads(l)
                except Exception: continue
                rows.append((l, d))
    except (EOFError, OSError, gzip.BadGzipFile) as e:
        trunc = True
    return rows, trunc


def pick_hours(rawdirs):
    """{hour: path}: the same hour in several dirs -> the one with more readable rows. Returns (chosen, all_candidates)."""
    cands = collections.defaultdict(list)
    for d in rawdirs:
        for p in glob.glob(os.path.join(d, "pandascore_*.jsonl*")):
            m = HOUR.search(os.path.basename(p))
            if m: cands[m.group(1)].append(p)
    chosen = {}; info = {}
    for h, ps in sorted(cands.items()):
        best = None
        for p in ps:
            rows, tr = read_hour(p)
            n = sum(1 for _, d in rows if d.get("kind") in (None, "status", "update") or "payload" in d)
            if best is None or n > best[1]: best = (p, n, tr, len(ps))
        chosen[h] = best[0]; info[h] = dict(path=best[0], rows=best[1], truncated=best[2], copies=best[3])
    return chosen, info


def scan(rawdirs, split_out=None):
    chosen, hinfo = pick_hours(rawdirs); matches = {}
    writers = {}
    for h, p in sorted(chosen.items()):
        rows, _ = read_hour(p)
        for l, d in rows:
            mid = d.get("match_id"); p_ = d.get("payload")
            if mid is None or not isinstance(p_, dict) or "recv_ns" not in d: continue
            g = game_of(d) or ("cs2" if "current_round" in p_ else None)
            if g is None: continue
            m = matches.setdefault((g, mid), dict(game=g, match_id=mid, label=d.get("label"), t0=d["recv_ns"] / 1e9, t1=d["recv_ns"] / 1e9, msgs=0, inround=0, hours=set(), hn=None, an=None))
            t = d["recv_ns"] / 1e9; m["t0"] = min(m["t0"], t); m["t1"] = max(m["t1"], t); m["msgs"] += 1; m["hours"].add(h)
            cr = p_.get("current_round") or {}
            if any((cr.get(tm) or {}).get("players") for tm in ("home_team", "away_team")): m["inround"] += 1
            if p_.get("home_team") and p_.get("away_team"):
                m["hn"] = p_["home_team"].get("team_name"); m["an"] = p_["away_team"].get("team_name")
            if split_out and g == "cs2":
                os.makedirs(split_out, exist_ok=True)
                fn = os.path.join(split_out, "ps_sample_%s.jsonl.gz" % mid)
                if fn not in writers:
                    if len(writers) >= 40:   # close old handles, reopen in append mode later (gzip members concatenate)
                        for w in writers.values(): w.close()
                        writers = {}
                    writers[fn] = gzip.open(fn, "at")
                writers[fn].write(l if l.endswith("\n") else l + "\n")
    for w in writers.values(): w.close()
    return hinfo, matches


def hour_start(h): return calendar.timegm(time.strptime(h, "%Y%m%d%H"))


def pair_matches(matches, pm_dir):
    """for each CS2 match: markets that name both teams (A2 team_map), each token's own-book row count inside [t0-120, t1+420]."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ps_kills_vs_pmcs2 import load_books
    cs = [m for m in matches.values() if m["game"] == "cs2" and m["hn"] and m["an"]]
    byday = collections.defaultdict(list)
    for m in cs: byday[time.strftime("%Y%m%d", time.gmtime(m["t0"]))].append(m)
    for day, ms in sorted(byday.items()):
        mk, books = load_books(pm_dir, min(m["t0"] for m in ms), max(m["t1"] for m in ms))
        for m in ms:
            m["pm_markets"] = 0; m["paired"] = False; m["pm_rows"] = 0
            for x in mk:
                q = x.get("q") or ""
                if not (norm(m["hn"]) in norm(q) and norm(m["an"]) in norm(q)): continue
                toks = x.get("tokens", [])
                if len(toks) != 2 or not team_map(x.get("outcomes") or [], m["hn"], m["an"]): continue
                m["pm_markets"] += 1
                n = [sum(1 for r in books[t].r if m["t0"] - 120 <= r[0] <= m["t1"] + 420) if t in books else 0 for t in toks]
                m["pm_rows"] += sum(n)
                if all(v > 0 for v in n): m["paired"] = True
    for m in matches.values():
        m.setdefault("pm_markets", None); m.setdefault("paired", None); m.setdefault("pm_rows", None)
    return matches


def summarise(hinfo, matches):
    days = collections.defaultdict(lambda: dict(hours=0, rows=0, truncated=0, cs2_matches=0, dota2_matches=0, cs2_paired=0, cs2_inround_matches=0))
    for h, i in hinfo.items():
        d = days[h[:8]]; d["hours"] += 1; d["rows"] += i["rows"]; d["truncated"] += int(i["truncated"])
    for m in matches.values():
        d = days[time.strftime("%Y%m%d", time.gmtime(m["t0"]))]
        d[m["game"] + "_matches"] += 1
        if m["game"] == "cs2":
            d["cs2_paired"] += int(bool(m["paired"])); d["cs2_inround_matches"] += int(m["inround"] > 0)
    return dict(sorted(days.items()))


def main(argv):
    raw = []; pm = None; split = None; out = None; i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--pm": pm = argv[i + 1]; i += 2
        elif a == "--split": split = argv[i + 1]; i += 2
        elif a == "--out": out = argv[i + 1]; i += 2
        else: raw.append(a); i += 1
    hinfo, matches = scan(raw, split)
    if pm: pair_matches(matches, pm)
    res = dict(hours=hinfo, days=summarise(hinfo, matches),
               matches=[dict(m, hours=sorted(m["hours"])) for m in sorted(matches.values(), key=lambda m: m["t0"])])
    res["totals"] = dict(hours=len(hinfo), truncated_hours=sum(int(i["truncated"]) for i in hinfo.values()),
                         cs2_matches=sum(m["game"] == "cs2" for m in matches.values()), cs2_with_inround=sum(m["game"] == "cs2" and m["inround"] > 0 for m in matches.values()),
                         cs2_paired=sum(bool(m["paired"]) for m in matches.values()), dota2_matches=sum(m["game"] == "dota2" for m in matches.values()),
                         first_hour=min(hinfo) if hinfo else None, last_hour=max(hinfo) if hinfo else None)
    print("DAY       hours rows     trunc cs2 cs2-inround cs2-paired dota2")
    for d, v in res["days"].items():
        print("%s %5d %8d %5d %3d %11d %10d %5d" % (d, v["hours"], v["rows"], v["truncated"], v["cs2_matches"], v["cs2_inround_matches"], v["cs2_paired"], v["dota2_matches"]))
    print(json.dumps(res["totals"]))
    if out: json.dump(res, open(out, "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    main(sys.argv[1:])
