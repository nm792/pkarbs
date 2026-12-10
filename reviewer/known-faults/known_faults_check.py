#!/usr/bin/env python3
"""known_faults_check.py - run every applicable known fault against a replay.

Standing rule (Nick, 10 Dec 2026 00:52:23Z, card "Yes, standing rule"): no start
card for a new or cloned cell without this script's pasted output. The list of
faults, their history and the manifest keys live in KNOWN-FAULTS.md next to
this file. This script only reads files; it never touches a cell or a server.

Inputs (all optional except --type; a check whose evidence is absent prints
MISSING, which blocks the card the same as FAIL):
  --type        cell type(s), comma list: two_sided, maker, taker, mece,
                temperature, live
  --orders      Nautilus orders/fills report CSV(s) from the replay (repeatable)
  --positions   Nautilus positions_report CSV(s) from the replay (repeatable)
  --decisions   replay decision log, JSON lines
  --live-decisions  live decision log on the SAME inputs, JSON lines (KF-06)
  --manifest    replay manifest JSON (keys listed in KNOWN-FAULTS.md)
  --books       CSV ts,instrument_id,best_bid,best_ask[,ask_size] (KF-03/04/08)
  --units       text listing of running units, e.g. systemctl output (KF-11)
  --log         replay/start log text to grep (KF-10)
  --truth-check CSV station,date,model_bucket,settled_bucket (KF-09)

Exit 0 only when every applicable fault is PASS. Python 3 standard library only.
"""
import argparse, csv, json, re, sys, hashlib, os
from collections import defaultdict, Counter
from datetime import datetime, timezone, date

VERSION = "kfc-1.0 (10 Dec 2026)"
KNOWN_BAD_SCORERS = {"bc11d8ae84"}  # pkarbs settle.py copy that scores SELL as BUY (KF-12)
ALL_TYPES = {"two_sided", "maker", "taker", "mece", "temperature", "live"}

# fault id -> (title, types it applies to; "*" = every cell)
FAULTS = [
    ("KF-01", "pair cost over $1 on two-sided cells", {"two_sided"}),
    ("KF-02", "one-sided leftovers", {"two_sided"}),
    ("KF-03", "no-bid fills (Nautilus core bid/ask never set)", {"taker", "mece", "temperature"}),
    ("KF-04", "resting remainder overfill / fill bigger than depth", {"taker", "mece", "temperature"}),
    ("KF-05", "worst-case loss guard: present, counted, sized to room", "*"),
    ("KF-06", "decision parity, replay vs live code (no substitution)", "*"),
    ("KF-07", "backtest hours vs live entry hours", "*"),
    ("KF-08", "each token priced from its own asks, settled on its own outcome", "*"),
    ("KF-09", "SPECI truth rule declared and checked", {"temperature"}),
    ("KF-10", "Exchange V3 signing for live orders", {"live"}),
    ("KF-11", "duplicate daily-restart units", "*"),
    ("KF-12", "sells scored as buys", "*"),
    ("KF-13", "restarts merged / double counted in scoring", "*"),
    ("KF-14", "loss seed carried wrong on restart or clone", "*"),
    ("KF-15", "latency: 150 ms taker + 29 ms network, actually applied", "*"),
    ("KF-16", "delay test at a resolution coarser than the delay", "*"),
    ("KF-17", "approved on in-sample days (no fresh out-of-sample window)", "*"),
]


# ---------------------------------------------------------------- helpers
def num(x, default=None):
    if x is None:
        return default
    s = str(x).strip()
    if not s:
        return default
    s = s.split()[0].strip("[]'\"")
    try:
        return float(s)
    except ValueError:
        return default


def ts_seconds(x):
    """Nautilus ns int, epoch seconds, or ISO text -> epoch seconds (float)."""
    if x is None or str(x).strip() == "":
        return None
    s = str(x).strip()
    try:
        v = float(s)
        if v > 1e17:
            return v / 1e9
        if v > 1e14:
            return v / 1e6
        if v > 1e11:
            return v / 1e3
        return v
    except ValueError:
        pass
    s = s.replace(" ", "T", 1)
    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?(.*)$", s)
    if not m:
        return None
    base = datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    frac = float(m.group(2)) if m.group(2) else 0.0
    return base.timestamp() + frac


