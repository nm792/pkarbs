#!/usr/bin/env python3
"""One far-from-market, post-only, 5-share limit order to measure OUR send-to-ack delay to Polymarket.
Spec: specs/latency-probe-2027-01-05.md (slot moved from 23 Dec 2026, which did not run). Places AT MOST ONE order. dry mode never signs or sends.
Run (Prime, pilot venv):  python3 -I latency_probe.py --mode live --out /data/latency-probe-2027-01-05
"""
import argparse, asyncio, datetime as dt, json, os, sys, time, urllib.request

# ---- hard constants (the approved probe; guards refuse anything else) ----
COND = '0x0250fac247d61c31e98ac0476d1b909a13008000000000000000000000000100'
TOKEN = '1047704136730407101138193129794838324376696808824742295779462445213425860864'  # YES, "JOLTS Job Openings between 7.4M and 7.5M in November" (event 1495798)
PRICE, SIZE = '0.002', '5'
MAX_USD = 0.05          # refuse if price*size exceeds this (the planned stake is $0.01)
SEND_AT = '2027-01-05T15:00:00Z'   # BLS JOLTS, 10:00 AM ET per the market rules
TICK = 0.001            # 0.002 is only a valid price on a 0.001-tick book
EXPIRE_AFTER_S = 600    # GTD expiry = send time + 600 s (docs: effective expiry is 1 min earlier)
KEY_FILE = os.environ.get('PM_KEY_FILE', '/etc/pkarbs/pm-session.env')
CLOB = 'https://clob.polymarket.com'


def get(url):
    t0 = time.time_ns()
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'probe/1'}), timeout=10) as r:
        body = r.read()
    return json.loads(body), t0, time.time_ns()


def guards(price, size, token, cond, seconds_delay, accepting, best_bid, best_ask, tick):
    """Return list of refusal reasons; empty = OK. Every branch can fail (see test)."""
    bad = []
    if token != TOKEN or cond != COND: bad.append('token/cond is not the approved market')
    if str(price) != PRICE or str(size) != SIZE: bad.append('price/size differ from spec')
    if float(price) * float(size) > MAX_USD: bad.append('stake above hard cap')
    if not accepting: bad.append('market not accepting orders')
    if tick is None or abs(float(tick) - TICK) > 1e-12: bad.append(f'tick={tick}, spec price needs tick {TICK}')
    if seconds_delay != 0: bad.append(f'seconds_delay={seconds_delay}, spec assumes 0')
    if best_bid is None or float(price) >= best_bid: bad.append('price not strictly below best bid (would not be far from market)')
    if best_ask is not None and float(price) >= best_ask: bad.append('price crosses ask')
    return bad


def summarize(rec):
    """ms figures from the log record; ack_ms uses the monotonic clock, wall ns kept for cross-checks."""
    out = dict(send_to_ack_ms=rec['mono_ack_ns'] - rec['mono_send_ns'])
    out['send_to_ack_ms'] = out['send_to_ack_ms'] / 1e6
    out['sign_ms'] = (rec['mono_sign_end_ns'] - rec['mono_sign_start_ns']) / 1e6
    out['send_lateness_ms'] = (rec['wall_send_ns'] - rec['target_ns']) / 1e6
    out['rests'] = rec['ack_status'] == 'live' and not rec['trade_ids']
    out['filled'] = bool(rec['trade_ids']) or rec['ack_status'] == 'matched'
    return out


