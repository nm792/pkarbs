"""LATE-RESOLVING PAPER node (STRATEGY.md row 6; spec REPLY-2026-11-24-wti15m-nautilus-spec.md 0cf2f7d98b, sections 3 and 7). Nautilus with the same
paper sandbox as the events pickoff and mentions/MECE nodes (pickoff_live.build_factories: level-0 Polymarket data, SimulatedExchange, 250 ms
insert latency, PolymarketFeeModel, liquidity consumption). PAPER ONLY: no keys, no orders reach any venue.
Universe at start: every open event of each series ending within --hours (restart daily to refresh). wti-up-or-down-15m uses arms B/A/C
(-10/-5/-2 min); the daily stock cells of spec s.7 use T-3h/T-1h/T-30m.
Usage: python3 ll_live.py --logdir DIR [--run-s 86400] [--hours 26] [--series a,b] [--preflight 60]
Outputs: fills.csv (Nautilus, every 60 s), decisions.jsonl, universe.json, nautilus/ logs."""
import os, sys, json, time, gzip, threading, argparse, urllib.request, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = os.path.abspath(os.path.join(HERE, '..', 'metric-pickoff-2026-11-26', 'paper'))
for p in (HERE, PAPER):
    sys.path.insert(0, p)
import ll_core as L
SERIES = {'wti-up-or-down-15m': L.ARMS_15M, 'nvda-daily-up-down': L.ARMS_DAILY, 'tsla-daily-up-down': L.ARMS_DAILY,
          'whitehouse-daily-tweets': L.ARMS_DAILY, 'rklb-daily-up-or-down': L.ARMS_DAILY}
# P3 (1 Dec): every other live Up/Down family whose window the spec already covers: 15-minute (arms B/A/C) and daily (T-3h/T-1h/T-30m).
# 5-minute, hourly and 4-hour families are NOT here: their leads would be new parameters (Nick's yes first).
FAMILIES_15M = ['btc', 'eth', 'sol', 'xrp', 'doge', 'bnb', 'hype', 'gold', 'silver', 'natgas']
FAMILIES_DAILY = ['btc-up-or-down-daily', 'eth-up-or-down-daily', 'xrp-up-or-down-daily', 'bnb-up-or-down-daily', 'hype-up-or-down-daily',
                  'gold-daily-up-or-down', 'silver-daily-up-or-down', 'spx-daily-up-or-down', 'spy-daily-up-or-down', 'eurusd-daily-up-or-down',
                  'usdjpy-daily-up-or-down', 'gbpusd-daily-up-or-down', 'aapl-daily-up-down', 'msft-daily-up-down', 'amzn-daily-up-down',
                  'googl-daily-up-down', 'meta-daily-up-down', 'coin-daily-up-or-down', 'pltr-daily-up-or-down']
SERIES_P3 = {**{'%s-up-or-down-15m' % a: L.ARMS_15M for a in FAMILIES_15M}, **{s: L.ARMS_DAILY for s in FAMILIES_DAILY}}
ALL = {**SERIES, **SERIES_P3}


def gamma(url):
    req = urllib.request.Request(url, headers={'Accept-Encoding': 'gzip', 'User-Agent': 'late-paper'})
    raw = urllib.request.urlopen(req, timeout=30).read()
    try:
        raw = gzip.decompress(raw)
    except OSError:
        pass
    return json.loads(raw)


