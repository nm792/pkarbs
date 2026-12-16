#!/usr/bin/env python3
"""Pick, for each needed raw hour, the capture copy whose READABLE ROW COUNT equals the P268 inventory's recorded rows (the P982 rule), and link it into OUTDIR.
usage: python3 -I feeds/ps_pick_hours.py INVENTORY.json HOURS_FILE OUTDIR DIR [DIR ...]      (DIR = folders holding pandascore_YYYYMMDDHH.jsonl.gz; local raw and box copies)
Why: 'largest readable copy wins' (ps_trial_inventory default) no longer reproduces P268, because the box now holds NEWER copies with the same hour names (P982 README: 25 matches instead of 45).
Output: symlinks OUTDIR/pandascore_<hour>.jsonl.gz and one line per hour: MATCH (row count equals P268), MISMATCH (best copy rows differ: named) or MISSING. Read-only on the DIRs. Exit 1 if any hour is not MATCH."""
import sys, os, re, gzip, json


def readable_rows(path):
    n = 0
    try:
        with gzip.open(path, "rt") as f:
            try:
                for l in f:
                    try: json.loads(l); n += 1
                    except Exception: pass
            except EOFError: pass
    except OSError: return 0
    return n


def pick(inv_hours, hours, dirs):
    """-> {hour: (status, path|None, rows, wanted)}"""
    out = {}
    for h in hours:
        want = (inv_hours.get(h) or {}).get("rows"); best = None; cands = []
        for d in dirs:
            p = os.path.join(d, "pandascore_%s.jsonl.gz" % h)
            if os.path.exists(p): cands.append((p, readable_rows(p)))
        if not cands: out[h] = ("MISSING", None, 0, want); continue
        eq = [c for c in cands if want is not None and c[1] == want]
        if eq: out[h] = ("MATCH", eq[0][0], eq[0][1], want)
        else:
            b = max(cands, key=lambda c: c[1]); out[h] = ("MISMATCH", b[0], b[1], want)
    return out


def main(a):
    if len(a) < 4: print(__doc__); return 2
    inv = json.load(open(a[0]))["hours"]; hours = open(a[1]).read().split(); os.makedirs(a[2], exist_ok=True)
    res = pick(inv, hours, a[3:]); bad = 0
    for h, (st, p, n, w) in sorted(res.items()):
        print("%s %s rows=%s wanted=%s %s" % (h, st, n, w, p or ""))
        if p and st == "MATCH":
            dst = os.path.join(a[2], os.path.basename(p))
            if os.path.lexists(dst): os.remove(dst)
            os.symlink(p, dst)
        if st != "MATCH": bad += 1
    print("HOURS %d MATCH %d NOT_MATCH %d" % (len(hours), len(hours) - bad, bad)); return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
