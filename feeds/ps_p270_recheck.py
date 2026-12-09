#!/usr/bin/env python3
"""SECOND, INDEPENDENT implementation of the P270 test (PandaScore CS2 kills vs each token's OWN Polymarket book). Read-only, offline.
usage: python3 -I feeds/ps_p270_recheck.py SAMPLEDIR PMCS2DIR [--L 0.5] [--delay 1.0] [--usd 200] [--nplacebo 20] [--ooo] [--out result.json]
Inputs are the same as feeds/ps_kills_vs_pmcs2.py (bff7690a15): SAMPLEDIR = ps_sample_<match>.jsonl.gz, PMCS2DIR = markets.jsonl + books-*.jsonl[.gz].
It re-implements kill detection, market mapping, book lookup and costs from the RAW rows; it imports nothing from ps_kills_vs_pmcs2.py.
(--ooo imports ps_ooo_audit only to drop kills it flags; parity with audit_ps_inround.events is printed.)

WHAT IT ADDS TO P270 (each is a question P270 cannot answer):
 1 REPLICATION  : 'state' variant (top ask at book state at recv+delay+L, top bid at +15 s, fee 0.03*p*(1-p) on entry only) must land on P270 state_15s_net03_95 = -2.414c (n 3,764 used of 4,625). Printed beside it; a gap > 0.1c = a defect in one of the two.
 2 DECOMPOSITION: gross = d_mid - (spread_entry + spread_exit)/2 EXACTLY. P270 reads the residual gross + spread_entry (+0.6c). That residual equals d_mid/1 + (spread_entry - spread_exit)/2, so a spread that is wide at entry and narrower at exit (quotes pulled just after a kill, restored later)
                  produces a positive residual with ZERO price information. Here d_mid (mid at exit minus mid at entry, same token) is reported on its own, next to the same quantity at event-free placebo times.
 3 EXECUTABLE   : taker order of --usd dollars walks the real ask levels at recv+delay+L; exit walks the real bid levels at +15 s +delay+L; taker fee 0.05*p*(1-p) per share on BOTH sides (a sale is a taker order too; P270 charged the entry only).
                  Reports fill share, VWAP, net cents per share and net dollars per trade, per event on the market with the tightest entry spread (known at decision time), plus $/day on the covered window with a $2,000/day cap.
 4 SUBSETS      : spread<=1c, depth>=usd inside 1c, kill that does not end the round, drop kills flagged by ps_ooo_audit (--ooo, upper bound).
Every number is a count/mean over the files given; cite run, output file, commit and inputs when relaying."""
import sys, os, re, json, gzip, glob, bisect, random, calendar, time, statistics as st

H = 15.0; MAXLVL = 12; MAXAGE = 900.0; TAIL_ISO = 30.0


def norm(s): return re.sub(r"[^a-z0-9]", "", (s or "").lower())
def fee_ps(p): return 0.05 * p * (1 - p)


# ---------------------------------------------------------------- events (own implementation, from raw messages in arrival order)
def snaps_of(rows):
    out = []
    for d in sorted((r for r in rows if isinstance(r.get("payload"), dict) and "recv_ns" in r), key=lambda r: r["recv_ns"]):
        p = d["payload"]; cr = p.get("current_round") or {}; g = p.get("game_id")
        if g is None or not cr: continue
        al = {}
        for tm in ("home_team", "away_team"):
            pl = (cr.get(tm) or {}).get("players") or []
            al[tm] = sum(1 for x in pl if x.get("alive")) if pl else None
        sc = tuple((p.get(tm) or {}).get("score") for tm in ("home_team", "away_team"))
        out.append(dict(t=d["recv_ns"] / 1e9, g=g, r=cr.get("round_number"), al=al, sc=sc))
    return out


