#!/usr/bin/env python3
"""No-model replacement for the Reviewer watcher (PK arbs). Stdlib only, no network except git.
Reads reviewer/<proj>/OUTBOX.md + INBOX.md, DECISION-*.md files and reviewer/OPEN-ORDERS.md in a clone
on branch `reviewer`, and writes a one-line digest to it/WATCH-DIGEST.md (committed + pushed only
when the digest CHANGES, so cron every 5 min does not spam commits).
Usage: watch_digest.py --repo /root/pkarbs-watch [--proj pkarbs] [--state FILE] [--no-fetch] [--no-push]
"""
import argparse, glob, hashlib, json, os, re, subprocess, sys, time

IGNORE_UNACKED = {"R-001", "R-002", "R-046"}  # known false positives, no INBOX row by design (HANDOVER-watcher-2026-12-07)
ROW = re.compile(r"^\|\s*((?:R|P)-[0-9A-Za-z-]+)\s*\|([^|]*)\|([^|]*)\|")


def rows(path):
    """last row per ID -> (utc, status, full_line_hash)"""
    out = {}
    if not os.path.exists(path):
        return out
    for ln in open(path, encoding="utf-8", errors="replace"):
        m = ROW.match(ln)
        if m:
            out[m.group(1)] = (m.group(2).strip(), m.group(3).strip(), hashlib.sha1(ln.encode()).hexdigest()[:10])
    return out


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:10] if os.path.exists(path) else "none"


def compute(repo, proj, prev):
    out = rows(os.path.join(repo, "reviewer", proj, "OUTBOX.md"))
    inbox = rows(os.path.join(repo, "reviewer", proj, "INBOX.md"))
    unacked = sorted(i for i in out if i.startswith("R-") and i not in inbox and i not in IGNORE_UNACKED and out[i][1].lower() != "answered")
    dec = {}
    for pat in ("reviewer/DECISION-*.md", "it/DECISION-*.md", "reviewer/*/DECISION-*.md", "it/*/DECISION-*.md"):
        for f in glob.glob(os.path.join(repo, pat)):
            dec[os.path.relpath(f, repo)] = sha(f)
    oo = sha(os.path.join(repo, "reviewer", "OPEN-ORDERS.md"))
    cur = {"outbox": {i: v[2] for i, v in out.items()}, "decisions": dec, "open_orders": oo}
    new_rows = sorted(i for i, h in cur["outbox"].items() if prev and prev.get("outbox", {}).get(i) != h)
    new_dec = sorted(f for f, h in dec.items() if prev and prev.get("decisions", {}).get(f) != h)
    oo_changed = bool(prev) and prev.get("open_orders") != oo
    return cur, unacked, new_rows, new_dec, oo_changed


def digest(unacked, out_status, new_rows, new_dec, oo_changed, head):
    p = []
    p.append("UNACKED: " + (", ".join(f"{i}({out_status[i]})" for i in unacked) or "none"))
    p.append("OUTBOX new/changed: " + (", ".join(new_rows) or "none"))
    p.append("DECISION new/changed: " + (", ".join(new_dec) or "none"))
    p.append("OPEN-ORDERS: " + ("CHANGED" if oo_changed else "unchanged"))
    return f"reviewer@{head} | " + " | ".join(p)


def git(repo, *a, check=True):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=check)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--proj", default="pkarbs")
    ap.add_argument("--state", default=None)
    ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args(argv)
    repo = a.repo
    state = a.state or os.path.join(repo, ".watch_state.json")
    if not a.no_fetch:
        git(repo, "fetch", "-q", "origin", "reviewer")
        git(repo, "checkout", "-q", "reviewer")
        git(repo, "reset", "-q", "--hard", "origin/reviewer")
    prev = json.load(open(state)) if os.path.exists(state) else None
    cur, unacked, new_rows, new_dec, oo = compute(repo, a.proj, prev)
    status = {i: v[1] for i, v in rows(os.path.join(repo, "reviewer", a.proj, "OUTBOX.md")).items()}
    head = git(repo, "rev-parse", "--short=10", "HEAD").stdout.strip()
    line = digest(unacked, status, new_rows, new_dec, oo, head)
    # change key excludes head sha and timestamp so only real changes commit
    key = line.split(" | ", 1)[1]
    last = prev.get("last_key") if prev else None
    cur["last_key"] = key
    # an item is "new" only for the run that sees it; persist the previous state when digest key is unchanged
    out_path = os.path.join(repo, "it", "WATCH-DIGEST.md")
    changed = key != last or not os.path.exists(out_path)
    # keep showing last non-empty event until the next change, so a 5-min mirror cannot miss it
    if changed:
        body = ("# WATCH-DIGEST (no model, reviewer/pkarbs/watch-digest/watch_digest.py, written only when it changes)\n\n"
                f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())} | {line}\n")
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        open(out_path, "w").write(body)
    json.dump(cur, open(state, "w"))
    print(("CHANGED " if changed else "same ") + line)
    if changed and not a.no_push:
        git(repo, "add", "it/WATCH-DIGEST.md")
        if git(repo, "diff", "--cached", "--quiet", check=False).returncode:
            git(repo, "commit", "-q", "-m", "WATCH-DIGEST update (no model, watch_digest.py)")
            for n in range(4):
                if git(repo, "push", "-q", "origin", "HEAD:reviewer", check=False).returncode == 0:
                    break
                git(repo, "pull", "-q", "--rebase", "origin", "reviewer", check=False)
                time.sleep(2 ** n)
            else:
                print("PUSH FAILED", file=sys.stderr)
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
