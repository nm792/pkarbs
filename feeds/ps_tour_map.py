#!/usr/bin/env python3
"""Build {match_id: "League / Tournament (tier X)"} for ps_ooo_audit.py --tour-map. The capture rows carry no tournament, so it is fetched once per match from
GET https://api.pandascore.co/matches/{id} (REST, not the feed). Token only from env PANDASCORE_TOKEN (never printed, never written).
usage: PANDASCORE_TOKEN=... python3 -I feeds/ps_tour_map.py SAMPLEDIR OUT.json
Unfetchable matches are written as "UNKNOWN (http <code>)" so the audit shows the gap instead of hiding it. Sleeps 0.3 s between calls (357 matches ~ 2 min)."""
import sys, os, re, json, glob, time, urllib.request, urllib.error


def label_of(m):
    lg = (m.get("league") or {}).get("name") or "?"; tn = (m.get("tournament") or {}).get("name") or "?"
    tier = (m.get("tournament") or {}).get("tier") or "?"
    return "%s / %s (tier %s)" % (lg, tn, tier)


def fetch(mid, token):
    req = urllib.request.Request("https://api.pandascore.co/matches/%s" % mid, headers={"Authorization": "Bearer " + token})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return json.load(r), 200
    except urllib.error.HTTPError as e: return None, e.code
    except Exception: return None, 0


def build(ids, getter, sleep=0.0):
    out = {}
    for mid in ids:
        m, code = getter(mid)
        out[str(mid)] = label_of(m) if m else "UNKNOWN (http %s)" % code
        if sleep: time.sleep(sleep)
    return out


def main(argv):
    sd, out = argv[0], argv[1]; tok = os.environ.get("PANDASCORE_TOKEN")
    if not tok: print("PANDASCORE_TOKEN not set"); return 2
    ids = sorted(re.search(r"ps_sample_(.+)\.jsonl\.gz", f).group(1) for f in glob.glob(os.path.join(sd, "ps_sample_*.jsonl.gz")))
    res = build(ids, lambda i: fetch(i, tok), 0.3)
    json.dump(res, open(out, "w"), indent=1); print("wrote %d, unknown %d" % (len(res), sum(v.startswith("UNKNOWN") for v in res.values()))); return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
