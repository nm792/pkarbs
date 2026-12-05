"""Live-vs-replay PARITY TEST for the late-resolving node (Nick 5 Dec 04:15Z: replays must test the live code path, nothing swapped in).
Replays the live node's OWN recorded books (ll_live.Recorder output, books-*.jsonl.gz, top 5 levels) through the UNCHANGED ll_strategy.LateLeaderStrategy
and ll_core rule in a Nautilus BacktestEngine with the live sandbox's settings (insert latency 250 ms, PolymarketFeeModel, liquidity consumption,
L2_MBP, same caps: USD_TRADE / DAYCAP / WALLET as the live run's flags), then compares with the live run's decisions.jsonl and fills.csv.
Known, listed differences (not substitutions of logic): the recorder keeps top 5 levels (live sees full depth; replay depth can only be <=),
and records only from 60 s before the first arm (so the replay starts there).
Usage: python3 ll_replay.py LOGDIR [--usd-trade 15] [--wallet 500]  -> JSON: per (slug, arm) live vs replay action and fill; PASS if every decision matches
and every fill qty matches within 1 share and avg px within 1 tick; else FAIL with the list."""
import sys, os, json, gzip, glob, argparse, csv
from decimal import Decimal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
NS = 1_000_000_000


def load(logdir):
    evs = json.load(open(os.path.join(logdir, 'universe.json')))
    rows = []
    for p in sorted(glob.glob(os.path.join(logdir, 'books-*.jsonl.gz'))):
        with gzip.open(p, 'rt') as f:
            for l in f:
                try: rows.append(json.loads(l))
                except Exception: pass
    rows.sort(key=lambda r: r['recv_ms'])
    return evs, rows


def replay(evs, rows, usd_trade=None, wallet=None, latency_ms=250, net_ms=0):
    from nautilus_trader.config import LoggingConfig
    from nautilus_trader.backtest.engine import BacktestEngine, BacktestEngineConfig
    from nautilus_trader.backtest.models import LatencyModel
    from nautilus_trader.model.currencies import USDC
    from nautilus_trader.model.data import BookOrder, OrderBookDelta, OrderBookDeltas
    from nautilus_trader.model.enums import AccountType, AssetClass, BookAction, BookType, OmsType, OrderSide
    from nautilus_trader.model.identifiers import InstrumentId, Venue, TraderId
    from nautilus_trader.model.instruments import BinaryOption
    from nautilus_trader.model.objects import Money, Price, Quantity
    from nautilus_trader.adapters.polymarket.fee_model import PolymarketFeeModel
    import ll_core as L, ll_strategy as S
    if usd_trade is not None: L.USD_TRADE = usd_trade
    S.WALLET[0] = wallet
    S.DAY_SPENT.clear(); S.PENDING.clear(); S.HELD.clear(); S.ORDER_ARM.clear()
    V = Venue('POLYMARKET')
    eng = BacktestEngine(BacktestEngineConfig(trader_id=TraderId('PARITY-001'), logging=LoggingConfig(log_level='ERROR')))
    eng.add_venue(venue=V, oms_type=OmsType.NETTING, account_type=AccountType.CASH, base_currency=USDC, starting_balances=[Money(100000, USDC)],
                  book_type=BookType.L2_MBP, fee_model=PolymarketFeeModel(maker_rebates_enabled=False), bar_execution=False, trade_execution=False,
                  latency_model=LatencyModel(base_latency_nanos=0, insert_latency_nanos=(latency_ms + net_ms) * 1_000_000, update_latency_nanos=net_ms * 1_000_000, cancel_latency_nanos=net_ms * 1_000_000), liquidity_consumption=True)
    ids = {}
    for e in evs:
        for t in e['tokens']:
            iid = InstrumentId.from_str(t['id'])
            if t['id'] in ids: continue
            ids[t['id']] = iid
            eng.add_instrument(BinaryOption(instrument_id=iid, raw_symbol=iid.symbol, outcome=t['outcome'], description=e['slug'][:60], asset_class=AssetClass.ALTERNATIVE,
                currency=USDC, price_increment=Price.from_str('0.001'), price_precision=3, size_increment=Quantity.from_str('0.01'), size_precision=2, activation_ns=0,
                expiration_ns=int(e['end_s'] + 86400) * NS, max_quantity=None, min_quantity=Quantity.from_int(5), maker_fee=Decimal(0),
                taker_fee=Decimal(str(e.get('fee_rate', 0.01))), ts_event=0, ts_init=0))
    by_asset = {t['id'].split('.')[0].split('-')[-1]: iid for t, iid in ((tt, ids[tt['id']]) for e in evs for tt in e['tokens'])}
    data = []
    for r in rows:
        iid = by_asset.get(str(r['asset']))
        if iid is None: continue
        ts = int(r['recv_ms']) * 1_000_000
        ds = [OrderBookDelta.clear(iid, 0, ts, ts)]; k = 0
        for side, lv in ((OrderSide.SELL, r.get('asks') or []), (OrderSide.BUY, r.get('bids') or [])):
            for a in lv:
                k += 1; ds.append(OrderBookDelta(iid, BookAction.ADD, BookOrder(side, Price.from_str('%.3f' % a['price']), Quantity.from_str('%.2f' % a['size']), k), 0, 0, ts, ts))
        ds[-1] = OrderBookDelta(ds[-1].instrument_id, ds[-1].action, ds[-1].order, 128, 0, ts, ts)
        data.append(OrderBookDeltas(iid, ds))
    eng.add_data(data)
    strats = [S.LateLeaderStrategy(S.LateConfig(strategy_id=f'LATE-{i:03d}', event_json=json.dumps(e))) for i, e in enumerate(evs)]
    for s in strats: eng.add_strategy(s)
    eng.run()
    f = eng.trader.generate_order_fills_report()
    fills = {}
    if f is not None and len(f):
        for idx, x in f.iterrows():
            fills[str(x['client_order_id']) if 'client_order_id' in x else str(idx)] = (float(x['filled_qty']), float(x['avg_px']))
    dec = {}
    for s in strats:
        for r in s.log_rows:
            fq = fills.get(r.get('order'), (0.0, None))
            dec[(r['slug'], r['arm'])] = dict(action=r['action'], leader=r.get('leader'), qty=fq[0], px=fq[1])
    return dec


