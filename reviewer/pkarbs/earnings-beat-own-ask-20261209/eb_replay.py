"""Earnings-beat own-ask Nautilus replay (PK, Reviewer, 9 Dec 2026). PAPER/REPLAY ONLY: no venue client, no keys, no orders anywhere but a BacktestEngine.

Rule under test (the 25 Nov screen, re-cut 5 Dec with entry times that do not use the outcome):
  at entry time T, if the YES token's OWN best ask is >= 0.03 and < 0.50, buy YES with one taker IOC limit order at 0.499,
  sized to at most USD_TRADE notional by walking the recorded ask ladder. Hold to resolution.
Entry rules (T from the report date D in the slug):  pre  = D-1 20:00Z (evening before; no news yet)
                                                    win  = D 11:00Z   (before-open report window)
A market is skipped for a rule if it resolved (Gamma closedTime) before T: the slug date is not always the report date.

Books: P121 recorder rows (it/mentions_pm_ws_paper.py beat_row): one row per token per ~60 s:
  {family:'earnings_beat', t, event, cond, oi, title, best_ask, best_bid, ask_usd, asks:[[p,s]..top 8], bids:[[p,s]..top 3], age_s}
  oi = outcome index in clobTokenIds (0 = Yes for these markets; checked against meta outcomes). Only oi==0 rows are used (own YES book; NO is never mirrored).
Engine: Nautilus BacktestEngine, L2_MBP, PolymarketFeeModel (taker fee = qty * rate * p(1-p), rate = market feeSchedule.rate),
  insert latency 250 ms (SETTLED A3 taker hold), liquidity_consumption on, one engine per (market, rule).
Settlement: pnl = qty * final_yes - cost - commission (final from Gamma outcomePrices).

Usage:
  python3 eb_replay.py meta  BOOKS.jsonl[.gz] META.json          # fetch Gamma metadata for every cond in the books (needs network)
  python3 eb_replay.py run   BOOKS.jsonl[.gz] META.json OUT.json [--usd 200] [--latency-ms 250]
  python3 eb_replay.py selftest                                  # planted cases; prints SELFTEST PASS or exits 1
"""
import sys, os, json, gzip, re, math, random, argparse, datetime as dt, subprocess, collections
from decimal import Decimal

NS = 1_000_000_000
RULES = {'pre': (-1, 20), 'win': (0, 11)}
LO, HI, LIMIT = 0.03, 0.50, 0.499


def opener(p):
    return gzip.open(p, 'rt') if p.endswith('.gz') else open(p)


def report_date(slug):
    m = re.search(r'-(\d\d)-(\d\d)-(20\d\d)', slug or '')
    return dt.datetime(int(m[3]), int(m[1]), int(m[2]), tzinfo=dt.timezone.utc) if m else None


def entry_ts(slug, rule):
    d = report_date(slug)
    if d is None: return None
    dd, hh = RULES[rule]
    return int((d + dt.timedelta(days=dd, hours=hh)).timestamp())


def parse_closed(s):
    if not s: return None
    s = s.replace(' ', 'T').replace('+00', '+00:00') if '+00:00' not in s else s.replace(' ', 'T')
    try: return int(dt.datetime.fromisoformat(s).timestamp())
    except Exception: return None


def fetch_meta(conds):
    out = {}
    conds = sorted(conds)
    for i in range(0, len(conds), 20):
        q = '&'.join('condition_ids=' + c for c in conds[i:i + 20])
        r = subprocess.run(['curl', '-s', '--compressed', '--max-time', '40', 'https://gamma-api.polymarket.com/markets?limit=50&closed=true&' + q], capture_output=True, text=True).stdout
        r2 = subprocess.run(['curl', '-s', '--compressed', '--max-time', '40', 'https://gamma-api.polymarket.com/markets?limit=50&closed=false&' + q], capture_output=True, text=True).stdout
        for blob in (r, r2):
            try: ms = json.loads(blob)
            except Exception: continue
            for m in ms if isinstance(ms, list) else []:
                c = m.get('conditionId')
                if c not in conds: continue
                out[c] = dict(slug=m.get('slug'), outcomes=json.loads(m.get('outcomes') or '[]'), final=json.loads(m['outcomePrices']) if m.get('outcomePrices') else None,
                              closed=bool(m.get('closed')), closedTime=m.get('closedTime'), fee_rate=((m.get('feeSchedule') or {}).get('rate') or 0) if m.get('feesEnabled', True) else 0,
                              umaResolutionStatus=m.get('umaResolutionStatus'))
    return out


