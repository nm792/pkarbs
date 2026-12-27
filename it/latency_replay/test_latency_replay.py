#!/usr/bin/env python3 -I
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import latency_replay as L

R = 1_000_000
MK = {'c1': {'tick': 0.001, 'min_size': 5}}
def row(ts, outcome, asks, cond='c1', lag=3):
    return json.dumps({'recv_ms': ts + lag, 'ts': ts, 'asset': 'A' + outcome, 'outcome': outcome, 'cond': cond,
                       'bids': [], 'asks': [{'price': p, 'size': s} for p, s in asks]})

def t_build_walks_levels():
    o = L.build_order([(0.5, 100), (0.6, 1000)], 'T', 0.001, 5)       # 100@0.5=$50, then $150/0.6=250
    assert o['price'] == 0.6 and abs(o['size'] - 350.0) < 0.01, o
def t_build_none_above_maxp_or_small():
    assert L.build_order([(0.96, 100)], 'T', 0.001, 5) is None
    assert L.build_order([(0.5, 2)], 'T', 0.001, 5) is None            # below min size
def t_only_winner_token_and_window():
    rows = [row(R + 10, 'Yes', [(0.5, 100)]), row(R + 20, 'No', [(0.5, 100)]),        # No is loser: skip
            row(R - 5, 'Yes', [(0.5, 100)]), row(R + 20_000, 'Yes', [(0.5, 100)])]    # pre-R and after window: skip
    r = L.replay(rows, MK, {'c1': 'Yes'}, R)
    assert len(r['triggers']) == 1 and r['triggers'][0]['rel_ms'] == 10 and r['n_rows'] == 4, r
def t_no_stale_ask_no_trigger():
    r = L.replay([row(R + 10, 'Yes', [(0.97, 100)])], MK, {'c1': 'Yes'}, R)
    assert r['triggers'] == []
def t_signer_timed_and_feed_lag():
    r = L.replay([row(R + 10, 'Yes', [(0.5, 100)], lag=7)], MK, {'c1': 'Yes'}, R, signer=lambda o: sum(range(50000)))
    x = r['triggers'][0]
    assert x['feed_lag_ms'] == 7 and x['sign_us'] > 100 and x['ready_us'] >= x['sign_us'], x
def t_can_fail_mutant():                                               # a wrong winner must change the outcome
    r = L.replay([row(R + 10, 'Yes', [(0.5, 100)])], MK, {'c1': 'No'}, R)
    assert r['triggers'] == []
def t_summary():
    s = L.summarize(L.replay([row(R + 10, 'Yes', [(0.5, 100)])], MK, {'c1': 'Yes'}, R))
    assert s['n_triggers'] == 1 and s['ready_us']['median'] > 0

if __name__ == '__main__':
    n = 0
    for k, f in list(globals().items()):
        if k.startswith('t_'): f(); n += 1
    print('ok', n, 'checks')
