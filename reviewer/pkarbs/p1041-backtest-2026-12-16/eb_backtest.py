#!/usr/bin/env python3
"""P1041 proper backtest: EVERY resolved Polymarket earnings-beat market, entry at an EXECUTABLE taker-buy price from data-api v2 trades. Offline once tapes are pulled.
usage: python3 -I eb_backtest.py CLOSED_JSON TAPEDIR [--out result.json] [--wait 600] [--usd 200] [--nmc 20000]
INPUTS  CLOSED_JSON = earnings-beat-2026-11-25/closed.json (1,610 markets: cid, slug, end, final, yes_token, feeSchedule); TAPEDIR/<cid>.json = rows [ts, side, is_yes_token, size_shares, price, txhash12, wallet8] from data-api.polymarket.com/v2/trades?condition=<cid> (pull2.py).
ENTRY   For cut T (D-1 20Z, D 00Z, D 08Z, D 11Z from the slug date D; 'report' = endDate + 300 s): entry = FIRST taker BUY of the market's OWN YES token with ts in [T, T+wait]. Price = that fill's price (a price a taker really paid), size = that fill. No fill in the window = no trade. Pre-news cuts also require ts < endDate (the nominal report time): a fill after the news is a different trade.
        The entry function takes NO outcome argument (test enforces). Buy-and-hold to resolution. Fee per share = feeSchedule rate x p x (1-p). Never prices from the NO token.
SIZE    shares_avail = YES taker-buy shares at price <= entry + 0.02 inside the window (what other takers actually bought; a LOWER BOUND on book depth). trade size = min(usd/price, shares_avail). $ per trade = size x (y - p - fee).
SCREEN  last print before T (any YES-token trade, either side) is printed beside it, labelled SCREEN, to show the print-vs-ask gap. Not executable.
BANDS   all entries, and rule band 0.03 <= p < 0.50 (the frozen P1041 rule), plus 0.03-0.20, 0.20-0.35, 0.35-0.50, 0.50-0.80, 0.80-0.97.
HALVES  trades sorted by T, cut at the median trade: early / later (dates printed).
PLACEBO same rule at T - 86,400 s (day before). MC type 2: outcome redrawn at the price paid.
Every figure: n trades, period, unit ($ per trade after fee at depth-capped size; % per $ = equal-dollar mean of (y-p-fee)/p)."""
import sys, os, json, random, datetime as dt, re, statistics as st

BANDS = [("rule 0.03-0.50", .03, .50), ("0.03-0.20", .03, .20), ("0.20-0.35", .20, .35), ("0.35-0.50", .35, .50), ("0.50-0.80", .50, .80), ("0.80-0.97", .80, .97), ("all 0.03-0.97", .03, .97)]
CUTS = [("D-1 20Z", -4.0), ("D 00Z", 0.0), ("D 08Z", 8.0), ("D 11Z", 11.0), ("report +300s", None)]


def fee_of(m, p): return ((m.get("feeSchedule") or {}).get("rate") or 0) * p * (1 - p)


def day_of(slug):
    r = re.search(r"-(\d\d)-(\d\d)-(20\d\d)", slug)
    if not r: return None
    return dt.datetime(int(r[3]), int(r[1]), int(r[2]), tzinfo=dt.timezone.utc).timestamp()


def cut_time(m, hours):
    if hours is None:
        e = m.get("end")
        if not e: return None
        return dt.datetime.fromisoformat(e.replace("Z", "+00:00")).timestamp() + 300
    d = day_of(m["slug"]); return None if d is None else d + hours * 3600


def entry(tape, T, wait, band_slack=0.02, until=None):
    """tape rows [ts, side, is_yes, size, price,...]. NO outcome argument by design. -> dict(price, fill_shares, avail_shares, t) or None."""
    first = None; hi = T + wait if until is None else min(T + wait, until)     # until = report time R for the pre-news cuts: never fill after the news
    for r in tape:
        if r[0] < T: continue
        if r[0] > hi: break
        if r[1] == "BUY" and r[2] == 1 and r[3] > 0:
            first = r; break
    if not first: return None
    p = first[4]
    avail = sum(r[3] for r in tape if T <= r[0] <= hi and r[1] == "BUY" and r[2] == 1 and r[4] <= p + band_slack)
    return dict(price=p, fill_shares=first[3], avail=avail, t=first[0])


def screen_print(tape, T):
    last = None
    for r in tape:
        if r[0] >= T: break
        last = r[4] if r[2] == 1 else 1 - r[4]
    return last


def trade_ret(m, e, y, usd):
    p = e["price"]; f = fee_of(m, p); size = min(usd / p, e["avail"])
    return dict(p=p, y=y, ret=(y - p - f) / p, usd=size * (y - p - f), cost=size * p, size=size, fill_usd=e["fill_shares"] * p, T=e["t"])


