#!/usr/bin/env python3
"""Can-fail tests for predictfun_lib / predictfun_score. Run: python3 -I feeds/test_predictfun.py"""
import gzip, json, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import predictfun_lib as L, predictfun_score as S

def eq(a, b, tol=1e-9):
    assert abs(a - b) <= tol, (a, b)

def test_fee():
    eq(L.taker_fee(0.2, 100), 0.4)            # docs example: 2% x 0.2 x 100 shares
    eq(L.taker_fee(0.5, 100) / 50.0, 0.02)    # 2% of value at 0.5
    eq(L.taker_fee(0.8, 100), 0.02 * 0.2 * 100)  # uses min(p,1-p)
    eq(L.taker_fee(0.5, 100, bps=100), 0.5)

def test_views_no_side_from_own_book():
    v = L.predict_views({"asks": [[0.60, 10], [0.61, 5]], "bids": [[0.55, 8], [0.54, 3]]})
    assert v["yes_ask"] == (0.60, 10) and v["yes_bid"] == (0.55, 8)
    eq(v["no_ask"][0], 0.45); eq(v["no_bid"][0], 0.40)   # NO ask = 1 - YES bid
    assert v["no_asks"][0][0] == 0.45 and v["no_asks"][1][0] == 0.46

def test_walk():
    sh, cost, avg, full = L.walk([(0.5, 100), (0.6, 100)], 100)
    eq(sh, 100 + 50/0.6); eq(cost, 100.0); assert full
    sh, cost, avg, full = L.walk([(0.5, 10)], 100)          # thin: cannot fill 200
    eq(cost, 5.0); assert not full

def test_keep_market():
    ok = {"title": "Will Arsenal win", "marketVariant": "SPORTS_MATCH", "polymarketConditionIds": ["0x1"]}
    assert L.keep_market(ok)
    assert not L.keep_market(dict(ok, polymarketConditionIds=[]))
    assert not L.keep_market(dict(ok, marketVariant="CRYPTO_UP_DOWN"))
    assert not L.keep_market(dict(ok, title="Highest temperature in London"))   # weather excluded

def test_extract_books_shapes():
    b = {"marketId": 7, "asks": [[0.5, 1]], "bids": [[0.4, 1]]}
    assert 7 in L.extract_books({"data": [b]}) and 7 in L.extract_books({"data": b}) and 7 in L.extract_books({"data": {"7": b}})

def test_http_sets_honest_user_agent():
    import predictfun_capture as C, urllib.request as U
    seen = {}
    class R:
        def read(self): return b"{}"
        def __enter__(self): return self
        def __exit__(self, *a): pass
    orig = U.urlopen
    U.urlopen = lambda req, timeout=0: (seen.update(dict(req.header_items())), R())[1]
    try:
        C.http("https://example.invalid/", {"x-api-key": "k"})
    finally:
        U.urlopen = orig
    assert seen.get("User-agent") == "pkarbs-readonly/1.0" and seen.get("X-api-key") == "k", seen

def mk_dir(lag_s, n_markets=3, seed=1):
    """Synthetic capture: PM mid does a step every 120 s; predict follows after lag_s. 2 s sampling over 1 h."""
    import random
    rng = random.Random(seed)
    d = tempfile.mkdtemp()
    meta = {"markets": [], "pm": {}}
    pff = gzip.open(os.path.join(d, "pf_books.jsonl.gz"), "wt"); pmf = gzip.open(os.path.join(d, "pm_books.jsonl.gz"), "wt")
    for k in range(n_markets):
        mid_id, cond, tok = 100 + k, f"0xc{k}", f"tok{k}"
        meta["markets"].append({"id": mid_id, "title": f"m{k}", "polymarketConditionIds": [cond], "feeRateBps": None,
                                "speedBump": {"delayMs": 1000, "liveDelayMs": 1000}})
        meta["pm"][cond] = {"tokens": [tok, tok + "n"], "outcomes": ["Yes", "No"]}
        levels = rng.sample([0.30, 0.40, 0.45, 0.55, 0.60, 0.70, 0.35, 0.65], 8) * 8
        t0 = 1_700_000_000_000
        def price(t):  # PM price at time t seconds, steps every 120 s
            return min(0.9, max(0.1, levels[(int(t) // 120) % len(levels)] + 0.0))
        for i in range(0, 3600, 2):
            ts = t0 + i * 1000
            p = price(i); q = price(i - lag_s)
            pmf.write(json.dumps({"ts": ts, "tok": tok, "asks": [[round(p + 0.005, 3), 5000]], "bids": [[round(p - 0.005, 3), 5000]]}) + "\n")
            pff.write(json.dumps({"ts": ts, "id": mid_id, "asks": [[round(q + 0.005, 3), 5000]], "bids": [[round(q - 0.005, 3), 5000]]}) + "\n")
    pff.close(); pmf.close(); json.dump(meta, open(os.path.join(d, "markets.json"), "w"))
    return d

def test_planted_lag_is_detected_gross_and_net_pays_fee():
    r = S.main(mk_dir(lag_s=20), None)
    assert r["markets_matched"] == 3 and r["real"]["n"] > 10
    assert r["real"]["mean_gross_per_usd"] > 0.10          # planted stale quote: large gross edge
    assert r["placebo"]["n"] == 0 or r["placebo"]["mean_net_per_usd"] < r["real"]["mean_net_per_usd"]  # placebo must be able to lose
    # fees (2% x2 plus 1c spread) must show in net: net strictly below gross
    assert r["real"]["mean_net_per_usd"] < r["real"]["mean_gross_per_usd"] - 0.03

def test_no_lag_gives_no_trades():
    r = S.main(mk_dir(lag_s=0), None)
    assert r["real"]["n"] == 0          # predict equals PM instantly: nothing to take

def test_thin_book_is_flagged_not_hidden():
    d = mk_dir(lag_s=20, n_markets=2)
    # shrink predict sizes to 50 shares: $200 cannot fill
    rows = [json.loads(l) for l in gzip.open(os.path.join(d, "pf_books.jsonl.gz"), "rt")]
    with gzip.open(os.path.join(d, "pf_books.jsonl.gz"), "wt") as f:
        for r in rows:
            r["asks"][0][1] = 50; r["bids"][0][1] = 50; f.write(json.dumps(r) + "\n")
    r = S.main(d, None)
    assert r["real"]["share_filled_full"] < 0.5

def test_unmatched_mapping_is_reported():
    d = mk_dir(lag_s=20, n_markets=2)
    rows = [json.loads(l) for l in gzip.open(os.path.join(d, "pf_books.jsonl.gz"), "rt")]
    with gzip.open(os.path.join(d, "pf_books.jsonl.gz"), "wt") as f:
        for r in rows:
            r["asks"] = [[0.97, 100]]; r["bids"] = [[0.96, 100]]; f.write(json.dumps(r) + "\n")   # nothing like PM
    r = S.main(d, None)
    assert r["markets_matched"] == 0 and r["n_unmatched"] == 2

if __name__ == "__main__":
    import io, contextlib
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    fn()
                print("PASS", name)
            except Exception as e:
                fails += 1; print("FAIL", name, type(e).__name__, e)
    sys.exit(1 if fails else 0)