def kills_and_round_ends(sn):
    K = []; E = []; prev = None
    for c in sn:
        if prev and prev["g"] == c["g"]:
            if prev["r"] == c["r"]:
                for tm, other in (("home_team", "away_team"), ("away_team", "home_team")):
                    a, b = prev["al"][tm], c["al"][tm]
                    if a is not None and b is not None and b < a: K.append((c["t"], other, c["g"], c["r"]))
            if None not in prev["sc"] + c["sc"] and any(c["sc"][j] > prev["sc"][j] for j in (0, 1)): E.append((c["t"], c["g"]))
        prev = c
    return K, E


def keep15(K):
    """one kept kill per 15 s window over BOTH teams (the P270 rule: dedup keyed on the kind only)."""
    out = []; last = -1e18
    for k in K:
        if k[0] - last >= H: out.append(k); last = k[0]
    return out


def ordinals(rows):
    order = []; first_round = None
    for d in sorted((r for r in rows if isinstance(r.get("payload"), dict)), key=lambda r: r["recv_ns"]):
        p = d["payload"]; g = p.get("game_id"); cr = p.get("current_round") or {}
        if g is not None and g not in order: order.append(g)
        if first_round is None and g is not None and cr: first_round = cr.get("round_number") or 0
    return {g: i + 1 for i, g in enumerate(order)}, bool(first_round and first_round > 1)


# ---------------------------------------------------------------- markets
def map_tokens(mk, hn, an, midgame):
    """moneyline / Map N winner markets of this match with exactly the two teams as outcomes. returns [dict(mapno, tok={team: token})]"""
    out = []
    for m in mk:
        q = m.get("q") or ""; ql = q.lower()
        if not (norm(hn) in norm(q) and norm(an) in norm(q)): continue
        if any(w in ql for w in ("total", "handicap", "o/u", "spread")): continue
        outs = m.get("outcomes") or []; toks = m.get("tokens") or []
        if len(outs) != 2 or len(toks) != 2: continue
        who = []
        for o in outs:
            no = norm(o); h = bool(no) and (no in norm(hn) or norm(hn) in no); a = bool(no) and (no in norm(an) or norm(an) in no)
            if h == a: who = None; break
            who.append("home_team" if h else "away_team")
        if not who or who[0] == who[1]: continue
        mn = re.search(r"map (\d+)", ql)
        if mn and midgame: continue
        out.append(dict(mapno=int(mn.group(1)) if mn else None, tok={who[0]: toks[0], who[1]: toks[1]}))
    return out


# ---------------------------------------------------------------- books: streamed, only the state at the times asked for
def parse_levels(lv, rev):
    out = []
    for x in lv or []:
        try: p = float(x["price"]); s = float(x["size"])
        except Exception: continue
        if s > 0: out.append((p, s))
    out.sort(reverse=rev)
    return out[:MAXLVL]


def row_of(r):
    """(t, bids[(p,s)] best first, asks[(p,s)] best first, depth_known). Falls back to scalar bid/ask when the row has no ladder."""
    t = r["recv_ms"] / 1000.0
    bids = parse_levels(r.get("bids"), True); asks = parse_levels(r.get("asks"), False)
    known = len(asks) > 1 or len(bids) > 1
    if not bids and r.get("bid") is not None: bids = [(float(r["bid"]), float("nan"))]
    if not asks and r.get("ask") is not None: asks = [(float(r["ask"]), float("nan"))]
    if r.get("ask") is not None and (not asks or abs(asks[0][0] - float(r["ask"])) > 1e-9): asks = [(float(r["ask"]), asks[0][1] if asks and asks[0][0] == float(r["ask"]) else float("nan"))] + [a for a in asks if a[0] > float(r["ask"])]
    if r.get("bid") is not None and (not bids or abs(bids[0][0] - float(r["bid"])) > 1e-9): bids = [(float(r["bid"]), bids[0][1] if bids and bids[0][0] == float(r["bid"]) else float("nan"))] + [b for b in bids if b[0] < float(r["bid"])]
    return t, bids, asks, known


