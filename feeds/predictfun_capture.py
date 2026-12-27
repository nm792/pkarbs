#!/usr/bin/env python3
"""Read-only predict.fun vs Polymarket capture. NO ORDERS: only GET (predict) and public GET/POST-books (Polymarket).
Key from env PREDICT_API_KEY (never printed, never written). Output dir gets markets.json, pf_books.jsonl.gz, pm_books.jsonl.gz,
health.json. Usage: predictfun_capture.py OUTDIR [--hours 24] [--period 2.0] [--max-markets 300] [--preflight]
Run in-process lock: OUTDIR/.lock (flock); a second copy refuses."""
import argparse, fcntl, gzip, json, os, sys, time, urllib.request, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predictfun_lib as L

PF = "https://api.predict.fun/v1"
GAMMA = "https://gamma-api.polymarket.com"
CLOB = "https://clob.polymarket.com"

UA = "pkarbs-readonly/1.0"   # Cloudflare error 1010 blocks urllib's default UA on api.predict.fun (403); an honest custom UA gets 401/200

def http(url, headers=None, data=None, timeout=15):
    h = {"User-Agent": UA}
    h.update(headers or {})
    req = urllib.request.Request(url, headers=h, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def pf_get(path, key, params=None):
    q = ("?" + urllib.parse.urlencode(params, doseq=True)) if params else ""
    return http(PF + path + q, {"x-api-key": key, "Accept": "application/json"})

def discover(key, max_markets):
    mk, after = [], None
    while True:
        p = {"first": 100, "status": "OPEN", "includeStats": "true"}
        if after:
            p["after"] = after
        r = pf_get("/markets", key, p)
        mk += r.get("data") or []
        after = r.get("cursor")
        if not after or not r.get("data") or len(mk) > 5000:
            break
        time.sleep(0.3)
    kept = [m for m in mk if L.keep_market(m)]
    kept.sort(key=lambda m: -((m.get("stats") or {}).get("volume24hUsd") or 0))
    return mk, kept[:max_markets]

def pm_tokens(cond_ids):
    """conditionId -> {'yes': token, 'no': token, 'outcomes': [...]} from Gamma (each token has its own book)."""
    out = {}
    for i in range(0, len(cond_ids), 20):
        chunk = cond_ids[i:i + 20]
        q = "&".join("condition_ids=" + c for c in chunk)
        for m in http(f"{GAMMA}/markets?{q}&limit=100", {"Accept-Encoding": "identity"}):
            toks = json.loads(m["clobTokenIds"]) if isinstance(m.get("clobTokenIds"), str) else m.get("clobTokenIds")
            outs = json.loads(m["outcomes"]) if isinstance(m.get("outcomes"), str) else m.get("outcomes")
            out[m["conditionId"]] = {"tokens": toks, "outcomes": outs, "question": m.get("question"), "delay": m.get("secondsDelay")}
    return out

def pm_books(tokens):
    body = json.dumps([{"token_id": t} for t in tokens]).encode()
    return http(f"{CLOB}/books", {"Content-Type": "application/json"}, body)

def run(outdir, hours, period, max_markets, key, preflight=False):
    os.makedirs(outdir, exist_ok=True)
    lock = open(os.path.join(outdir, ".lock"), "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("FAIL lock: another instance holds", outdir); return 2
    allm, kept = discover(key, max_markets)
    conds = sorted({c for m in kept for c in m["polymarketConditionIds"]})
    pmt = pm_tokens(conds)
    track = [m for m in kept if any(c in pmt for c in m["polymarketConditionIds"])]
    meta = {"t0_ms": int(time.time() * 1000), "markets_listed_open": len(allm), "markets_mirrored_kept": len(kept),
            "markets_tracked": len(track), "pm_conditions": len(pmt),
            "markets": [L.slim_market(m) for m in track], "pm": pmt}
    json.dump(meta, open(os.path.join(outdir, "markets.json"), "w"))
    ids = [m["id"] for m in track]
    pm_toks = [t for c in pmt.values() for t in c["tokens"]]
    print(f"listed_open={len(allm)} mirrored={len(kept)} tracked={len(track)} pm_tokens={len(pm_toks)} expected_tokens={2*len(pmt)}")
    if not track or len(pm_toks) != 2 * len(pmt):
        print("FAIL subscriptions/tokens"); return 3
    pf_f = gzip.open(os.path.join(outdir, "pf_books.jsonl.gz"), "at")
    pm_f = gzip.open(os.path.join(outdir, "pm_books.jsonl.gz"), "at")
    end = time.time() + hours * 3600
    n_pf = n_pm = err = 0
    last_health = 0
    while time.time() < end:
        t = time.time()
        for i in range(0, len(ids), 100):
            try:
                r = pf_get("/markets/orderbooks", key, {"ids": ids[i:i + 100]})
                ts = int(time.time() * 1000)
                for mid_, b in L.extract_books(r).items():
                    pf_f.write(json.dumps({"ts": ts, "id": mid_, "upd": b.get("updateTimestampMs"),
                                           "asks": b.get("asks"), "bids": b.get("bids")}) + "\n"); n_pf += 1
            except Exception as e:
                err += 1; print("pf err", type(e).__name__, str(e)[:120], file=sys.stderr)
        for i in range(0, len(pm_toks), 100):
            try:
                ts = int(time.time() * 1000)
                for b in pm_books(pm_toks[i:i + 100]):
                    pm_f.write(json.dumps({"ts": ts, "tok": b.get("asset_id"), "hash": b.get("hash"), "bts": b.get("timestamp"),
                                           "asks": [[x["price"], x["size"]] for x in b.get("asks", [])],
                                           "bids": [[x["price"], x["size"]] for x in b.get("bids", [])]}) + "\n"); n_pm += 1
            except Exception as e:
                err += 1; print("pm err", type(e).__name__, str(e)[:120], file=sys.stderr)
        if time.time() - last_health > 60:
            pf_f.flush(); pm_f.flush(); last_health = time.time()
            json.dump({"now_ms": int(time.time() * 1000), "pf_rows": n_pf, "pm_rows": n_pm, "errors": err,
                       "pf_bytes": os.path.getsize(os.path.join(outdir, "pf_books.jsonl.gz")),
                       "pm_bytes": os.path.getsize(os.path.join(outdir, "pm_books.jsonl.gz"))},
                      open(os.path.join(outdir, "health.json"), "w"))
        if preflight and time.time() - meta["t0_ms"] / 1000 >= 60:
            break
        time.sleep(max(0, period - (time.time() - t)))
    pf_f.close(); pm_f.close()
    h = {"pf_rows": n_pf, "pm_rows": n_pm, "errors": err,
         "pf_bytes": os.path.getsize(os.path.join(outdir, "pf_books.jsonl.gz")),
         "pm_bytes": os.path.getsize(os.path.join(outdir, "pm_books.jsonl.gz"))}
    print("DONE", h)
    if preflight:
        ok = h["pf_rows"] > 0 and h["pm_rows"] > 0 and h["pf_bytes"] > 0
        print("PASS data>=60s" if ok else "FAIL data>=60s", h)
        return 0 if ok else 4
    return 0

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir"); ap.add_argument("--hours", type=float, default=24.0)
    ap.add_argument("--period", type=float, default=2.0); ap.add_argument("--max-markets", type=int, default=300)
    ap.add_argument("--preflight", action="store_true", help="60 s run, assert tokens, lock, data; writes to OUTDIR")
    a = ap.parse_args()
    key = os.environ.get("PREDICT_API_KEY")
    if not key:
        print("FAIL: PREDICT_API_KEY not set in environment"); sys.exit(1)
    sys.exit(run(a.outdir, a.hours, a.period, a.max_markets, key, a.preflight))