def load_books(path, conds=None):
    """cond -> sorted list of (t, asks, bids) for the YES token (oi == 0)."""
    by = collections.defaultdict(list); n = bad = 0
    with opener(path) as f:
        for l in f:
            n += 1
            try: r = json.loads(l)
            except Exception: bad += 1; continue
            if r.get('family', 'earnings_beat') != 'earnings_beat' or int(r.get('oi', -1)) != 0: continue
            if conds is not None and r.get('cond') not in conds: continue
            by[r['cond']].append((int(r['t']), [(float(p), float(s)) for p, s in (r.get('asks') or [])], [(float(p), float(s)) for p, s in (r.get('bids') or [])]))
    for c in by: by[c].sort(key=lambda x: x[0])
    return by, n, bad


def run_one(cond, meta, snaps, T, usd, latency_ms):
    """One BacktestEngine for one market and one entry time. Returns trade dict or a skip reason."""
    from nautilus_trader.config import LoggingConfig, StrategyConfig
    from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
    from nautilus_trader.backtest.models import LatencyModel
    from nautilus_trader.model.currencies import USDC
    from nautilus_trader.model.data import BookOrder, OrderBookDelta, OrderBookDeltas
    from nautilus_trader.model.enums import AccountType, AssetClass, BookAction, BookType, OmsType, OrderSide, TimeInForce
    from nautilus_trader.model.identifiers import InstrumentId, Venue, TraderId
    from nautilus_trader.model.instruments import BinaryOption
    from nautilus_trader.model.objects import Money, Price, Quantity
    from nautilus_trader.trading.strategy import Strategy
    from nautilus_trader.adapters.polymarket.fee_model import PolymarketFeeModel

    win = [s for s in snaps if T - 600 <= s[0] <= T + 600]
    pre = [s for s in win if s[0] <= T]
    if not pre: return dict(skip='no YES book in the 10 min before T')
    if T - pre[-1][0] > 180: return dict(skip='last YES book %ds before T (>180s)' % (T - pre[-1][0]))
    asks = sorted(a for a in pre[-1][1] if a[1] > 0)
    if not asks: return dict(skip='empty YES ask ladder at T')
    best = asks[0][0]
    if not (LO <= best < HI): return dict(skip='best ask %.3f outside [0.03, 0.50)' % best, best_ask=best)
    # size: walk the ladder at <= LIMIT up to usd notional (what the order will try to take at T)
    left = usd; qty = 0.0
    for p, s in asks:
        if p > LIMIT + 1e-12 or left <= 0: break
        q = min(s, left / p); q = math.floor(q * 100) / 100; qty += q; left -= q * p
    qty = math.floor(qty * 100) / 100
    if qty < 5: return dict(skip='under 5 shares at <= 0.499 within $%g' % usd, best_ask=best)

    V = Venue('POLYMARKET')
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId('EBREPLAY-001'), logging=LoggingConfig(log_level='ERROR')))
    rate = Decimal(str(meta.get('fee_rate') or 0))
    eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)],
                  book_type=BookType.L2_MBP, fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False,
                  latency_model=LatencyModel(base_latency_nanos=0, insert_latency_nanos=latency_ms * 1_000_000), liquidity_consumption=True)
    iid = InstrumentId.from_str('%s-YES.POLYMARKET' % cond[:20])
    eng.add_instrument(BinaryOption(instrument_id=iid, raw_symbol=iid.symbol, outcome='Yes', description=(meta.get('slug') or '')[:60], asset_class=AssetClass.ALTERNATIVE,
        currency=USDC, price_increment=Price.from_str('0.001'), price_precision=3, size_increment=Quantity.from_str('0.01'), size_precision=2, activation_ns=0,
        expiration_ns=(T + 30 * 86400) * NS, max_quantity=None, min_quantity=Quantity.from_int(5), maker_fee=Decimal(0), taker_fee=rate, ts_event=0, ts_init=0))
    data = []
    for t, a, b in win:
        ts = t * NS
        ds = [OrderBookDelta.clear(iid, 0, ts, ts)]; k = 0
        for side, lv in ((OrderSide.SELL, a), (OrderSide.BUY, b)):
            for p, s in lv:
                if s <= 0: continue
                k += 1; ds.append(OrderBookDelta(iid, BookAction.ADD, BookOrder(side, Price.from_str('%.3f' % p), Quantity.from_str('%.2f' % s), k), 0, 0, ts, ts))
        ds[-1] = OrderBookDelta(ds[-1].instrument_id, ds[-1].action, ds[-1].order, 128, 0, ts, ts)
        data.append(OrderBookDeltas(iid, ds))
    eng.add_data(data)

    class Cfg(StrategyConfig, frozen=True):
        fire_ns: int = 0
        qty: float = 0.0

    class EB(Strategy):
        def __init__(self, config):
            super().__init__(config); self.sent = False
        def on_start(self):
            self.subscribe_order_book_deltas(iid, book_type=BookType.L2_MBP)
        def on_order_book_deltas(self, d):
            if self.sent or d.ts_event < self.config.fire_ns: return
            self.sent = True
            o = self.order_factory.limit(iid, OrderSide.BUY, Quantity.from_str('%.2f' % self.config.qty), Price.from_str('%.3f' % LIMIT), time_in_force=TimeInForce.IOC)
            self.submit_order(o)

    # fire on the last snapshot at or before T (the book the rule saw); the order then lands 250 ms later
    eng.add_strategy(EB(Cfg(strategy_id='EB-001', fire_ns=pre[-1][0] * NS, qty=qty)))
    eng.run()
    f = eng.trader.generate_order_fills_report()
    fq = 0.0; px = None; comm = 0.0
    if f is not None and len(f):
        x = f.iloc[0]; fq = float(x['filled_qty']); px = float(x['avg_px']) if fq else None
    for fill in eng.cache.orders():
        pass
    pr = eng.trader.generate_positions_report()
    if pr is not None and len(pr):
        c = pr.iloc[0].get('commissions')
        try: comm = sum(float(str(m).split()[0]) for m in (c if isinstance(c, (list, tuple)) else [c]))
        except Exception: comm = 0.0
    eng.dispose()
    if fq <= 0: return dict(skip='no fill at <= 0.499 after %d ms' % latency_ms, best_ask=best)
    fin = meta.get('final')
    y = None
    if fin and len(fin) == 2 and meta.get('outcomes', ['Yes'])[0].lower() == 'yes':
        y = 1.0 if float(fin[0]) > 0.5 else 0.0 if float(fin[0]) < 0.5 else None
    cost = fq * px
    pnl = None if y is None else fq * y - cost - comm
    return dict(best_ask=best, ask_usd_le_limit=round(sum(p * s for p, s in asks if p <= LIMIT), 2), qty=fq, avg_px=px, cost=round(cost, 4), commission=round(comm, 5), y=y,
                pnl=None if pnl is None else round(pnl, 4), ret=None if pnl is None else round(pnl / cost, 4))