def stream_states(pd, queries, t0, t1, lite=frozenset()):
    """queries {token: [times]} -> {(token, q): (row_t, bids, asks, known) or None}. One pass over books-*.jsonl[.gz], state = last row at/before q. Rows older than MAXAGE before q give None."""
    pend = {tk: sorted(set(v)) for tk, v in queries.items()}; ptr = {tk: 0 for tk in pend}; last = {}; res = {}; ooo = [0]
    def settle(tk, upto):
        qs = pend[tk]; i = ptr[tk]
        while i < len(qs) and qs[i] < upto:
            L = last.get(tk); res[(tk, qs[i])] = (None if not (L and qs[i] - L[0] <= MAXAGE) else ((L[0], L[1][:1], L[2][:1], L[3]) if (tk, qs[i]) in lite else L)); i += 1
        ptr[tk] = i
    for p in sorted(glob.glob(os.path.join(pd, "books-*.jsonl*"))):
        mh = re.match(r"books-(\d{10})\.jsonl", os.path.basename(p))
        if mh:
            h0 = calendar.timegm(time.strptime(mh.group(1), "%Y%m%d%H"))
            if h0 + 3600 < t0 - 3600 or h0 > t1 + 3600: continue
        op = gzip.open if p.endswith(".gz") else open
        try:
            with op(p, "rt") as f:
                for l in f:
                    try: r = json.loads(l)
                    except Exception: continue
                    a = r.get("asset")
                    if a not in pend or "recv_ms" not in r: continue
                    try: row = row_of(r)
                    except Exception: continue
                    L = last.get(a)
                    if L and row[0] < L[0]: ooo[0] += 1; continue
                    settle(a, row[0]); last[a] = row   # queries strictly before this row see the previous row; a query AT the row time sees this row (next settle)
        except Exception as e: sys.stderr.write("skip %s: %s\n" % (os.path.basename(p), e))
    for tk in pend: settle(tk, float("inf"))
    res["_book_rows_out_of_order"] = ooo[0]
    return res


# ---------------------------------------------------------------- order walking
def buy(asks, usd):
    """spend up to usd walking asks. returns (shares, spent, fee_total). NaN sizes (scalar-only rows) = top level only, unlimited size (flagged by caller via depth_known)."""
    sh = 0.0; sp = 0.0; fee = 0.0
    for p, s in asks:
        if sp >= usd - 1e-9: break
        cap = (usd - sp) / p; take = cap if s != s else min(s, cap)
        sh += take; sp += take * p; fee += take * fee_ps(p)
        if s != s: break
    return sh, sp, fee


def sell(bids, shares):
    """sell `shares` walking bids. returns (sold, proceeds, fee_total, worst_price_seen)."""
    sold = 0.0; pr = 0.0; fee = 0.0; worst = None
    for p, s in bids:
        if sold >= shares - 1e-9: break
        take = (shares - sold) if s != s else min(s, shares - sold)
        sold += take; pr += take * p; fee += take * fee_ps(p); worst = p
        if s != s: break
    return sold, pr, fee, worst


def evaluate(entry, exit_, usd):
    """one trade of ~usd on one token; entry/exit are book rows (t, bids, asks, known) or None. Returns dict or None."""
    if not entry or not exit_ or not entry[2] or not exit_[1]: return None
    ask0 = entry[2][0][0]; bid_in = entry[1][0][0] if entry[1] else None; bid_out = exit_[1][0][0]
    ask_out = exit_[2][0][0] if exit_[2] else None
    r = dict(ask0=ask0, bid_in=bid_in, bid_out=bid_out, ask_out=ask_out, sp_in=None if bid_in is None else ask0 - bid_in, sp_out=None if ask_out is None else ask_out - bid_out,
             mid_in=None if bid_in is None else (ask0 + bid_in) / 2, mid_out=None if ask_out is None else (ask_out + bid_out) / 2,
             top_size=entry[2][0][1], depth_known=entry[3])
    r["gross_top"] = bid_out - ask0; r["net03_top_entry_only"] = r["gross_top"] - 0.03 * ask0 * (1 - ask0)
    sh, spent, fin = buy(entry[2], usd)
    if sh <= 0: return r
    sold, proceeds, fout, worst = sell(exit_[1], sh)
    unsold = sh - sold; cost_sold = spent * (sold / sh) if sh else 0.0
    mark_unsold = (worst if worst is not None else bid_out) * unsold   # unsold shares marked at the worst bid reached (bounded, conservative)
    pnl = proceeds + mark_unsold - spent - fin - fout
    r.update(shares=sh, spent=spent, vwap=spent / sh, fill_frac=spent / usd, exit_sold_frac=sold / sh, fee_in=fin, fee_out=fout, pnl_usd=pnl, net_c_per_share=100 * pnl / sh,
             within1c=sum(s for p, s in entry[2] if p <= ask0 + 0.01 + 1e-9 and s == s) * ask0)
    return r


