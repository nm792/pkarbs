#!/usr/bin/env python3
"""Score FX core-CPI strikes vs live PM buckets. Usage:
  python3 score_core_cpi.py fixtures/<fx>.json <pm_event_slug> [--ge] [--pm-rate 0.0]
Prints per-strike best direction, net/contract, size, and the PM book timestamp.
Network: gamma-api + clob.polymarket.com (public, read-only)."""
import json, re, sys, time, urllib.request
from fx_vs_pm import Quote, threshold_arb

def get(url):
    return json.load(urllib.request.urlopen(url, timeout=20))

def pm_buckets(slug):
    ev = get(f"https://gamma-api.polymarket.com/events?slug={slug}")[0]
    out = {}
    for m in ev["markets"]:
        n = re.search(r"be (\d+\.\d)%( or (lower|higher))?", m["question"])
        if not n: continue
        yes_tok = json.loads(m["clobTokenIds"])[0]
        try:
            book = get(f"https://clob.polymarket.com/book?token_id={yes_tok}")
            asks = sorted(book.get("asks", []), key=lambda x: float(x["price"]))
            a = (float(asks[0]["price"]), float(asks[0]["size"])) if asks else (None, 0)
        except Exception:
            # CLOB blocked from some hosts: fall back to Gamma bestAsk, size UNKNOWN (0)
            ba = m.get("bestAsk")
            a = (float(ba), 0.0) if ba is not None else (None, 0.0)
            print("# WARN gamma fallback (size unknown):", m["question"][:60], file=sys.stderr)
        out[float(n.group(1))] = a
    return out

def main():
    fx = json.load(open(sys.argv[1])); slug = sys.argv[2]
    ge = "--ge" in sys.argv
    rate = float(sys.argv[sys.argv.index("--pm-rate")+1]) if "--pm-rate" in sys.argv else 0.0
    pm = pm_buckets(slug); ts = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
    print(f"# PM books {ts}; semantics={'>=X' if ge else '>X'}; pm_rate={rate}")
    for s, q in fx["strikes"].items():
        x = float(s)
        # '>X' : PM buckets <=X vs >X ; '>=X': buckets <X vs >=X
        le = [v for k, v in pm.items() if (k < x - 1e-9 if ge else k <= x + 1e-9)]
        gt = [v for k, v in pm.items() if not (k < x - 1e-9 if ge else k <= x + 1e-9)]
        yes = Quote(q["yes"].get("bid"), q["yes"].get("bid_size", 0), q["yes"].get("ask"), q["yes"].get("ask_size", 0))
        no = Quote(q["no"].get("bid"), q["no"].get("bid_size", 0), q["no"].get("ask"), q["no"].get("ask_size", 0))
        for r in threshold_arb(yes, no, le, gt, rate):
            print(s, r)

if __name__ == "__main__":
    main()