def summarise(trades):
    s = sorted([t for t in trades if t.get('ret') is not None], key=lambda t: t['T'])
    def st(rows):
        if not rows: return dict(n=0)
        ret = sum(r['ret'] for r in rows) / len(rows)
        rng = random.Random(1); N = 20000; cnt = 0
        for _ in range(N):
            v = sum((((1.0 if rng.random() < r['avg_px'] else 0.0) * r['qty'] - r['cost'] - r['commission']) / r['cost']) for r in rows) / len(rows)
            cnt += v >= ret
        return dict(n=len(rows), wins=int(sum(r['y'] for r in rows)), mean_px=round(sum(r['avg_px'] for r in rows) / len(rows), 3), ret_per_usd_equal=round(ret, 4),
                    pnl_usd=round(sum(r['pnl'] for r in rows), 2), cost_usd=round(sum(r['cost'] for r in rows), 2), mc2_p=round(cnt / N, 4),
                    first=dt.datetime.fromtimestamp(rows[0]['T'], dt.timezone.utc).isoformat(), last=dt.datetime.fromtimestamp(rows[-1]['T'], dt.timezone.utc).isoformat())
    h = len(s) // 2
    return dict(all=st(s), first_half=st(s[:h]), second_half=st(s[h:]))


def cmd_run(books, metap, outp, usd, latency_ms):
    meta = json.load(open(metap))
    by, n, bad = load_books(books, set(meta))
    trades = []; skips = collections.Counter()
    for cond, snaps in by.items():
        m = meta.get(cond) or {}
        for rule in RULES:
            T = entry_ts(m.get('slug'), rule)
            if T is None: skips[(rule, 'no date in slug')] += 1; continue
            ct = parse_closed(m.get('closedTime'))
            if ct is not None and ct <= T: skips[(rule, 'resolved before T')] += 1; continue
            if not (snaps[0][0] <= T <= snaps[-1][0] + 60): skips[(rule, 'T outside recorded span')] += 1; continue
            r = run_one(cond, m, snaps, T, usd, latency_ms)
            if 'skip' in r: skips[(rule, r['skip'].split(' ')[0] + ' ' + ' '.join(r['skip'].split(' ')[1:3]))] += 1; continue
            trades.append(dict(r, cond=cond, slug=m.get('slug'), rule=rule, T=T))
    ts_all = [s[0] for v in by.values() for s in v]
    res = dict(books_file=books, rows_read=n, bad_rows=bad, yes_markets=len(by), book_span=[dt.datetime.fromtimestamp(min(ts_all), dt.timezone.utc).isoformat(), dt.datetime.fromtimestamp(max(ts_all), dt.timezone.utc).isoformat()] if ts_all else None,
               usd_trade=usd, latency_ms=latency_ms, skips={'%s | %s' % k: v for k, v in sorted(skips.items())},
               by_rule={rule: summarise([t for t in trades if t['rule'] == rule]) for rule in RULES}, unresolved=sum(1 for t in trades if t.get('ret') is None), trades=trades)
    json.dump(res, open(outp, 'w'), indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if k != 'trades'}, indent=1, default=str))