# ---------------------------------------------------------------- match preparation
def prepare(sd, pd_markets, keep_rows=True):
    fs = sorted(glob.glob(os.path.join(sd, "ps_sample_*.jsonl.gz"))); matches = []
    for f in fs:
        rows = []
        try:
            with gzip.open(f, "rt") as fh:
                for l in fh:
                    try: rows.append(json.loads(l))
                    except Exception: pass
        except (EOFError, OSError): pass
        if not rows: continue
        p0 = next((r["payload"] for r in reversed(rows) if isinstance(r.get("payload"), dict) and r["payload"].get("home_team") and r["payload"].get("away_team")), None)
        if not p0: continue
        hn = p0["home_team"].get("team_name"); an = p0["away_team"].get("team_name")
        sn = snaps_of(rows); K, E = kills_and_round_ends(sn); kept = keep15(K); ordn, mid = ordinals(rows)
        ts = [r["recv_ns"] / 1e9 for r in rows if "recv_ns" in r]
        mid_id = re.search(r"ps_sample_(.+)\.jsonl\.gz", os.path.basename(f)).group(1)
        matches.append(dict(id=mid_id, rows=rows if keep_rows else None, hn=hn, an=an, K=K, kept=kept, E=E, ordn=ordn, midgame=mid, t0=min(ts), t1=max(ts), mk=map_tokens(pd_markets, hn, an, mid)))
    return matches


def read_markets(pd):
    mk = []
    for l in open(os.path.join(pd, "markets.jsonl")):
        try: mk.append(json.loads(l))
        except Exception: pass
    return mk


def boot(per, nb=3000, seed=11):
    """bootstrap over matches of the pooled event mean. per {match: [values]}"""
    ms = [v for v in per.values() if v]
    if not ms: return None, None
    rnd = random.Random(seed); out = []
    for _ in range(nb):
        smp = [rnd.choice(ms) for _ in ms]; n = sum(len(x) for x in smp); out.append(sum(sum(x) for x in smp) / n)
    out.sort(); return out[int(.025 * nb)], out[min(nb - 1, int(.975 * nb))]


def summarize(per, scale=1.0):
    vals = [v for x in per.values() for v in x]
    if not vals: return dict(n=0)
    lo, hi = boot(per)
    return dict(n=len(vals), matches=sum(1 for x in per.values() if x), mean=scale * st.mean(vals), ci95=[None if lo is None else scale * lo, None if hi is None else scale * hi],
                matches_positive=sum(1 for x in per.values() if x and st.mean(x) > 0))


def placebo_times(m, rnd, n):
    ts = sorted(k[0] for k in m["K"]); out = []; tries = 0
    while len(out) < n and tries < 5000:
        tries += 1; t = rnd.uniform(m["t0"], m["t1"]); i = bisect.bisect_left(ts, t)
        if (i < len(ts) and ts[i] - t < TAIL_ISO) or (i and t - ts[i - 1] < TAIL_ISO): continue
        out.append((t, rnd.choice(("home_team", "away_team"))))
    return out


