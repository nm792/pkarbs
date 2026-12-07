"""Planted tests for pm_exec_fast (X1-X4). No network, no keys: the clob client is a fake that sleeps like the measured J1 round trip.
Run: python test_pm_exec_fast.py  (needs nautilus_trader 1.231 + py-clob-client-v2)."""
import asyncio, sys, time, types
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
import pm_exec_fast as F
from nautilus_trader.model.identifiers import InstrumentId, ClientOrderId

RTT, SIGN = 0.05, 0.03
COND = ['0x' + ('%064x' % k) for k in range(20)]


def iid(k):
    return InstrumentId.from_str(f'{COND[k]}-{1000 + k}.POLYMARKET')


class Log:
    def __init__(self): self.lines = []
    def info(self, m, *a): self.lines.append(('I', m))
    def warning(self, m, *a): self.lines.append(('W', m))
    def error(self, m, *a): self.lines.append(('E', m))


class Clock:
    def timestamp(self): return time.time()
    def timestamp_ns(self): return time.time_ns()


class Clob:
    """Fake py-clob-client-v2: create_order pays one RTT for an uncached tick size, as ClobClient.create_order does."""
    def __init__(self, fail_token=None):
        self.tick, self.calls, self.fail_token, self.oks = {}, [], fail_token, 0
    def get_clob_market_info(self, cond):
        time.sleep(RTT); self.calls.append(('info', cond))
        for k, c in enumerate(COND):
            if c == cond: self.tick[str(1000 + k)] = '0.01'
    def get_ok(self):
        self.oks += 1
    def create_order(self, args, options=None):
        if args.token_id not in self.tick:
            time.sleep(RTT); self.calls.append(('tick', args.token_id)); self.tick[args.token_id] = '0.01'
        if args.token_id == self.fail_token:
            raise ValueError('planted signing failure')
        time.sleep(SIGN)
        return types.SimpleNamespace(token=args.token_id)


class Cache:
    def __init__(self, n): self.ins = [types.SimpleNamespace(id=iid(k), info={'neg_risk': True}) for k in range(n)]
    def instruments(self, venue=None): return self.ins
    def instrument(self, i): return next(x for x in self.ins if x.id == i)


def make(n=20, fail_token=None):
    log, clk, cache = Log(), Clock(), Cache(n)

    class Fake(F.FastPolymarketExecutionClient):
        _log = property(lambda s: log)
        _clock = property(lambda s: clk)
        _cache = property(lambda s: cache)
    o = Fake.__new__(Fake)
    o._http_client = Clob(fail_token)
    o.rejected = []
    o.generate_order_rejected = lambda **kw: o.rejected.append(str(kw['client_order_id']))
    o._expected_venue_order_id = lambda signed, neg_risk: signed.token
    return o


def order(k):
    from nautilus_trader.model.enums import OrderSide, TimeInForce
    return types.SimpleNamespace(instrument_id=iid(k), price=0.5, quantity=10, side=OrderSide.BUY, expire_time_ns=0,
                                 time_in_force=TimeInForce.IOC, client_order_id=ClientOrderId(f'O-{k}'), strategy_id=None, is_post_only=False)


def run(c): return asyncio.run(c)


def test_x1_cold_vs_warm():
    cold = make(11); t = time.time(); s, a, v = run(F.PolymarketExecutionClient._sign_orders_for_batch(cold, [order(k) for k in range(11)])); t_cold = time.time() - t
    warm = make(11); st = run(warm.prewarm_metadata())
    assert st == dict(ok=11, failed=0, markets=11), st
    n_info = len(warm._http_client.calls)
    t = time.time(); s2, _, _ = run(F.PolymarketExecutionClient._sign_orders_for_batch(warm, [order(k) for k in range(11)])); t_warm = time.time() - t
    assert not [c for c in warm._http_client.calls[n_info:] if c[0] == 'tick'], 'warm cache still looked up tick size'
    assert len([c for c in cold._http_client.calls if c[0] == 'tick']) == 11
    assert t_cold - t_warm > 11 * RTT * 0.8, (t_cold, t_warm)
    print('X1 PASS: 11 cold first orders %.0f ms, after prewarm %.0f ms (planted RTT %d ms)' % (t_cold * 1e3, t_warm * 1e3, RTT * 1e3))


def test_x3_parallel_sign_keeps_order_and_rejects():
    c = make(11, fail_token='1004'); run(c.prewarm_metadata())
    t = time.time(); s, a, v = run(c._sign_orders_for_batch([order(k) for k in range(11)])); dt = time.time() - t
    assert [str(o.client_order_id) for o in s] == ['O-%d' % k for k in range(11) if k != 4]
    assert v == [str(1000 + k) for k in range(11) if k != 4] and len(a) == 10
    assert c.rejected == ['O-4'], c.rejected
    assert dt < 11 * SIGN * 0.6, dt
    print('X3 PASS: 11 legs signed in %.0f ms (serial would be %.0f ms); order kept; planted failure O-4 rejected and left out' % (dt * 1e3, 11 * SIGN * 1e3))


def test_x4_split():
    c = make(20); seen = []

    async def parent(self, orders, post_only):
        seen.append(len(orders))
    orig = F.PolymarketExecutionClient._submit_valid_orders_batch
    F.PolymarketExecutionClient._submit_valid_orders_batch = parent
    try:
        run(c._submit_valid_orders_batch([order(k) for k in range(20)], post_only=False))
        a = list(seen); seen.clear()
        run(c._submit_valid_orders_batch([order(k) for k in range(11)], post_only=False))
        b = list(seen)
    finally:
        F.PolymarketExecutionClient._submit_valid_orders_batch = orig
    assert sorted(a) == [5, 15] and b == [11], (a, b)
    print('X4 PASS: 20-leg set posted as 15 + 5; 11-leg set as one batch')


def test_x2_keep_warm():
    c = make(1); F.WARM_S = 0.02

    async def go():
        t = asyncio.ensure_future(c._keep_warm()); await asyncio.sleep(0.11); t.cancel()
    run(go())
    assert c._http_client.oks >= 3, c._http_client.oks
    print('X2 PASS: keep-warm sent %d GET /ok in 110 ms at a 20 ms interval' % c._http_client.oks)


def test_factory_swap():
    o = F.PolymarketExecutionClient.__new__(F.PolymarketExecutionClient); o.__class__ = F.FastPolymarketExecutionClient
    assert isinstance(o, F.FastPolymarketExecutionClient)
    print('FACTORY PASS: an adapter client can be switched to the fast class')


if __name__ == '__main__':
    test_x1_cold_vs_warm(); test_x3_parallel_sign_keeps_order_and_rejects(); test_x4_split(); test_x2_keep_warm(); test_factory_swap()
    print('test_pm_exec_fast: ALL PASS (5)')