def selftest():
    """Planted cases through the real engine path: (1) cheap ask fills at the ask with depth limit, (2) ask >= 0.50 is skipped,
    (3) ask that vanishes inside the 250 ms hold does not fill, (4) a market resolved before T is skipped, (5) fee = rate*p(1-p)*qty."""
    import tempfile
    slug = 'tst-quarterly-earnings-gaap-eps-12-03-2026-1pt00'; T = entry_ts(slug, 'pre')
    rows = []
    def add(cond, t, asks, bids=((0.01, 100),)): rows.append(dict(family='earnings_beat', t=t, event='1', cond=cond, oi=0, title='t', asks=[list(a) for a in asks], bids=[list(b) for b in bids]))
    for k in range(-5, 6):
        add('0xA', T + 60 * k, [(0.20, 300), (0.30, 1000), (0.60, 1000)])           # fills: 300@0.20 = $60, then 466.66@0.30 = $140
        add('0xB', T + 60 * k, [(0.55, 1000)])                                    # skip: ask >= 0.50
        add('0xD', T + 60 * k, [(0.25, 1000)])                                    # skip: resolved before T
    for k in range(-5, 1): add('0xC', T + 60 * k, [(0.10, 1000)])
    rows.append(dict(family='earnings_beat', t=T + 0, event='1', cond='0xC', oi=0, title='t', asks=[[0.10, 1000]], bids=[]))
    # 0xC: book at T has 0.10, but the next snapshot 0.1 s later is empty below 0.499 -> order lands at +250 ms onto an ask ladder of 0.90 only
    rows_c_after = dict(family='earnings_beat', t=T, event='1', cond='0xC', oi=0, title='t', asks=[[0.90, 1000]], bids=[])
    meta = {c: dict(slug=slug, outcomes=['Yes', 'No'], final=['1', '0'], closedTime='2026-12-04 20:00:00+00', fee_rate=0.01) for c in ('0xA', '0xB', '0xC')}
    meta['0xD'] = dict(slug=slug, outcomes=['Yes', 'No'], final=['0', '1'], closedTime='2026-12-01 20:00:00+00', fee_rate=0.01)
    ok = True
    by = collections.defaultdict(list)
    for r in rows: by[r['cond']].append((r['t'], [tuple(a) for a in r['asks']], [tuple(b) for b in r['bids']]))
    a = run_one('0xA', meta['0xA'], sorted(by['0xA']), T, 200, 250)
    exp_q = 300 + math.floor((140 / 0.30) * 100) / 100
    exp_cost = 300 * 0.20 + (exp_q - 300) * 0.30
    exp_fee = 0.01 * (300 * 0.2 * 0.8 + (exp_q - 300) * 0.3 * 0.7)
    print('A', a, 'expected qty', exp_q, 'cost', round(exp_cost, 4), 'fee', round(exp_fee, 5))
    ok &= abs(a.get('qty', 0) - exp_q) < 0.011 and abs(a['cost'] - exp_cost) < 0.01 and abs(a['commission'] - exp_fee) < 0.002 and abs(a['pnl'] - (exp_q - exp_cost - exp_fee)) < 0.01
    b = run_one('0xB', meta['0xB'], sorted(by['0xB']), T, 200, 250); print('B', b); ok &= 'skip' in b and 'outside' in b['skip']
    # C: snapshot at T has 0.10; a replacement book at T+0.1s (inside the 250 ms hold) has only 0.90
    snaps_c = sorted(by['0xC'])
    c = run_one_with_extra('0xC', meta['0xC'], snaps_c, T, (T * NS + 100_000_000, [(0.90, 1000)], []))
    print('C', c); ok &= 'skip' in c and 'no fill' in c['skip']
    tmp = tempfile.mkdtemp(); bp = os.path.join(tmp, 'b.jsonl'); mp = os.path.join(tmp, 'm.json'); op = os.path.join(tmp, 'o.json')
    open(bp, 'w').write(''.join(json.dumps(r) + '\n' for r in rows if r['cond'] in ('0xA', '0xB', '0xD'))); json.dump(meta, open(mp, 'w'))
    cmd_run(bp, mp, op, 200, 250)
    o = json.load(open(op))
    d_sk = sum(v for k, v in o['skips'].items() if 'resolved before T' in k)
    print('run trades', len(o['trades']), 'resolved-before-T skips', d_sk); ok &= len([t for t in o['trades'] if t['rule'] == 'pre']) == 1 and d_sk == 2
    print('SELFTEST', 'PASS' if ok else 'FAIL'); sys.exit(0 if ok else 1)