def read_key():
    st = os.stat(KEY_FILE)
    if st.st_mode & 0o077: raise SystemExit('key file readable by group/others')
    env = {}
    for line in open(KEY_FILE):
        if '=' in line and not line.lstrip().startswith('#'):
            k, v = line.strip().split('=', 1); env[k.strip()] = v.strip().strip('"\'')
    if 'POLYMARKET_PRIVATE_KEY' in env or 'POLYMARKET_SESSION_PRIVATE_KEY' not in env:
        raise SystemExit('key file must hold only the session key (Nick 4 Nov rule)')
    return env


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['dry', 'live'], default='dry')
    ap.add_argument('--out', required=True)
    ap.add_argument('--send-at', default=SEND_AT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    log = open(os.path.join(a.out, 'probe.jsonl'), 'a')
    def L(typ, **kw):
        log.write(json.dumps(dict(type=typ, wall_ns=time.time_ns(), **kw)) + '\n'); log.flush()
    target = dt.datetime.fromisoformat(a.send_at.replace('Z', '+00:00')).timestamp()
    target_ns = int(target * 1e9)
    mk, _, _ = get(f'{CLOB}/markets/{COND}')
    bk, _, _ = get(f'{CLOB}/book?token_id={TOKEN}')
    bids = [float(x['price']) for x in bk['bids']]; asks = [float(x['price']) for x in bk['asks']]
    clm, _, _ = get(f'{CLOB}/clob-markets/{COND}')
    srv0, t0, t1 = get(f'{CLOB}/time')
    L('preflight', seconds_delay=mk.get('seconds_delay'), itode=clm.get('itode'), accepting=mk.get('accepting_orders'), tick=mk.get('minimum_tick_size'),
      best_bid=max(bids, default=None), best_ask=min(asks, default=None), clob_time=srv0, rtt_ms=(t1 - t0) / 1e6, local_mid_ns=(t0 + t1) // 2)
    bad = guards(PRICE, SIZE, TOKEN, COND, mk.get('seconds_delay'), mk.get('accepting_orders'), max(bids, default=None), min(asks, default=None), mk.get('minimum_tick_size'))
    if a.mode == 'live' and not os.path.exists(os.path.join(a.out, 'LIVE_OK')): bad.append('OUT/LIVE_OK missing (a person must write it)')
    if bad: L('refuse', reasons=bad); print('REFUSED', bad); return 2
    if a.mode == 'dry': L('dry_ok'); print('dry ok: guards pass, nothing signed or sent'); return 0
    if time.time() > target - 30: L('refuse', reasons=['too late: need 30 s before send time']); return 2
    env = read_key()
    from polymarket import AsyncSecureClient
    c = await AsyncSecureClient.create(private_key=env['POLYMARKET_SESSION_PRIVATE_KEY'], wallet=env['POLYMARKET_DEPOSIT_WALLET'])
    del env
    # sign 20 s early so signing time is not in the send-to-ack figure
    while time.time() < target - 20: await asyncio.sleep(0.5)
    ms0 = time.perf_counter_ns()
    signed = c.create_limit_order(token_id=TOKEN, price=PRICE, size=SIZE, side='BUY', post_only=True, expiration=int(target + EXPIRE_AFTER_S))
    ms1 = time.perf_counter_ns()
    while time.time_ns() < target_ns - 2_000_000: await asyncio.sleep(0.0005)
    while time.time_ns() < target_ns: pass
    w_send, m_send = time.time_ns(), time.perf_counter_ns()
    r = await c.post_order(signed)                     # THE ONE ORDER
    m_ack, w_ack = time.perf_counter_ns(), time.time_ns()
    ok = getattr(r, 'ok', False)
    rec = dict(target_ns=target_ns, wall_send_ns=w_send, wall_ack_ns=w_ack, mono_send_ns=m_send, mono_ack_ns=m_ack,
               mono_sign_start_ns=ms0, mono_sign_end_ns=ms1, ok=ok, order_id=getattr(r, 'order_id', None),
               ack_status=str(getattr(r, 'status', None)), trade_ids=list(getattr(r, 'trade_ids', ()) or ()),
               code=getattr(r, 'code', None), message=getattr(r, 'message', None))
    L('order_ack', **rec, summary=summarize(rec))
    if not ok: return 1
    srv1, u0, u1 = get(f'{CLOB}/time')
    L('clock_after', clob_time=srv1, rtt_ms=(u1 - u0) / 1e6, local_mid_ns=(u0 + u1) // 2)
    end = target + EXPIRE_AFTER_S + 90
    while True:
        o = await c.get_order(order_id=rec['order_id'])
        L('order_poll', status=o.status, size_matched=str(o.size_matched), created_at=o.created_at.isoformat(),
          expires_at=o.expires_at.isoformat() if o.expires_at else None)
        if time.time() > end or o.status.lower() not in ('live', 'open'): break
        await asyncio.sleep(30)
    if o.status.lower() in ('live', 'open'):
        await c.cancel_order(order_id=rec['order_id']); L('cancel_own_order', order_id=rec['order_id'])
    return 0

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