def run(sd, pd, L=0.5, delay=1.0, usd=200.0, nplacebo=20, use_ooo=False):
    mk = read_markets(pd); M = prepare(sd, mk, keep_rows=use_ooo); M = [m for m in M if m["mk"] and m["kept"]]
    rnd = random.Random(7)
    # which kills each market uses (Map N: events of the N-th game)
    jobs = []   # (match, kind, t, fav, market, flags)
    flags = {}
    if use_ooo:
        import ps_ooo_audit as ooo
        for m in M:
            fl = ooo.audit_match(m["rows"]).get("_flags", []); flags[m["id"]] = {round(f["t"], 4): f for f in fl}
        from audit_ps_inround import events as sev
        run.parity = dict(matches_mismatch=sum(1 for m in M if [e[0] for e in sev(m["rows"]) if e[1] == "K"] != [x[0] for x in m["K"]]), own_raw_kills=sum(len(m["K"]) for m in M))
        for m in M: m["rows"] = None   # free memory; raw rows no longer needed
    for m in M:
        for k in m["kept"]:
            for mkt in m["mk"]:
                if mkt["mapno"] is not None and m["ordn"].get(k[2]) != mkt["mapno"]: continue
                ends = any(g == k[2] and k[0] <= t <= k[0] + H for t, g in m["E"])
                jobs.append(dict(m=m["id"], kind="real", t=k[0], fav=k[1], mkt=mkt, ends=ends, fl=flags.get(m["id"], {}).get(round(k[0], 4))))
        for r in range(nplacebo):
            for (t, fav) in placebo_times(m, rnd, len(m["kept"])):
                for mkt in m["mk"]: jobs.append(dict(m=m["id"], kind="pl%d" % r, t=t, fav=fav, mkt=mkt, ends=False, fl=None))
    q = {}; lite = set(); full = set()
    for j in jobs:
        tk = j["mkt"]["tok"][j["fav"]]; T = j["t"] + delay + L; j["T"] = T
        qs = [T, T + H, T + H + delay + L]; q.setdefault(tk, []).extend(qs)
        (full if j["kind"] == "real" else lite).update((tk, x) for x in qs)   # placebo needs top of book only (memory); a time shared with a real job keeps the ladder
    t0 = min(m["t0"] for m in M); t1 = max(m["t1"] for m in M)
    S = stream_states(pd, q, t0, t1, lite - full); book_ooo = S.pop("_book_rows_out_of_order")
    for j in jobs:
        tk = j["mkt"]["tok"][j["fav"]]; T = j["T"]
        j["en"] = S.get((tk, T)); j["ex_top"] = S.get((tk, T + H)); j["ex_exe"] = S.get((tk, T + H + delay + L))
        j["res_top"] = evaluate(j["en"], j["ex_top"], usd); j["res_exe"] = evaluate(j["en"], j["ex_exe"], usd)
    return M, jobs, book_ooo


def per_event(jobs, kind, key, fn, usd_cond=None):
    """average fn(job) over the markets of one event -> {match: [event values]}; events with no value skipped."""
    ev = {}
    for j in jobs:
        if j["kind"] != kind: continue
        if usd_cond and not usd_cond(j): continue
        v = fn(j)
        if v is None: continue
        ev.setdefault((j["m"], round(j["t"], 4), j["fav"]), []).append(v)
    per = {}
    for (m, t, f), v in ev.items(): per.setdefault(m, []).append(st.mean(v))
    return per


def best_market_trades(jobs, kind="real", usd=200.0):
    """ONE trade per event: the market with the tightest entry spread at decision time (known then). returns list of (t, match, res)."""
    ev = {}
    for j in jobs:
        r = j.get("res_exe")
        if j["kind"] != kind or not r or "pnl_usd" not in r or r["sp_in"] is None: continue
        ev.setdefault((j["m"], round(j["t"], 4), j["fav"]), []).append(j)
    out = []
    for key, js in ev.items():
        b = min(js, key=lambda j: (j["res_exe"]["sp_in"], -j["res_exe"]["spent"])); out.append((b["t"], key[0], b["res_exe"], b))
    return sorted(out, key=lambda x: x[0])


def cap_day(trades, cap=2000.0):
    """take trades in time order per UTC day until cumulative spent would exceed cap. returns (list kept)"""
    spent = {}; kept = []
    for t, m, r, j in trades:
        d = time.strftime("%Y%m%d", time.gmtime(t))
        if spent.get(d, 0.0) + r["spent"] > cap + 1e-9: continue
        spent[d] = spent.get(d, 0.0) + r["spent"]; kept.append((t, m, r, j))
    return kept