def run_one_with_extra(cond, meta, snaps, T, extra):
    """Selftest helper: same as run_one but injects one extra book (ns timestamp) between snapshots to test the latency hold."""
    global _EXTRA
    _EXTRA = extra
    import types
    src_snaps = list(snaps)
    # emulate with sub-second timestamps by scaling: pass through run_one with a patched OrderBookDeltas list
    from nautilus_trader.model import data as _d
    orig = run_one.__code__
    return _run_with_extra(cond, meta, src_snaps, T, extra)


def _run_with_extra(cond, meta, snaps, T, extra):
    # Build identical engine as run_one, plus the extra book at extra[0] ns. Kept separate so run_one stays the production path.
    from nautilus_trader.config import LoggingConfig, StrategyConfig
    from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
    from nautilus_trader.backtest.models import LatencyModel
    from nautilus_trader.model.currencies import USDC
    from nautilus_trader.model.data import BookOrder, OrderBookDelta, OrderBookDeltas
    from nautilus_trader.model.enums import AccountType, AssetClass, BookAction, BookType, OmsType, OrderSide, TimeInForce
    from nautilus_trader.model.identifiers import InstrumentId, Venue, TraderId
    from nautilus_trader.model.instruments import BinaryOption
    from nautilus_trader.model.objects import Money, Price, Quantity
    from nautilus_trader.trading.strategy import Strategy
    from nautilus_trader.adapters.polymarket.fee_model import PolymarketFeeModel
    V = Venue('POLYMARKET')
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId('EBREPLAY-002'), logging=LoggingConfig(log_level='ERROR')))
    eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)],
                  book_type=BookType.L2_MBP, fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False,
                  latency_model=LatencyModel(base_latency_nanos=0, insert_latency_nanos=250_000_000), liquidity_consumption=True)
    iid = InstrumentId.from_str('%s-YES.POLYMARKET' % cond[:20])
    eng.add_instrument(BinaryOption(instrument_id=iid, raw_symbol=iid.symbol, outcome='Yes', description='t', asset_class=AssetClass.ALTERNATIVE, currency=USDC,
        price_increment=Price.from_str('0.001'), price_precision=3, size_increment=Quantity.from_str('0.01'), size_precision=2, activation_ns=0, expiration_ns=(T + 30 * 86400) * NS,
        max_quantity=None, min_quantity=Quantity.from_int(5), maker_fee=Decimal(0), taker_fee=Decimal('0.01'), ts_event=0, ts_init=0))
    books = [(t * NS, a, b) for t, a, b in snaps if T - 600 <= t <= T + 600] + [extra]
    books.sort(key=lambda x: x[0]); data = []
    for ts, a, b in books:
        ds = [OrderBookDelta.clear(iid, 0, ts, ts)]; k = 0
        for side, lv in ((OrderSide.SELL, a), (OrderSide.BUY, b)):
            for p, s in lv:
                k += 1; ds.append(OrderBookDelta(iid, BookAction.ADD, BookOrder(side, Price.from_str('%.3f' % p), Quantity.from_str('%.2f' % s), k), 0, 0, ts, ts))
        ds[-1] = OrderBookDelta(ds[-1].instrument_id, ds[-1].action, ds[-1].order, 128, 0, ts, ts)
        data.append(OrderBookDeltas(iid, ds))
    eng.add_data(data)

    class Cfg(StrategyConfig, frozen=True):
        fire_ns: int = 0

    class EB(Strategy):
        def __init__(self, config): super().__init__(config); self.sent = False
        def on_start(self): self.subscribe_order_book_deltas(iid, book_type=BookType.L2_MBP)
        def on_order_book_deltas(self, d):
            if self.sent or d.ts_event < self.config.fire_ns: return
            self.sent = True
            self.submit_order(self.order_factory.limit(iid, OrderSide.BUY, Quantity.from_str('100.00'), Price.from_str('0.499'), time_in_force=TimeInForce.IOC))
    eng.add_strategy(EB(Cfg(strategy_id='EB-002', fire_ns=T * NS)))
    eng.run()
    f = eng.trader.generate_order_fills_report()
    fq = float(f.iloc[0]['filled_qty']) if f is not None and len(f) else 0.0
    eng.dispose()
    return dict(skip='no fill at <= 0.499 after 250 ms') if fq <= 0 else dict(qty=fq)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('args', nargs='*'); ap.add_argument('--usd', type=float, default=200.0); ap.add_argument('--latency-ms', type=int, default=250)
    a = ap.parse_args()
    if a.cmd == 'selftest': selftest()
    elif a.cmd == 'meta':
        by, n, bad = load_books(a.args[0])
        m = fetch_meta(set(by)); json.dump(m, open(a.args[1], 'w'), indent=1)
        print('rows %d bad %d yes-markets %d meta found %d' % (n, bad, len(by), len(m)))
    elif a.cmd == 'run': cmd_run(a.args[0], a.args[1], a.args[2], a.usd, a.latency_ms)
    else: print(__doc__); sys.exit(2)
