#!/usr/bin/env python3
"""Planted-case tests for known_faults_check.py: a clean cell passes, and each
planted fault fails on its own ID. Run: python3 -I test_known_faults_check.py"""
import csv, json, os, subprocess, sys, tempfile, copy

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "known_faults_check.py")
OCOLS = ["client_order_id", "strategy_id", "instrument_id", "side", "quantity", "filled_qty", "avg_px",
         "time_in_force", "liquidity_side", "status", "commissions", "ts_last"]
PCOLS = ["position_id", "strategy_id", "instrument_id", "entry", "peak_qty", "avg_px_open", "realized_pnl",
         "ts_closed", "is_snapshot"]
T0 = 1796829000  # 9 Dec 2026 15:10Z

MAN = {"cell": "TEST", "guard_hard": True, "guard_floor": 90, "guard_in_code_sha": True,
       "replay_code_sha": "abc123", "live_code_sha": "abc123", "substitutions": [],
       "live_hours_utc": "15-16", "price_source": "own_book", "settlement_source": "own_outcome",
       "nobid_fix": True, "unit": "mfw-test-20261210T010000Z.service", "score_tool_sha": "9dd1456e23",
       "score_keys": ["file", "strategy_id"], "start_kind": "new", "loss_seed": 0,
       "taker_delay_ms": 150, "network_ms": 29, "latency_applied_by": "replay_harness",
       "delay_test": False, "fit_window_end": "2026-12-01", "oos_window_start": "2026-12-02",
       "oos_window_end": "2026-12-09", "truth_rule": "metar_speci", "pnl_graded_on": "polymarket_outcome"}


def market(cid, t, up_px, dn_px, q_up, q_dn, up_wins):
    up, dn = f"{cid}-111.POLYMARKET", f"{cid}-222.POLYMARKET"
    orders, pos = [], []
    for inst, px, q, win, oid in ((up, up_px, q_up, up_wins, "u"), (dn, dn_px, q_dn, not up_wins, "d")):
        if q <= 0:
            continue
        orders.append({"client_order_id": f"O-{cid}-{oid}", "strategy_id": "MAKER-000", "instrument_id": inst,
                       "side": "BUY", "quantity": q, "filled_qty": q, "avg_px": px, "time_in_force": "GTC",
                       "liquidity_side": "MAKER", "status": "FILLED", "commissions": "['0 pUSD']", "ts_last": int(t * 1e9)})
        pnl = q * ((1 if win else 0) - px)
        pos.append({"position_id": f"{inst}-MAKER-000", "strategy_id": "MAKER-000", "instrument_id": inst, "entry": "BUY",
                    "peak_qty": q, "avg_px_open": px, "realized_pnl": f"{pnl:.6f} pUSD", "ts_closed": int((t + 600) * 1e9),
                    "is_snapshot": "False"})
    return orders, pos


def write(path, cols, rows):
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def run(d, orders, pos, man, extra=(), types="two_sided"):
    write(os.path.join(d, "o.csv"), OCOLS, orders)
    write(os.path.join(d, "p.csv"), PCOLS, pos)
    with open(os.path.join(d, "m.json"), "w") as fh:
        json.dump(man, fh)
    with open(os.path.join(d, "dec.jsonl"), "w") as fh:
        for i in range(4):
            fh.write(json.dumps({"t": T0 + i * 1800, "action": "quote"}) + "\n")
    units = os.path.join(d, "units.txt")
    if not os.path.exists(units):
        with open(units, "w") as fh:
            fh.write("mfw-k2s-tp3-20261208T010000Z.service loaded active running\n")
    cmd = [sys.executable, "-I", SCRIPT, "--type", types, "--orders", os.path.join(d, "o.csv"),
           "--positions", os.path.join(d, "p.csv"), "--manifest", os.path.join(d, "m.json"),
           "--decisions", os.path.join(d, "dec.jsonl"), "--units", units, "--today", "2026-12-10"] + list(extra)
    r = subprocess.run(cmd, capture_output=True, text=True)
    verdicts = {}
    for line in r.stdout.splitlines():
        if line.startswith("KF-"):
            parts = line.split()
            verdicts[parts[0]] = parts[1]
    return r.returncode, verdicts, r.stdout


def base():
    o1, p1 = market("0xaaa", T0, 0.48, 0.47, 50, 50, True)
    o2, p2 = market("0xbbb", T0 + 3000, 0.50, 0.46, 40, 40, False)
    return o1 + o2, p1 + p2