def universe(series, hours, now=None):
    now = now or dt.datetime.now(dt.timezone.utc); hi = now + dt.timedelta(hours=hours)
    out = []
    for s in series:
        evs = gamma('https://gamma-api.polymarket.com/events?series_slug=%s&closed=false&limit=200&end_date_min=%s&end_date_max=%s' %
                    (s, now.strftime('%Y-%m-%dT%H:%M:%SZ'), hi.strftime('%Y-%m-%dT%H:%M:%SZ')))
        for e in evs:
            ms = [m for m in e.get('markets') or [] if m.get('active') and not m.get('closed')]
            if len(ms) != 1:
                continue        # these series are one binary market per event; anything else is not this contract
            m = ms[0]
            toks, outs = json.loads(m['clobTokenIds']), json.loads(m['outcomes'])
            end = dt.datetime.fromisoformat((m.get('endDate') or e['endDate']).replace('Z', '+00:00')).timestamp()
            out.append(dict(series=s, slug=e['slug'], cond=m['conditionId'], end_s=end, arms=[list(a) for a in ALL[s]],
                            tokens=[dict(id='%s-%s.POLYMARKET' % (m['conditionId'], t), outcome=o) for t, o in zip(toks, outs)]))
    return sorted(out, key=lambda e: e['end_s'])