def market_of(instrument_id):
    """'<condition_id>-<token_id>.POLYMARKET' -> condition id."""
    s = str(instrument_id).split(".")[0]
    return s.split("-")[0]


def read_csvs(paths):
    rows = []
    for p in paths or []:
        with open(p, newline="") as fh:
            for r in csv.DictReader(fh):
                r["_file"] = os.path.basename(p)
                rows.append(r)
    return rows


def read_jsonl(path):
    out = []
    if not path:
        return out
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    out.append({"_unparsed": line})
    return out


def sha16(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()[:16]


class Fill:
    __slots__ = ("file", "strategy", "inst", "mkt", "side", "qty", "px", "fee", "tif", "liq", "ts", "oqty", "status", "oid")

    def __init__(self, r):
        self.file = r.get("_file", "")
        self.strategy = r.get("strategy_id", "")
        self.inst = r.get("instrument_id", "")
        self.mkt = market_of(self.inst)
        self.side = (r.get("side") or r.get("order_side") or "").upper()
        self.qty = num(r.get("filled_qty"), None)
        if self.qty is None:
            self.qty = num(r.get("last_qty"), 0.0)
        self.px = num(r.get("avg_px"), None)
        if self.px is None:
            self.px = num(r.get("last_px"), num(r.get("price"), 0.0))
        self.fee = num(r.get("commissions") or r.get("commission"), 0.0) or 0.0
        self.tif = (r.get("time_in_force") or "").upper()
        self.liq = (r.get("liquidity_side") or "").upper()
        self.ts = ts_seconds(r.get("ts_last") or r.get("ts_event") or r.get("ts_init"))
        self.oqty = num(r.get("quantity"), None)
        self.status = (r.get("status") or "").upper()
        self.oid = r.get("client_order_id", "")


# ---------------------------------------------------------------- result sink
class Report:
    def __init__(self):
        self.lines = []
        self.blocking = 0

    def add(self, fid, title, verdict, detail):
        self.lines.append((fid, verdict, title, detail))
        if verdict in ("FAIL", "MISSING"):
            self.blocking += 1


def need(man, key):
    return key in man and man[key] not in (None, "")


# ---------------------------------------------------------------- per-market build
def build_markets(positions, fills):
    """Per market: token -> {qty, cost, payout(None|0|1), pnl}. Positions report preferred."""
    mk = defaultdict(lambda: defaultdict(lambda: {"qty": 0.0, "cost": 0.0, "payout": None, "pnl": None}))
    src = None
    if positions:
        src = "positions_report"
        for r in positions:
            if str(r.get("is_snapshot", "False")).lower() == "true":
                continue
            if (r.get("entry") or "").upper() not in ("BUY", ""):
                continue
            inst = r.get("instrument_id", "")
            q = num(r.get("peak_qty"), 0.0) or 0.0
            px = num(r.get("avg_px_open"), 0.0) or 0.0
            pnl = num(r.get("realized_pnl"), None)
            t = mk[market_of(inst)][inst]
            t["qty"] += q
            t["cost"] += q * px
            if pnl is not None:
                t["pnl"] = (t["pnl"] or 0.0) + pnl
                if q > 0 and (r.get("ts_closed") or "").strip():
                    pay = (pnl + q * px) / q
                    t["payout"] = 1 if pay > 0.5 else 0
    elif fills:
        src = "orders/fills report (BUY fills)"
        for f in fills:
            if f.side != "BUY" or not f.qty:
                continue
            t = mk[f.mkt][f.inst]
            t["qty"] += f.qty
            t["cost"] += f.qty * f.px
    return mk, src


# ---------------------------------------------------------------- checks
def kf01(rep, types, mk, src, man, a):
    fid, title = "KF-01", FAULTS[0][1]
    two = {m: toks for m, toks in mk.items() if len([t for t in toks.values() if t["qty"] > 0]) >= 2}
    if not mk:
        return rep.add(fid, title, "MISSING", "no --positions or --orders given")
    over, worst, paired_pnl = [], (None, 0.0), 0.0
    for m, toks in two.items():
        legs = sorted([t for t in toks.values() if t["qty"] > 0], key=lambda t: -t["qty"])[:2]
        pc = sum(t["cost"] / t["qty"] for t in legs)
        matched = min(t["qty"] for t in legs)
        paired_pnl += matched * (1.0 - pc)
        if pc > 1.0 + a.pair_tol:
            over.append((m, pc, matched))
        if pc > worst[1]:
            worst = (m, pc)
    cap = man.get("pair_cap")
    share = len(over) / len(two) if two else 0.0
    det = (f"{len(over)}/{len(two)} two-sided markets paid > ${1 + a.pair_tol:.2f} for the pair; worst {worst[1]:.3f} "
           f"({worst[0][:10] if worst[0] else '-'}); matched-pair P&L {paired_pnl:+.2f}; pair_cap in manifest: {cap}; src {src}")
    rep.add(fid, title, "FAIL" if share > a.pair_max_share else "PASS", det)


def kf02(rep, types, mk, src, man, a):
    fid, title = "KF-02", FAULTS[1][1]
    if not mk:
        return rep.add(fid, title, "MISSING", "no --positions or --orders given")
    worst_cost, worst_m, tot_cost, tot_pnl, known, n_left, spend = 0.0, None, 0.0, 0.0, True, 0, 0.0
    for m, toks in mk.items():
        legs = sorted([t for t in toks.values() if t["qty"] > 0], key=lambda t: -t["qty"])
        if not legs:
            continue
        spend += sum(t["cost"] for t in legs)
        heavy = legs[0]
        other = legs[1]["qty"] if len(legs) > 1 else 0.0
        left = heavy["qty"] - other
        if left <= 1e-9:
            continue
        n_left += 1
        avg = heavy["cost"] / heavy["qty"]
        c = left * avg
        tot_cost += c
        if c > worst_cost:
            worst_cost, worst_m = c, m
        if heavy["payout"] is None:
            known = False
        else:
            tot_pnl += left * (heavy["payout"] - avg)
    pnl_txt = f"{tot_pnl:+.2f}" if known else "unknown (no settled payout)"
    det = (f"{n_left} markets with unpaired shares; leftover cost {tot_cost:.2f} of spend {spend:.2f}; "
           f"worst market {worst_cost:.2f} ({worst_m[:10] if worst_m else '-'}); leftover P&L {pnl_txt}; limit {a.leftover_max:.2f}")
    bad = worst_cost > a.leftover_max or (known and tot_pnl < -a.leftover_max)
    rep.add(fid, title, "FAIL" if bad else "PASS", det)


def kf03(rep, types, fills, books, man, a):
    fid, title = "KF-03", FAULTS[2][1]
    if not fills:
        return rep.add(fid, title, "MISSING", "no --orders given")
    ioc = [f for f in fills if f.side == "BUY" and f.tif in ("IOC", "FOK")]
    zero = defaultdict(int)
    total = defaultdict(int)
    for f in ioc:
        total[f.inst] += 1
        if not f.qty:
            zero[f.inst] += 1
    dead = [i for i in total if total[i] >= 2 and zero[i] == total[i]]
    bad_book = 0
    if books:
        for f in ioc:
            if f.qty:
                continue
            b = books.at(f.inst, f.ts)
            lim = f.px
            if b and b.get("ask") is not None and lim and b["ask"] <= lim + 1e-9:
                bad_book += 1
    fix = man.get("nobid_fix")
    det = (f"{len(ioc)} IOC/FOK buys; {len(dead)} tokens where every IOC buy got 0 fill; "
           f"{bad_book} zero-fill buys with own ask <= limit (books {'given' if books else 'not given'}); manifest nobid_fix={fix}")
    if fix is None:
        return rep.add(fid, title, "MISSING", det + " (state nobid_fix true/false)")
    rep.add(fid, title, "FAIL" if (fix is not True or dead or bad_book) else "PASS", det)


def kf04(rep, types, fills, books, man, a):
    fid, title = "KF-04", FAULTS[3][1]
    if not fills:
        return rep.add(fid, title, "MISSING", "no --orders given")
    maker_ioc = [f for f in fills if f.tif in ("IOC", "FOK") and f.liq == "MAKER" and f.qty]
    over = [f for f in fills if f.oqty is not None and f.qty and f.qty > f.oqty + 1e-9]
    deep = 0
    if books and books.has_size:
        for f in fills:
            if f.side == "BUY" and f.liq == "TAKER" and f.qty:
                b = books.at(f.inst, f.ts)
                if b and b.get("ask_size") is not None and f.qty > b["ask_size"] + 1e-9:
                    deep += 1
    det = (f"{len(maker_ioc)} IOC/FOK orders filled as MAKER (resting remainder); {len(over)} fills above order size; "
           f"{deep} taker buys above shown ask size ({'checked' if books and books.has_size else 'no ask_size column'})")
    rep.add(fid, title, "FAIL" if (maker_ioc or over or deep) else "PASS", det)


def kf05(rep, types, positions, decisions, fills, man, a):
    fid, title = "KF-05", FAULTS[4][1]
    floor = num(man.get("guard_floor"))
    hard = man.get("guard_hard")
    in_sha = man.get("guard_in_code_sha")
    missing = [k for k, v in (("guard_floor", floor), ("guard_hard", hard), ("guard_in_code_sha", in_sha)) if v is None]
    # realized path by close time
    ev = []
    for r in positions or []:
        if str(r.get("is_snapshot", "False")).lower() == "true":
            continue
        p = num(r.get("realized_pnl"))
        t = ts_seconds(r.get("ts_closed") or r.get("ts_last"))
        if p is not None and t is not None:
            ev.append((t, p))
    ev.sort()
    seed = num(man.get("loss_seed"), 0.0) or 0.0
    run, low = seed, seed
    for _, p in ev:
        run += p
        low = min(low, run)
    latched = [d for d in decisions if "loss_stop" in json.dumps(d)]
    room_sized = sum(1 for f in fills if f.side == "BUY" and f.oqty and abs(f.oqty * 100 - round(f.oqty * 100)) > 1e-6)
    det = (f"guard_hard={hard} guard_floor={floor} guard_in_code_sha={in_sha}; realized path seed {seed:+.2f} low {low:+.2f} end {run:+.2f}; "
           f"loss_stop events in decisions: {len(latched)}; bids sized below 0.01-share grid (room-sized): {room_sized}")
    if floor is not None and ev and run > -floor and run - (-floor) < a.room_warn:
        det += f"; END ROOM {run + floor:.2f} < {a.room_warn:.2f}: next bid latches the hard guard (report by worst case, not realized)"
    if missing:
        return rep.add(fid, title, "MISSING", det + f" (manifest lacks {', '.join(missing)})")
    breach = floor is not None and ev and low < -floor - a.guard_overshoot
    bad = (hard is not True) or (in_sha is not True) or breach
    rep.add(fid, title, "FAIL" if bad else "PASS", det + (f"; BREACH beyond -{floor:.0f} by >{a.guard_overshoot:.0f}" if breach else ""))


def _strip_times(d):
    return {k: v for k, v in d.items() if not re.match(r"^(t|ts|time|ts_.*|.*_ts|elapsed.*|lat.*|wall.*)$", k)}


def kf06(rep, types, decisions, live_decisions, man, a):
    fid, title = "KF-06", FAULTS[5][1]
    rs, ls, subs = man.get("replay_code_sha"), man.get("live_code_sha"), man.get("substitutions")
    if rs is None or ls is None or subs is None:
        return rep.add(fid, title, "MISSING", "manifest needs replay_code_sha, live_code_sha and substitutions ([] if none)")
    det = f"replay sha {rs} vs live sha {ls}; substitutions {subs}"
    bad = (str(rs) != str(ls)) or bool(subs)
    if live_decisions:
        A = Counter(json.dumps(_strip_times(d), sort_keys=True) for d in decisions)
        B = Counter(json.dumps(_strip_times(d), sort_keys=True) for d in live_decisions)
        inter = sum((A & B).values())
        denom = max(sum(A.values()), sum(B.values())) or 1
        par = inter / denom
        det += f"; decision parity {inter}/{denom} = {par:.1%}"
        bad = bad or par < 1.0
    else:
        det += "; no --live-decisions (sha equality only; give a live log on the same inputs where one exists)"
    rep.add(fid, title, "FAIL" if bad else "PASS", det)


def parse_hours(s):
    if s is None:
        return None
    s = str(s).strip().lower()
    if s in ("all", "24h", "0-23"):
        return set(range(24))
    out = set()
    for part in s.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            x, y = [int(v) for v in part.split("-")]
            rng = range(x, y + 1) if x <= y else list(range(x, 24)) + list(range(0, y + 1))
            out.update(rng)
        else:
            out.add(int(part))
    return out


def kf07(rep, types, decisions, fills, man, a):
    fid, title = "KF-07", FAULTS[6][1]
    live = parse_hours(man.get("live_hours_utc"))
    if live is None:
        return rep.add(fid, title, "MISSING", "manifest needs live_hours_utc (e.g. \"16-23\" or \"all\")")
    ts = [ts_seconds(d.get("t") or d.get("ts")) for d in decisions]
    ts = [t for t in ts if t]
    srcname = "decisions"
    if not ts:
        ts = [f.ts for f in fills if f.ts]
        srcname = "fills"
    if not ts:
        return rep.add(fid, title, "MISSING", "no timestamps in --decisions or --orders")
    hours = Counter(datetime.fromtimestamp(t, timezone.utc).hour for t in ts)
    days = sorted({datetime.fromtimestamp(t, timezone.utc).date().isoformat() for t in ts})
    wd = sorted({datetime.fromtimestamp(t, timezone.utc).strftime("%a") for t in ts})
    empty = sorted(h for h in live if hours.get(h, 0) < a.min_per_hour)
    det = (f"live entry hours UTC {sorted(live)}; replay {srcname} cover {len(days)} days {days[0]}..{days[-1]}, weekdays {wd}; "
           f"live hours with < {a.min_per_hour} replay events: {empty or 'none'}")
    rep.add(fid, title, "FAIL" if empty else "PASS", det)


def kf08(rep, types, fills, books, man, a):
    fid, title = "KF-08", FAULTS[7][1]
    ps, st = man.get("price_source"), man.get("settlement_source")
    det = f"manifest price_source={ps} settlement_source={st}"
    if ps is None or st is None:
        return rep.add(fid, title, "MISSING", det + " (need price_source \"own_book\" and settlement_source \"own_outcome\")")
    bad = ps != "own_book" or st != "own_outcome"
    under = 0
    if books:
        for f in fills:
            if f.side == "BUY" and f.liq == "TAKER" and f.qty:
                b = books.at(f.inst, f.ts)
                if b and b.get("ask") is not None and f.px < b["ask"] - 1e-9:
                    under += 1
        det += f"; taker buys below own best ask: {under}"
    else:
        det += "; no --books (fill-vs-own-ask not checked)"
    rep.add(fid, title, "FAIL" if (bad or under) else "PASS", det)


def kf09(rep, types, man, a):
    fid, title = "KF-09", FAULTS[8][1]
    tr, gr = man.get("truth_rule"), man.get("pnl_graded_on")
    det = f"truth_rule={tr} pnl_graded_on={gr}"
    if tr is None or gr is None:
        return rep.add(fid, title, "MISSING", det + " (truth_rule metar_speci|routine_only|hko; pnl_graded_on polymarket_outcome)")
    bad = gr != "polymarket_outcome" or tr not in ("metar_speci", "routine_only", "hko")
    if a.truth_check:
        n = mis = 0
        with open(a.truth_check, newline="") as fh:
            for r in csv.DictReader(fh):
                n += 1
                if str(r.get("model_bucket")).strip() != str(r.get("settled_bucket")).strip():
                    mis += 1
        rate = mis / n if n else 1.0
        det += f"; model truth vs settled bucket mismatch {mis}/{n} = {rate:.2%} (limit {a.truth_max:.1%})"
        bad = bad or rate > a.truth_max
    else:
        det += "; no --truth-check (rule declared only; the 8 Dec rules-text vs outcomes dispute stays open)"
    rep.add(fid, title, "FAIL" if bad else "PASS", det)


def kf10(rep, types, man, a):
    fid, title = "KF-10", FAULTS[9][1]
    v3 = man.get("v3_routing")
    seen = None
    if a.log:
        with open(a.log, errors="replace") as fh:
            seen = any("LIVE V3 ROUTING: on" in line for line in fh)
    det = f"manifest v3_routing={v3}; start log 'LIVE V3 ROUTING: on' {'seen' if seen else ('not seen' if seen is False else 'not checked (no --log)')}"
    if v3 is None or seen is None:
        return rep.add(fid, title, "MISSING", det)
    rep.add(fid, title, "PASS" if (v3 is True and seen) else "FAIL", det)


def unit_base(name):
    n = re.sub(r"\.service$", "", name.strip())
    n = re.sub(r"[-_]?\d{8}T\d{6}Z?", "", n)
    n = re.sub(r"[-_]?\d{8}", "", n)
    return n


def kf11(rep, types, man, a):
    fid, title = "KF-11", FAULTS[10][1]
    unit = man.get("unit")
    if not a.units:
        return rep.add(fid, title, "MISSING", "no --units listing (systemctl list-units of the target host)")
    names = []
    with open(a.units, errors="replace") as fh:
        for line in fh:
            m = re.search(r"([A-Za-z0-9@_.:-]+\.service)", line)
            if m and ("running" in line or "active" in line or "exited" not in line):
                names.append(m.group(1))
    bases = Counter(unit_base(n) for n in names)
    dups = sorted(b for b, c in bases.items() if c > 1)
    det = f"{len(names)} units listed; duplicate cell bases: {dups or 'none'}"
    clash = False
    if unit:
        ub = unit_base(unit)
        clash = bases.get(ub, 0) >= 1
        det += f"; new unit base '{ub}' already running: {clash}"
    ds = man.get("daily_script_unit")
    if ds is not None and unit is not None and unit_base(ds) != unit_base(unit):
        det += f"; daily restart script names '{ds}', not '{unit}'"
        clash = True
    rep.add(fid, title, "FAIL" if (dups or clash) else "PASS", det)


def kf12(rep, types, fills, positions, man, a):
    fid, title = "KF-12", FAULTS[11][1]
    sells = [f for f in fills if f.side == "SELL" and f.qty]
    scorer = str(man.get("score_tool_sha", ""))
    bad_tool = any(scorer.startswith(b) or b.startswith(scorer[:10]) for b in KNOWN_BAD_SCORERS) if scorer else False
    if not fills:
        return rep.add(fid, title, "MISSING", "no --orders given (SELL fills are read from the orders/fills report)")
    det = f"{len(sells)} SELL fills; score_tool_sha={scorer or 'not stated'}"
    aware = sum((-1 if f.side == "BUY" else 1) * f.qty * f.px - f.fee for f in fills if f.qty)
    blind = sum(-f.qty * f.px - f.fee for f in fills if f.qty)
    det += f"; trading cash side-aware {aware:+.2f} vs SELL-as-BUY {blind:+.2f}"
    rp = num(man.get("reported_pnl"))
    wrong = False
    if rp is not None and positions:
        nt = sum(num(r.get("realized_pnl"), 0.0) or 0.0 for r in positions if str(r.get("is_snapshot", "False")).lower() != "true")
        det += f"; reported {rp:+.2f} vs Nautilus positions {nt:+.2f}"
        wrong = abs(rp - nt) > a.pnl_tol
    if sells and not scorer:
        return rep.add(fid, title, "MISSING", det + " (SELL fills present: state score_tool_sha)")
    rep.add(fid, title, "FAIL" if (bad_tool or wrong) else "PASS", det)


def kf13(rep, types, fills, positions, man, a):
    fid, title = "KF-13", FAULTS[12][1]
    pid = Counter(r.get("position_id") for r in positions or [] if str(r.get("is_snapshot", "False")).lower() != "true")
    dup = [p for p, c in pid.items() if p and c > 1]
    files_by_strat = defaultdict(set)
    for f in fills:
        files_by_strat[f.strategy].add(f.file)
    reused = sorted(s for s, fs in files_by_strat.items() if len(fs) > 1)
    keys = man.get("score_keys")
    ws = ts_seconds(man.get("window_start"))
    early = sum(1 for f in fills if ws and f.ts and f.ts < ws)
    det = (f"duplicate non-snapshot position_id rows: {len(dup)}; orders files {len(set(f.file for f in fills))}, "
           f"strategy ids found in more than one file: {len(reused)}; score_keys={keys}; fills before window_start {man.get('window_start')}: {early}")
    bad = bool(dup) or early > 0 or (reused and not (isinstance(keys, list) and "file" in keys))
    if reused and keys is None:
        return rep.add(fid, title, "MISSING", det + " (ids reused across runs: state score_keys, must include \"file\")")
    rep.add(fid, title, "FAIL" if bad else "PASS", det)


def kf14(rep, types, man, a):
    fid, title = "KF-14", FAULTS[13][1]
    kind = man.get("start_kind")  # new | clone | restart
    if kind is None:
        return rep.add(fid, title, "MISSING", "manifest needs start_kind new|clone|restart")
    seed, acct = num(man.get("loss_seed")), num(man.get("account_seed"))
    if kind in ("new", "clone"):
        ok = seed in (None, 0.0)
        return rep.add(fid, title, "PASS" if ok else "FAIL", f"start_kind={kind}; loss_seed={seed} (new/clone count starts at 0)")
    if seed is None or acct is None:
        return rep.add(fid, title, "MISSING", f"restart: need loss_seed and account_seed (lower of account vs positions per run)")
    diff = abs(seed - acct)
    rep.add(fid, title, "PASS" if diff <= 1.0 else "FAIL", f"restart seed {seed:+.2f} vs account {acct:+.2f}, diff {diff:.2f} (limit $1)")


def kf15(rep, types, man, a):
    fid, title = "KF-15", FAULTS[14][1]
    td, nw, how = num(man.get("taker_delay_ms")), num(man.get("network_ms")), man.get("latency_applied_by")
    det = f"taker_delay_ms={td} network_ms={nw} latency_applied_by={how}"
    if nw is None or how is None or (td is None and ({"taker", "mece", "temperature", "two_sided"} & types)):
        return rep.add(fid, title, "MISSING", det)
    bad = nw != 29 or (td is not None and td != 150) or how == "sandbox_latencymodel"
    rep.add(fid, title, "FAIL" if bad else "PASS", det + ("; Nautilus live Sandbox ignores LatencyModel" if how == "sandbox_latencymodel" else ""))


def kf16(rep, types, man, a):
    fid, title = "KF-16", FAULTS[15][1]
    dt = man.get("delay_test")
    if dt is None:
        return rep.add(fid, title, "MISSING", "manifest needs delay_test true/false")
    if dt is False:
        return rep.add(fid, title, "PASS", "no delay claim in this replay")
    res, d, plant = num(man.get("bar_resolution_s")), num(man.get("delay_s")), man.get("planted_fail_case")
    det = f"bar_resolution_s={res} delay_s={d} planted_fail_case={plant}"
    if res is None or d is None or plant is None:
        return rep.add(fid, title, "MISSING", det)
    rep.add(fid, title, "PASS" if (res < d and plant is True) else "FAIL", det)


def kf17(rep, types, man, a):
    fid, title = "KF-17", FAULTS[16][1]
    fe, os_, oe = man.get("fit_window_end"), man.get("oos_window_start"), man.get("oos_window_end")
    if fe is None or os_ is None or oe is None:
        return rep.add(fid, title, "MISSING", "manifest needs fit_window_end, oos_window_start, oos_window_end (YYYY-MM-DD)")
    try:
        fe_d, os_d, oe_d = (date.fromisoformat(str(x)[:10]) for x in (fe, os_, oe))
    except ValueError:
        return rep.add(fid, title, "FAIL", f"unparseable dates {fe} {os_} {oe}")
    today = date.fromisoformat(a.today) if a.today else datetime.now(timezone.utc).date()
    age = (today - oe_d).days
    bad = os_d <= fe_d or age > a.oos_max_age
    rep.add(fid, title, "FAIL" if bad else "PASS",
            f"fit to {fe_d}, out-of-sample {os_d}..{oe_d} ({age} days old, limit {a.oos_max_age}); state this window on the card")


# ---------------------------------------------------------------- books
class Books:
    def __init__(self, path):
        self.by = defaultdict(list)
        self.has_size = False
        with open(path, newline="") as fh:
            for r in csv.DictReader(fh):
                t = ts_seconds(r.get("ts"))
                if t is None:
                    continue
                d = {"bid": num(r.get("best_bid")), "ask": num(r.get("best_ask"))}
                if "ask_size" in r:
                    self.has_size = True
                    d["ask_size"] = num(r.get("ask_size"))
                self.by[r.get("instrument_id", "")].append((t, d))
        for v in self.by.values():
            v.sort(key=lambda x: x[0])

    def at(self, inst, t):
        v = self.by.get(inst)
        if not v or t is None:
            return None
        lo, hi = 0, len(v) - 1
        if v[0][0] > t:
            return None
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if v[mid][0] <= t:
                lo = mid
            else:
                hi = mid - 1
        return v[lo][1]


# ---------------------------------------------------------------- main
def main(argv=None):
    p = argparse.ArgumentParser(description="Known-faults gate for new or cloned cells (KNOWN-FAULTS.md)")
    p.add_argument("--type", required=True)
    p.add_argument("--orders", action="append", default=[])
    p.add_argument("--positions", action="append", default=[])
    p.add_argument("--decisions")
    p.add_argument("--live-decisions")
    p.add_argument("--manifest")
    p.add_argument("--books")
    p.add_argument("--units")
    p.add_argument("--log")
    p.add_argument("--truth-check")
    p.add_argument("--today", help="YYYY-MM-DD for KF-17 (default: UTC today)")
    p.add_argument("--pair-tol", type=float, default=0.0)
    p.add_argument("--pair-max-share", type=float, default=0.0)
    p.add_argument("--leftover-max", type=float, default=25.0)
    p.add_argument("--room-warn", type=float, default=5.0)
    p.add_argument("--guard-overshoot", type=float, default=5.0)
    p.add_argument("--min-per-hour", type=int, default=1)
    p.add_argument("--truth-max", type=float, default=0.01)
    p.add_argument("--pnl-tol", type=float, default=0.5)
    p.add_argument("--oos-max-age", type=int, default=3)
    a = p.parse_args(argv)

    types = {t.strip() for t in a.type.split(",") if t.strip()}
    unknown = types - ALL_TYPES
    if unknown:
        p.error(f"unknown type(s) {sorted(unknown)}; use {sorted(ALL_TYPES)}")
    man = {}
    if a.manifest:
        with open(a.manifest) as fh:
            man = json.load(fh)
    if man.get("live") is True:
        types.add("live")

    orders = read_csvs(a.orders)
    fills = [Fill(r) for r in orders]
    positions = read_csvs(a.positions)
    decisions = read_jsonl(a.decisions)
    live_dec = read_jsonl(a.live_decisions)
    books = Books(a.books) if a.books else None
    mk, src = build_markets(positions, fills)

    rep = Report()
    applies = lambda fid: (lambda s: s == "*" or bool(s & types))(dict((f, s) for f, _, s in FAULTS)[fid])
    runs = {
        "KF-01": lambda: kf01(rep, types, mk, src, man, a),
        "KF-02": lambda: kf02(rep, types, mk, src, man, a),
        "KF-03": lambda: kf03(rep, types, fills, books, man, a),
        "KF-04": lambda: kf04(rep, types, fills, books, man, a),
        "KF-05": lambda: kf05(rep, types, positions, decisions, fills, man, a),
        "KF-06": lambda: kf06(rep, types, decisions, live_dec, man, a),
        "KF-07": lambda: kf07(rep, types, decisions, fills, man, a),
        "KF-08": lambda: kf08(rep, types, fills, books, man, a),
        "KF-09": lambda: kf09(rep, types, man, a),
        "KF-10": lambda: kf10(rep, types, man, a),
        "KF-11": lambda: kf11(rep, types, man, a),
        "KF-12": lambda: kf12(rep, types, fills, positions, man, a),
        "KF-13": lambda: kf13(rep, types, fills, positions, man, a),
        "KF-14": lambda: kf14(rep, types, man, a),
        "KF-15": lambda: kf15(rep, types, man, a),
        "KF-16": lambda: kf16(rep, types, man, a),
        "KF-17": lambda: kf17(rep, types, man, a),
    }
    for fid, title, _ in FAULTS:
        if applies(fid):
            runs[fid]()
        else:
            rep.lines.append((fid, "N/A", title, "not this cell type"))

    print(f"known_faults_check {VERSION}  script sha16 {sha16(__file__)}")
    print(f"cell {man.get('cell', '?')}  types {sorted(types)}  manifest {a.manifest or '-'}")
    for path in (a.orders + a.positions + [x for x in (a.decisions, a.live_decisions, a.books, a.units, a.log, a.truth_check) if x]):
        print(f"  input {path} sha16 {sha16(path)}")
    for fid, verdict, title, detail in rep.lines:
        print(f"{fid} {verdict:<7} {title}: {detail}")
    n_app = sum(1 for l in rep.lines if l[1] != "N/A")
    verdict = "GATE PASS" if rep.blocking == 0 else f"GATE FAIL ({rep.blocking} of {n_app} applicable not PASS)"
    print(verdict)
    return 0 if rep.blocking == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