def summarize(rows):
    if not rows: return dict(n=0)
    n = len(rows); ts = [r["T"] for r in rows]
    return dict(n=n, wins=sum(r["y"] for r in rows), mean_price=round(st.mean(r["p"] for r in rows), 4), pct_per_dollar=round(100 * st.mean(r["ret"] for r in rows), 2),
                usd_per_trade=round(st.mean(r["usd"] for r in rows), 2), usd_total=round(sum(r["usd"] for r in rows), 2), cost_total=round(sum(r["cost"] for r in rows), 2),
                median_size_usd=round(st.median(r["cost"] for r in rows), 2), median_first_fill_usd=round(st.median(r["fill_usd"] for r in rows), 2), median_delay_min=round(st.median(r.get("delay", 0) for r in rows) / 60, 1),
                period=[dt.datetime.fromtimestamp(min(ts), dt.timezone.utc).strftime("%Y-%m-%d"), dt.datetime.fromtimestamp(max(ts), dt.timezone.utc).strftime("%Y-%m-%d")])


def boot_ci(rows, nb=3000, seed=5, key="ret"):
    if len(rows) < 5: return None
    rnd = random.Random(seed); out = []; n = len(rows); v = [r[key] for r in rows]
    for _ in range(nb): out.append(sum(v[rnd.randrange(n)] for _ in range(n)) / n)
    out.sort(); return [round(100 * out[int(.025 * nb)], 2), round(100 * out[int(.975 * nb)], 2)] if key == "ret" else [out[int(.025 * nb)], out[int(.975 * nb)]]


def mc2_p(rows, nmc=20000, seed=1):
    """outcome redrawn at the price paid; share of draws with mean % per $ >= observed."""
    if not rows: return None
    obs = st.mean(r["ret"] for r in rows); rnd = random.Random(seed); cnt = 0
    for _ in range(nmc):
        v = 0.0
        for r in rows:
            yy = 1 if rnd.random() < r["p"] else 0; v += (yy - r["p"] - r["fee"]) / r["p"]
        cnt += (v / len(rows)) >= obs
    return cnt / nmc


def run(closed, tapedir, wait=600, usd=200.0, nmc=20000, placebo=True):
    res = {}; M = [m for m in closed if m.get("cid") and m.get("final") in (["1", "0"], ["0", "1"]) and os.path.exists(os.path.join(tapedir, m["cid"] + ".json"))]
    tapes = {m["cid"]: json.load(open(os.path.join(tapedir, m["cid"] + ".json"))) for m in M}
    res["universe"] = dict(markets_resolved=len(M), with_any_yes_buy=sum(1 for m in M if any(r[1] == "BUY" and r[2] == 1 for r in tapes[m["cid"]])), end_range=[min(m["end"][:10] for m in M if m.get("end")), max(m["end"][:10] for m in M if m.get("end"))])
    for cname, hours in CUTS:
        for shift_name, shift in (("real", 0), ("placebo_day_before", -86400)):
            if shift and not placebo: continue
            rows = []; screens = []
            for m in M:
                T0 = cut_time(m, hours)
                if T0 is None: continue
                T = T0 + shift; tape = tapes[m["cid"]]
                R = dt.datetime.fromisoformat(m["end"].replace("Z", "+00:00")).timestamp() if m.get("end") else None
                e = entry(tape, T, wait, until=(None if hours is None else R))      # pre-news cuts: fill must come before the nominal report time
                if not e: continue
                y = 1 if m["final"] == ["1", "0"] else 0      # outcome read ONLY here, after the entry is fixed
                tr = trade_ret(m, e, y, usd); tr["delay"] = e["t"] - T; tr["fee"] = fee_of(m, e["price"]); tr["screen"] = screen_print(tape, T); tr["slug"] = m["slug"]; rows.append(tr)
            rows.sort(key=lambda r: r["T"]); block = {}
            for bname, lo, hi in BANDS:
                sel = [r for r in rows if lo <= r["p"] < hi]
                h = len(sel) // 2
                b = dict(all=summarize(sel), early=summarize(sel[:h]), later=summarize(sel[h:]))
                if shift == 0 and sel:
                    b["all"]["ci95_pct_per_dollar"] = boot_ci(sel); b["later"]["ci95_pct_per_dollar"] = boot_ci(sel[h:]); b["early"]["ci95_pct_per_dollar"] = boot_ci(sel[:h])
                    if bname.startswith("rule"):
                        b["all"]["mc2_p"] = mc2_p(sel, nmc); b["later"]["mc2_p"] = mc2_p(sel[h:], nmc); b["early"]["mc2_p"] = mc2_p(sel[:h], nmc)
                        scr = [r for r in sel if r["screen"] is not None]
                        b["screen_same_markets"] = dict(n=len(scr), mean_screen_price=round(st.mean(r["screen"] for r in scr), 4) if scr else None, mean_entry_price=round(st.mean(r["p"] for r in scr), 4) if scr else None,
                                                       entry_minus_screen_c=round(100 * st.mean(r["p"] - r["screen"] for r in scr), 2) if scr else None)
                        if len(sel) >= 6:
                            sp = sel[h]["T"]; b["split_date"] = dt.datetime.fromtimestamp(sp, dt.timezone.utc).strftime("%Y-%m-%d")
                block[bname] = b
            res["%s | %s" % (cname, shift_name)] = dict(entries=len(rows), bands=block)
    return res


def main(a):
    if len(a) < 2: print(__doc__); return 2
    g = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    closed = json.load(open(a[0])); r = run(closed, a[1], g("--wait", 600), g("--usd", 200.0), g("--nmc", 20000))
    s = json.dumps(r, indent=1); print(s)
    if "--out" in a: open(a[a.index("--out") + 1], "w").write(s)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