class Recorder:
    """Every own-book change (top 5 levels) -> books-YYYYMMDDHH.jsonl.gz, written only when the levels changed."""
    def __init__(s, d):
        s.d, s.last, s.lock, s.f, s.hour = d, {}, threading.Lock(), None, None

    def __call__(s, tok, ts_ns, bids, asks):
        key = (tuple(bids), tuple(asks))
        if s.last.get(tok) == key:
            return
        s.last[tok] = key
        h = time.strftime('%Y%m%d%H', time.gmtime(ts_ns / 1e9))
        with s.lock:
            if h != s.hour:
                if s.f:
                    s.f.close()
                s.f, s.hour = gzip.open(os.path.join(s.d, 'books-%s.jsonl.gz' % h), 'at'), h
            s.f.write(json.dumps(dict(recv_ms=ts_ns // 1_000_000, asset=tok.split('.')[0].split('-')[-1], cond=tok.split('-')[0],
                                      bids=[dict(price=p, size=z) for p, z in bids], asks=[dict(price=p, size=z) for p, z in asks])) + '\n')

    def close(s):
        with s.lock:
            if s.f:
                s.f.close()


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--logdir', required=True); ap.add_argument('--run-s', type=int, default=86400); ap.add_argument('--hours', type=int, default=26)
    ap.add_argument('--series', default=','.join(SERIES)); ap.add_argument('--p3', action='store_true', help='run the P3 family set instead'); ap.add_argument('--preflight', type=int, default=0)
    ap.add_argument('--connect-timeout', type=float, default=None, help='Nautilus timeout_connection s (infra only; default 60, or 300 with --p3: ~1,950 token subscriptions timed out at 60 s on 1 Dec)')
    ap.add_argument('--wallet', type=float, default=None, help='4 Dec: max $ open cost (fills until their market ends + pending orders); off if not given')
    ap.add_argument('--drop-series', default='', help='4 Dec: comma list of series to leave out of the universe (e.g. the P3 15-minute families)')
    ap.add_argument('--usd-trade', type=float, default=None, help='4 Dec: $ per trade cap (ll_core.USD_TRADE, default 200); needs Nick\'s yes to change')
    ap.add_argument('--wallet-pusd', type=float, default=None, help='5 Dec parity: Nautilus sandbox starting cash (live design $500); default 100,000 as before')
    ap.add_argument('--hold-ms', type=int, default=250, help='5 Dec parity: taker hold on marketable orders (M62: 150 standard, 250 sensitivity); default 250 as before')
    ap.add_argument('--net-ms', type=int, default=0, help='5 Dec parity: network latency on every order (M63: 29); default 0 as before')
    ap.add_argument('--exact-time', action='store_true', help='D1 paper variant (Nick card 7 Dec 05:35:25Z): decide at exactly end - lead, not on the 1 s timer')
    ap.add_argument('--resend-reject', action='store_true', help='X5 (Nick card 7 Dec 05:35:25Z): resend the same order once on a venue reject')
    ap.add_argument('--settle', action='store_true', help='5 Dec parity: settle inside Nautilus (InstrumentClose at the gamma outcome credits the sandbox cash)')
    a = ap.parse_args(argv)
    if a.usd_trade is not None:
        L.USD_TRADE = a.usd_trade
    os.makedirs(a.logdir, exist_ok=True)
    for _n in ('fills.csv', 'decisions.jsonl'):      # 3 Dec: a crash restart into the same logdir used to overwrite these; keep the earlier run's copy
        _f = os.path.join(a.logdir, _n)
        if os.path.exists(_f) and os.path.getsize(_f) > 3:
            _b, _e = os.path.splitext(_n); os.replace(_f, os.path.join(a.logdir, '%s-prev-%d%s' % (_b, int(os.path.getmtime(_f)), _e)))
    drop = {x for x in a.drop_series.split(',') if x}
    evs = universe([s for s in (list(SERIES_P3) if a.p3 else [s for s in a.series.split(',') if s]) if s not in drop], a.hours)
    json.dump(evs, open(os.path.join(a.logdir, 'universe.json'), 'w'), indent=1)
    sf = os.path.join(a.logdir, 'slugs.json'); json.dump(sorted({e['slug'] for e in evs}), open(sf, 'w')); os.environ['PICKOFF_SLUGS_FILE'] = sf
    per = {}
    for e in evs:
        per[e['series']] = per.get(e['series'], 0) + 1
    print(json.dumps(dict(events=len(evs), per_series=per)), flush=True)
    from nautilus_trader.config import TradingNodeConfig, LoggingConfig
    from nautilus_trader.live.node import TradingNode
    from nautilus_trader.adapters.polymarket.config import PolymarketDataClientConfig, PolymarketInstrumentProviderConfig
    from nautilus_trader.adapters.sandbox.config import SandboxExecutionClientConfig
    import pickoff_live as PL
    import ll_strategy as S
    rec = Recorder(a.logdir); S.RECORDER[0] = rec; S.WALLET[0] = a.wallet; S.RESEND[0] = a.resend_reject
    from nautilus_trader.model.identifiers import InstrumentId as _IID
    SETTLE_PX = {}
    if a.settle and evs:   # Nautilus requires the dict non-empty at build; seed with the first token at 0 until a real outcome replaces it (5 Dec: skip when the universe is empty, e.g. WTI shut at the weekend; nothing to settle)
        SETTLE_PX[_IID.from_str(evs[0]['tokens'][0]['id'])] = 0.0
    DF, XF = PL.build_factories(insert_latency_ns=a.hold_ms * 1_000_000, net_latency_ns=a.net_ms * 1_000_000, settle_px=SETTLE_PX if SETTLE_PX else None)
    strats = [S.LateLeaderStrategy(S.LateConfig(strategy_id=f'LATE-{i:03d}', event_json=json.dumps(e), exact_time=a.exact_time)) for i, e in enumerate(evs)]
    data = dict(POLYMARKET=PolymarketDataClientConfig(instrument_config=PolymarketInstrumentProviderConfig(event_slug_builder='pickoff_live:slugs_for_provider'),
                                                      auto_load_missing_instruments=False))
    execc = dict(POLYMARKET=SandboxExecutionClientConfig(venue='POLYMARKET', starting_balances=[f'{a.wallet_pusd if a.wallet_pusd is not None else PL.WALLET_PUSD} pUSD'], base_currency='pUSD', oms_type='NETTING',
                                                         account_type='CASH', book_type='L2_MBP', trade_execution=False))
    node = TradingNode(config=TradingNodeConfig(trader_id='PAPER-LATE-P3' if a.p3 else 'PAPER-LATE-001', data_clients=data, exec_clients=execc,
                       timeout_connection=a.connect_timeout or (300.0 if a.p3 else 60.0),
                       logging=LoggingConfig(log_level='WARNING', log_level_file='INFO', log_directory=os.path.join(a.logdir, 'nautilus'), log_colors=False)))
    node.add_data_client_factory('POLYMARKET', DF); node.add_exec_client_factory('POLYMARKET', XF)
    for st in strats:
        node.trader.add_strategy(st)
    node.build()
    loop = node.get_event_loop(); stop = threading.Event()

    def write_reports():
        try:
            f = node.trader.generate_order_fills_report()
            if f is not None:
                f.to_csv(os.path.join(a.logdir, 'fills.csv'))
            with open(os.path.join(a.logdir, 'decisions.jsonl'), 'w') as g:
                for st in strats:
                    for r in st.log_rows:
                        g.write(json.dumps(dict(strategy=str(st.id), **r), default=str) + '\n')
        except Exception as e:
            print('report error', repr(e)[:300], flush=True)

    settled = set(); slog = open(os.path.join(a.logdir, 'settle.jsonl'), 'a')

    def settle_once():
        # worker thread: read gamma for ended events; hand outcomes to the loop (never touch the sandbox off the loop)
        now = time.time()
        for e in evs:
            if e['cond'] in settled or now < e['end_s'] + 30:
                continue
            try:
                m = gamma('https://gamma-api.polymarket.com/markets?condition_ids=' + e['cond'])
                m = m[0] if m else {}
                px = json.loads(m.get('outcomePrices') or '[]'); toks = json.loads(m.get('clobTokenIds') or '[]')
            except Exception:
                continue
            if not m.get('closed') or sorted(px) != ['0', '1'] or len(toks) != 2:
                continue
            res = {t: float(p) for t, p in zip(toks, px)}
            settled.add(e['cond'])
            loop.call_soon_threadsafe(publish_close, e, res)

    def publish_close(e, res):
        from nautilus_trader.model.data import InstrumentClose
        from nautilus_trader.model.enums import InstrumentCloseType
        ts = node.kernel.clock.timestamp_ns()
        for t in e['tokens']:
            iid = _IID.from_str(t['id']); inst = node.kernel.cache.instrument(iid)
            tok = t['id'].split('.')[0].split('-')[-1]
            if inst is None or tok not in res:
                continue
            SETTLE_PX[iid] = res[tok]
            node.kernel.msgbus.publish(f'data.close.POLYMARKET.{iid.symbol}', InstrumentClose(iid, inst.make_price(res[tok]), InstrumentCloseType.CONTRACT_EXPIRED, ts, ts))
        slog.write(json.dumps(dict(t=ts, slug=e['slug'], cond=e['cond'], res=res)) + '\n'); slog.flush()

    if a.settle and not a.preflight:
        threading.Thread(target=lambda: [settle_once() for _ in iter(lambda: stop.wait(60), True)], daemon=True).start()
    if a.preflight:
        def pf():
            time.sleep(a.preflight)
            from nautilus_trader.model.identifiers import InstrumentId
            toks = [t['id'] for e in evs for t in e['tokens']]
            ok = sum(1 for t in toks if (lambda b: b is not None and (b.best_ask_price() is not None or b.best_bid_price() is not None))(node.kernel.cache.order_book(InstrumentId.from_str(t))))
            rep = dict(preflight='PASS' if toks and ok >= 0.9 * len(toks) else 'FAIL', tokens=len(toks), tokens_with_book=ok, events=len(evs), per_series=per)
            print(json.dumps(rep), flush=True); open(os.path.join(a.logdir, 'preflight.json'), 'w').write(json.dumps(rep))
            loop.call_soon_threadsafe(node.stop)
        threading.Thread(target=pf, daemon=True).start()
    else:
        threading.Thread(target=lambda: [write_reports() for _ in iter(lambda: stop.wait(60), True)], daemon=True).start()
        if a.run_s:
            threading.Timer(a.run_s, lambda: loop.call_soon_threadsafe(node.stop)).start()
    try:
        node.run()
    finally:
        stop.set(); write_reports(); rec.close(); node.dispose()
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
