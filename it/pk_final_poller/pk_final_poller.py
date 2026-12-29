#!/usr/bin/env python3
"""pk_final_poller: READ-ONLY timestamp poller for published finals. No orders, no keys, no signing, no writes outside --out.

Purpose (PK goal): measure print-to-us (ms from the official publish/final to our process first seeing it) so print-to-book and
stale-ask windows are measured, not assumed. Plan: PLAN-latency-final-release-48h-2026-12-29 (Nick approved 29 Dec 04:31Z; poller go 14:45Z).

Targets file (JSON): {"targets":[{"name","url","kind":"espn"|"hash","interval_ms":int}], "start_utc","end_utc"}
 kind espn: scoreboard JSON; logs a TRANSITION line whenever any event's status state (pre/in/post), completed flag, period or score changes.
 kind hash: any page; new_flag = SHA-256 of body differs from previous poll of that target.
Every poll line (JSONL): t_req_ns (UTC ns at request start), t_fb_ns (UTC ns when response headers arrive = first byte), status, bytes, sha256, new_flag, etag.
Rules: honest user agent; interval never below 1000 ms unless --min-ms is lowered by IT after reading the site's terms; on 403/429/challenge stop that target; no retry storm.
"""
import argparse, hashlib, http.client, json, os, ssl, subprocess, sys, threading, time, urllib.parse
from datetime import datetime, timezone

UA = "pk-research-poller/1 (read-only timestamp log; contact: IT)"

def now_ns():
    return time.time_ns()

def parse_utc(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc).timestamp()

def espn_state(body):
    """event id -> compact state tuple; tolerant of missing keys."""
    out = {}
    try:
        j = json.loads(body)
    except Exception:
        return None
    for e in j.get("events", []):
        st = (e.get("status") or {})
        ty = st.get("type") or {}
        comp = (e.get("competitions") or [{}])[0]
        score = ",".join(str(c.get("score")) for c in comp.get("competitors", []))
        out[str(e.get("id"))] = {
            "name": e.get("shortName"), "state": ty.get("state"), "completed": ty.get("completed"),
            "detail": ty.get("detail"), "period": st.get("period"), "clock": st.get("displayClock"), "score": score}
    return out

def transitions(prev, cur):
    """list of (event_id, old, new) for state/completed/period/score changes (clock and detail alone are not transitions)."""
    res = []
    if prev is None or cur is None:
        return res
    for eid, c in cur.items():
        p = prev.get(eid)
        if p is None:
            res.append((eid, None, c))
            continue
        if any(p[k] != c[k] for k in ("state", "completed", "period", "score")):
            res.append((eid, p, c))
    return res

class Target(threading.Thread):
    def __init__(self, t, out_dir, start, end, min_ms, fresh):
        super().__init__(daemon=True)
        self.t, self.start_s, self.end_s, self.fresh = t, start, end, fresh
        self.interval = max(int(t.get("interval_ms", 1000)), min_ms) / 1000.0
        self.path = os.path.join(out_dir, "%s.jsonl" % t["name"])
        self.prev_hash, self.prev_state, self.conn, self.stop = None, None, None, False
        u = urllib.parse.urlsplit(t["url"]); self.host = u.netloc; self.rel = u.path + ("?" + u.query if u.query else "")
        self.etag = None; self.polls = 0

    def log(self, f, d):
        f.write(json.dumps(d, separators=(",", ":")) + "\n"); f.flush()

    def connect(self):
        self.conn = http.client.HTTPSConnection(self.host, timeout=10, context=ssl.create_default_context())

    def run(self):
        with open(self.path, "a") as f:
            while not self.stop and time.time() < self.start_s:
                time.sleep(min(1, self.start_s - time.time()))
            nxt = time.time()
            while not self.stop and time.time() < self.end_s:
                if self.fresh or self.conn is None:
                    self.connect()
                hdr = {"User-Agent": UA, "Accept": "*/*", "Accept-Encoding": "identity"}
                if self.etag: hdr["If-None-Match"] = self.etag
                t_req = now_ns(); status = None; body = b""; t_fb = None; err = None
                try:
                    self.conn.request("GET", self.rel, headers=hdr)
                    r = self.conn.getresponse(); t_fb = now_ns(); status = r.status
                    body = r.read(); et = r.getheader("ETag")
                    if et: self.etag = et
                    if self.fresh: self.conn.close()
                except Exception as ex:
                    err = repr(ex)[:120]; self.conn = None
                h = hashlib.sha256(body).hexdigest() if body else None
                new_flag = (h is not None and self.prev_hash is not None and h != self.prev_hash)
                if h: self.prev_hash = h
                self.polls += 1
                self.log(f, {"t_req_ns": t_req, "t_fb_ns": t_fb, "name": self.t["name"], "status": status, "bytes": len(body),
                             "sha256": h, "new_flag": new_flag, "etag": self.etag, "err": err})
                if status in (403, 429) or (body and b"captcha" in body[:4000].lower()):
                    self.log(f, {"t_req_ns": t_req, "name": self.t["name"], "STOP": "status %s or challenge; target stopped, no retry" % status}); return
                if self.t.get("kind") == "espn" and status == 200:
                    cur = espn_state(body)
                    for eid, old, new in transitions(self.prev_state, cur):
                        self.log(f, {"TRANSITION": eid, "t_req_ns": t_req, "t_fb_ns": t_fb, "name": self.t["name"], "old": old, "new": new})
                    if cur is not None: self.prev_state = cur
                nxt += self.interval
                d = nxt - time.time()
                if d > 0: time.sleep(d)
                else: nxt = time.time()

def chrony():
    try:
        return subprocess.run(["chronyc", "tracking"], capture_output=True, text=True, timeout=5).stdout.strip()
    except Exception as ex:
        return "chronyc unavailable: %r" % ex

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--targets", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--min-ms", type=int, default=1000); ap.add_argument("--fresh", action="store_true", help="fresh connection per poll")
    ap.add_argument("--dry", type=int, default=0, help="dry: run N seconds from now, ignore window, then exit")
    a = ap.parse_args(argv)
    cfg = json.load(open(a.targets)); os.makedirs(a.out, exist_ok=True)
    start, end = parse_utc(cfg["start_utc"]), parse_utc(cfg["end_utc"])
    if a.dry: start, end = time.time(), time.time() + a.dry
    open(os.path.join(a.out, "chrony_start.txt"), "w").write("%s\n%s\n" % (datetime.now(timezone.utc).isoformat(), chrony()))
    ts = [Target(t, a.out, start, end, a.min_ms, a.fresh) for t in cfg["targets"]]
    for t in ts: t.start()
    for t in ts: t.join()
    open(os.path.join(a.out, "chrony_end.txt"), "w").write("%s\n%s\n" % (datetime.now(timezone.utc).isoformat(), chrony()))
    print(json.dumps({t.t["name"]: t.polls for t in ts}))

if __name__ == "__main__":
    main()