def report(M, jobs, book_ooo, L, delay, usd):
    out = dict(L=L, delay=delay, usd=usd, matches=len(M), kept_kills=sum(len(m["kept"]) for m in M), raw_kills=sum(len(m["K"]) for m in M), book_rows_out_of_order=book_ooo)
    # 1 replication of P270 'state' variant (top of book, entry-only fee 0.03)
    out["replicate_state_15s_net03_top"] = summarize(per_event(jobs, "real", "net03", lambda j: None if not j["res_top"] else 100 * j["res_top"]["net03_top_entry_only"]))
    out["replicate_gross_top"] = summarize(per_event(jobs, "real", "g", lambda j: None if not j["res_top"] else 100 * j["res_top"]["gross_top"]))
    out["P270_reference"] = dict(state_15s_net03_95_mean_c=-2.4137669667906483, n_used=3764, n_events=4625, row_15s_gross_c=-1.96, no_edge_c=-2.572, source="it/IT-2026-12-06-0230Z-P269-P270-P268-results/P270-ps-score/result.json bff7690a15")
    # 2 decomposition
    f = lambda key: (lambda j: None if not j["res_top"] or j["res_top"].get(key) is None else 100 * j["res_top"][key])
    dm = lambda j: None if not j["res_top"] or j["res_top"]["mid_in"] is None or j["res_top"]["mid_out"] is None else 100 * (j["res_top"]["mid_out"] - j["res_top"]["mid_in"])
    dec = {}
    for kind_name, kind in (("kills", "real"),):
        dec["d_mid_c"] = summarize(per_event(jobs, kind, "dm", dm)); dec["spread_entry_c"] = summarize(per_event(jobs, kind, "s", f("sp_in")))
        dec["spread_exit_c"] = summarize(per_event(jobs, kind, "s", f("sp_out")))
        dec["gross_c"] = out["replicate_gross_top"]
    pl = []
    for r in range(1000):
        k = "pl%d" % r
        if not any(j["kind"] == k for j in jobs[:1]) and r > 0 and not any(j["kind"] == k for j in jobs): break
        s = summarize(per_event(jobs, k, "dm", dm)); sp = summarize(per_event(jobs, k, "s", f("sp_in"))); sx = summarize(per_event(jobs, k, "s", f("sp_out")))
        g = summarize(per_event(jobs, k, "g", lambda j: None if not j["res_top"] else 100 * j["res_top"]["gross_top"]))
        if s.get("n") and g.get("n"): pl.append(dict(d_mid=s["mean"], sp_in=sp["mean"], sp_out=sx["mean"], gross=g["mean"], resid=g["mean"] + sp["mean"]))
    dec["placebo_draws"] = len(pl)
    if pl:
        dec["placebo_d_mid_mean_c"] = st.mean(x["d_mid"] for x in pl); dec["placebo_d_mid_range_c"] = [min(x["d_mid"] for x in pl), max(x["d_mid"] for x in pl)]
        dec["placebo_resid_gross_plus_entry_spread_mean_c"] = st.mean(x["resid"] for x in pl); dec["placebo_spread_entry_c"] = st.mean(x["sp_in"] for x in pl); dec["placebo_spread_exit_c"] = st.mean(x["sp_out"] for x in pl)
    if dec["d_mid_c"].get("n"):
        dec["P270_style_residual_c"] = dec["gross_c"]["mean"] + dec["spread_entry_c"]["mean"]
        dec["residual_split"] = dict(info_d_mid_c=dec["d_mid_c"]["mean"], spread_decay_c=(dec["spread_entry_c"]["mean"] - dec["spread_exit_c"]["mean"]) / 2,
                                     note="residual = d_mid + (spread_entry - spread_exit)/2 exactly; the second term is not information")
    out["decomposition"] = dec
    # 3 executable
    ex = {}
    tr = best_market_trades(jobs, "real", usd)
    ex["events_with_trade"] = len(tr)
    if tr:
        full = [r for t, m, r, j in tr if r["fill_frac"] >= 0.999]
        ex["share_fully_filled_at_usd"] = len(full) / len(tr); ex["median_fill_usd"] = st.median(r["spent"] for t, m, r, j in tr); ex["depth_known_share"] = sum(1 for t, m, r, j in tr if r["depth_known"]) / len(tr)
        ex["median_exit_sold_frac"] = st.median(r["exit_sold_frac"] for t, m, r, j in tr)
        per = {}
        for t, m, r, j in tr: per.setdefault(m, []).append(r["net_c_per_share"])
        ex["net_c_per_share_all"] = summarize(per)
        perd = {}
        for t, m, r, j in tr: perd.setdefault(m, []).append(r["pnl_usd"])
        ex["net_usd_per_trade_all"] = summarize(perd)
        ex["total_pnl_usd_all"] = sum(r["pnl_usd"] for t, m, r, j in tr); ex["total_spent_usd_all"] = sum(r["spent"] for t, m, r, j in tr)
        ex["mean_fee_in_c_per_share"] = 100 * st.mean(r["fee_in"] / r["shares"] for t, m, r, j in tr); ex["mean_fee_out_c_per_share"] = 100 * st.mean(r["fee_out"] / r["shares"] for t, m, r, j in tr)
        span = max(m["t1"] for m in M) - min(m["t0"] for m in M); days = max(span / 86400.0, 1e-9); ex["window_days"] = days
        capped = cap_day(tr); ex["capped_2000_per_day"] = dict(trades=len(capped), pnl_usd=sum(r["pnl_usd"] for t, m, r, j in capped), spent=sum(r["spent"] for t, m, r, j in capped),
                                                          pnl_usd_per_day_window=sum(r["pnl_usd"] for t, m, r, j in capped) / days)
        subs = {"spread_in_le_1c": lambda r, j: r["sp_in"] is not None and r["sp_in"] <= 0.01 + 1e-9,
                "full_fill_within_1c": lambda r, j: r["fill_frac"] >= .999 and r["within1c"] >= usd,
                "kill_not_ending_round": lambda r, j: not j["ends"],
                "kill_ending_round": lambda r, j: j["ends"]}
        if any(j["fl"] for j in jobs if j["kind"] == "real"):
            subs["drop_ooo_upper_bound"] = lambda r, j: not (j["fl"] and (j["fl"]["dup"] or j["fl"]["not_in_ref"] or j["fl"]["after_reg"] or j["fl"]["late"]))
            subs["drop_ooo_lower_bound"] = lambda r, j: not (j["fl"] and (j["fl"]["dup"] or j["fl"]["not_in_ref"]))
        ex["subsets"] = {}
        for name, fn in subs.items():
            sel = [(t, m, r, j) for t, m, r, j in tr if fn(r, j)]; per = {}
            for t, m, r, j in sel: per.setdefault(m, []).append(r["net_c_per_share"])
            ex["subsets"][name] = dict(trades=len(sel), net_c_per_share=summarize(per), pnl_usd=sum(r["pnl_usd"] for t, m, r, j in sel))
        # decision-time breakeven: edge needed
        ex["mean_spread_entry_c"] = 100 * st.mean(r["sp_in"] for t, m, r, j in tr if r["sp_in"] is not None)
    out["executable"] = ex
    return out


def main(argv):
    if len(argv) < 2: print(__doc__); return 2
    a = argv; g = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    L = g("--L", 0.5); delay = g("--delay", 1.0); usd = g("--usd", 200.0); npl = g("--nplacebo", 20)
    M, jobs, bo = run(a[0], a[1], L, delay, usd, npl, "--ooo" in a)
    res = report(M, jobs, bo, L, delay, usd)
    if "--ooo" in a: res["kill_parity_with_audit_ps_inround"] = run.parity
    print(json.dumps(res, indent=1, default=str))
    if "--out" in a: json.dump(res, open(a[a.index("--out") + 1], "w"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main(sys.argv[1:]))