def main():
    fails = 0

    def check(name, cond, out=""):
        nonlocal fails
        print(("PASS " if cond else "FAIL ") + name)
        if not cond:
            fails += 1
            print(out)

    with tempfile.TemporaryDirectory() as d:
        o, p = base()
        rc, v, out = run(d, o, p, MAN)
        check("clean two-sided cell -> GATE PASS", rc == 0 and all(x in ("PASS", "N/A") for x in v.values()), out)

        o2, p2 = market("0xccc", T0 + 100, 0.60, 0.50, 30, 30, True)
        rc, v, out = run(d, o + o2, p + p2, MAN)
        check("KF-01 planted pair 1.10", v.get("KF-01") == "FAIL" and rc == 1, out)

        o3, p3 = market("0xddd", T0 + 200, 0.45, 0.45, 100, 20, False)
        rc, v, out = run(d, o + o3, p + p3, MAN)
        check("KF-02 planted 80-share losing leftover", v.get("KF-02") == "FAIL", out)

        m = dict(MAN, nobid_fix=False)
        rc, v, out = run(d, o, p, m, types="taker")
        check("KF-03 nobid_fix false", v.get("KF-03") == "FAIL", out)

        oo = copy.deepcopy(o)
        oo[0]["time_in_force"] = "IOC"
        oo[0]["liquidity_side"] = "MAKER"
        rc, v, out = run(d, oo, p, MAN, types="taker")
        check("KF-04 IOC filled as MAKER", v.get("KF-04") == "FAIL", out)

        m = dict(MAN, guard_hard=False)
        rc, v, out = run(d, o, p, m)
        check("KF-05 guard off", v.get("KF-05") == "FAIL", out)

        m = dict(MAN, substitutions=["full Binance feed for 600-quote deque"])
        rc, v, out = run(d, o, p, m)
        check("KF-06 buffer substitution", v.get("KF-06") == "FAIL", out)

        m = dict(MAN, live_hours_utc="0-23")
        rc, v, out = run(d, o, p, m)
        check("KF-07 live hours not covered", v.get("KF-07") == "FAIL", out)

        m = dict(MAN, price_source="gamma_bestAsk")
        rc, v, out = run(d, o, p, m)
        check("KF-08 YES from Gamma bestAsk", v.get("KF-08") == "FAIL", out)

        tc = os.path.join(d, "truth.csv")
        write(tc, ["station", "date", "model_bucket", "settled_bucket"],
              [{"station": "KHOU", "date": "2026-12-0%d" % i, "model_bucket": "60-61", "settled_bucket": "60-61" if i > 2 else "62-63"} for i in range(1, 10)])
        rc, v, out = run(d, o, p, MAN, extra=["--truth-check", tc], types="temperature")
        check("KF-09 truth mismatch 2/9", v.get("KF-09") == "FAIL", out)

        lg = os.path.join(d, "start.log")
        open(lg, "w").write("starting node\n")
        m = dict(MAN, live=True, v3_routing=True)
        rc, v, out = run(d, o, p, m, extra=["--log", lg])
        check("KF-10 live without V3 line", v.get("KF-10") == "FAIL", out)
        open(lg, "w").write("LIVE V3 ROUTING: on\n")
        rc, v, out = run(d, o, p, m, extra=["--log", lg])
        check("KF-10 live with V3 line passes", v.get("KF-10") == "PASS", out)

        with open(os.path.join(d, "units.txt"), "w") as fh:
            fh.write("mfw-test-20261209T000500Z.service loaded active running\n")
        rc, v, out = run(d, o, p, MAN)
        check("KF-11 same cell already running (daily restart duplicate)", v.get("KF-11") == "FAIL", out)
        os.remove(os.path.join(d, "units.txt"))

        so = copy.deepcopy(o) + [{"client_order_id": "O-s", "strategy_id": "MAKER-000", "instrument_id": "0xaaa-111.POLYMARKET",
                                   "side": "SELL", "quantity": 10, "filled_qty": 10, "avg_px": 0.9, "time_in_force": "IOC",
                                   "liquidity_side": "TAKER", "status": "FILLED", "commissions": "", "ts_last": int(T0 * 1e9)}]
        m = dict(MAN, score_tool_sha="bc11d8ae84")
        rc, v, out = run(d, so, p, m)
        check("KF-12 known SELL-as-BUY scorer", v.get("KF-12") == "FAIL", out)

        rc, v, out = run(d, o, p + [p[0]], MAN)
        check("KF-13 duplicate position rows", v.get("KF-13") == "FAIL", out)

        m = dict(MAN, start_kind="restart", loss_seed=0, account_seed=-110.23)
        rc, v, out = run(d, o, p, m)
        check("KF-14 restart seeded 0 vs account -110.23", v.get("KF-14") == "FAIL", out)

        m = dict(MAN, latency_applied_by="sandbox_latencymodel")
        rc, v, out = run(d, o, p, m)
        check("KF-15 inert sandbox LatencyModel", v.get("KF-15") == "FAIL", out)

        m = dict(MAN, delay_test=True, bar_resolution_s=300, delay_s=0.25, planted_fail_case=False)
        rc, v, out = run(d, o, p, m)
        check("KF-16 5-min bars for a 250 ms delay", v.get("KF-16") == "FAIL", out)

        m = dict(MAN, fit_window_end="2026-11-29", oos_window_start="2026-11-13", oos_window_end="2026-11-29")
        rc, v, out = run(d, o, p, m)
        check("KF-17 in-sample split (LST-11 case)", v.get("KF-17") == "FAIL", out)

        m = dict(MAN)
        del m["replay_code_sha"]
        rc, v, out = run(d, o, p, m)
        check("missing evidence blocks the gate", v.get("KF-06") == "MISSING" and rc == 1, out)

    print(f"{'ALL PASS' if fails == 0 else str(fails) + ' FAILED'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
