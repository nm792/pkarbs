import latency_probe as P

OK = dict(price='0.002', size='5', token=P.TOKEN, cond=P.COND, seconds_delay=0, accepting=True, best_bid=0.019, best_ask=0.081, tick=0.001)
def g(**kw): return P.guards(**{**OK, **kw})

def test_ok(): assert g() == []
def test_each_guard_can_fail():
    assert g(token='1')            # wrong market
    assert g(price='0.003')        # price differs from spec
    assert g(size='50')            # size differs
    assert g(seconds_delay=3)      # delay assumption broken
    assert g(accepting=False)
    assert g(tick=0.01)            # 0.002 is not a valid price on a 0.01-tick book
    assert g(tick=None)
    assert g(best_bid=0.002)       # price not below bid
    assert g(best_bid=None)
    assert g(best_ask=0.002, best_bid=0.001)  # crosses ask
def test_stake_is_one_cent(): assert abs(float(P.PRICE) * float(P.SIZE) - 0.01) < 1e-9 and 0.01 <= P.MAX_USD
def test_summarize_rest_vs_fill():
    base = dict(mono_send_ns=1_000_000_000, mono_ack_ns=1_150_000_000, mono_sign_start_ns=0, mono_sign_end_ns=5_000_000,
                wall_send_ns=10_300_000, target_ns=10_000_000, trade_ids=[], ack_status='live')
    s = P.summarize(base); assert s['send_to_ack_ms'] == 150.0 and s['rests'] and not s['filled'] and s['send_lateness_ms'] == 0.3
    s = P.summarize({**base, 'ack_status': 'matched', 'trade_ids': ['t']}); assert s['filled'] and not s['rests']
def test_slot_is_5_jan_jolts():
    assert P.SEND_AT == '2027-01-05T15:00:00Z' and P.COND.endswith('0100') and P.TOKEN.endswith('860864')