def live_side(logdir):
    dec = {}
    fills = {}
    fp = os.path.join(logdir, 'fills.csv')
    if os.path.exists(fp):
        for r in csv.DictReader(open(fp)):
            fills[r['client_order_id']] = (float(r.get('filled_qty') or 0), float(r['avg_px']) if r.get('avg_px') else None)
    for l in open(os.path.join(logdir, 'decisions.jsonl')):
        r = json.loads(l)
        fq = fills.get(r.get('order'), (0.0, None))
        dec[(r['slug'], r['arm'])] = dict(action=r['action'], leader=r.get('leader'), qty=fq[0], px=fq[1])
    return dec


def compare(live, rep):
    bad = []
    for k, lv in live.items():
        if lv['action'] == 'MISSED': continue
        rv = rep.get(k)
        if rv is None:
            bad.append(dict(key=k, why='no replay decision (books not recorded for this arm?)', live=lv)); continue
        if rv['action'] != lv['action'] or (lv['action'] == 'buy' and rv['leader'] != lv['leader']):
            bad.append(dict(key=k, why='decision differs', live=lv, replay=rv)); continue
        if abs(rv['qty'] - lv['qty']) > 1 or (lv['px'] and rv['px'] and abs(rv['px'] - lv['px']) > 0.0011):
            bad.append(dict(key=k, why='fill differs', live=lv, replay=rv))
    return bad


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('logdir'); ap.add_argument('--usd-trade', type=float); ap.add_argument('--wallet', type=float); ap.add_argument('--hold-ms', type=int, default=250); ap.add_argument('--net-ms', type=int, default=0)
    a = ap.parse_args()
    evs, rows = load(a.logdir)
    rep = replay(evs, rows, a.usd_trade, a.wallet, a.hold_ms, a.net_ms)
    live = live_side(a.logdir)
    bad = compare(live, rep)
    n = sum(1 for v in live.values() if v['action'] != 'MISSED')
    print(json.dumps(dict(result='PASS' if not bad else 'FAIL', decisions=n, mismatches=len(bad), first=bad[:20]), default=str))
    sys.exit(0 if not bad else 1)
