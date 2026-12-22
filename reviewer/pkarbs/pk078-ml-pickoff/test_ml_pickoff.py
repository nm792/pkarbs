#!/usr/bin/env python3 -I
"""Tests for ml_pickoff.py. Every check can fail: each asserts a number a wrong implementation would get wrong."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ml_pickoff as m

n = 0


def ok(c, msg):
    global n
    assert c, msg
    n += 1


R = 1_000_000


def base(t, bids, asks):
    return {'type': 'base', 'book': {'as_of': t, 'bids': [{'price': p, 'size': s} for p, s in bids], 'asks': [{'price': p, 'size': s} for p, s in asks]}}


def d(t, side, p, s):
    return {'type': 'delta', 't': t, 'side': side, 'price': p, 'size': s}


def tr(t, p, s):
    return {'type': 'trade', 't': t, 'price': p, 'size': s, 'side': 'BUY'}


# Winner YES. Stale asks 0.20 x 100 and 0.40 x 500 rest before R; 0.97 is above the cap.
ev = [base(R - 5000, [(0.10, 1000)], [(0.20, 100), (0.40, 500), (0.97, 1000)]),
      d(R + 300, 'SELL', 0.20, 0),            # first stale level pulled at +300 ms
      tr(R + 300, 0.20, 100),
      d(R + 700, 'SELL', 0.40, 0),            # last stale level gone at +700 ms
      d(R + 700, 'SELL', 0.90, 50),           # a NEW ask below the cap appears after the print
      d(R + 2000, 'SELL', 0.90, 0)]
r = m.score_market(ev, R, 'Yes')
ok(r['result'] == 'SCORED', 'scored')
ok(abs(r['pre_stale_usd'] - (20 + 200)) < 1e-9 and r['pre_stale_levels'] == 2, 'pre-release stale $ excludes the 0.97 level')
ok(r['first_trade_ms'] == 300 and r['first_best_ask_change_ms'] == 300 and r['stale_gone_ms'] == 700, 'lifetimes in ms after R')
a = r['lat']['100']
sh = 100 + 180 / 0.40
fee = 0.05 * (0.2 * 0.8 * 100 + 0.4 * 0.6 * 450)
ok(abs(a['cost_200'] - 200) < 1e-9 and abs(a['shares_200'] - sh) < 1e-9, '$200 walks two levels at +100 ms')
ok(abs(a['fee_200'] - fee) < 1e-9 and abs(a['pnl_200'] - (sh - 200 - fee)) < 1e-9, 'fee 0.05*p*(1-p) per share per level, pnl = shares - cost - fee')
ok(abs(a['cost_all'] - 220) < 1e-9 and abs(a['shares_all'] - 600) < 1e-9, 'take-all stops at the cap')
b = r['lat']['500']
ok(b['best_ask'] == 0.40 and abs(b['cost_200'] - 200) < 1e-9 and abs(b['shares_200'] - 500) < 1e-9, 'at +500 ms only the 0.40 level is left')
ok(abs(b['pre_stale_surviving_usd'] - 200) < 1e-9, 'surviving pre-release stale $ at +500 ms')
c = r['lat']['1000']
ok(c['pre_stale_surviving_usd'] == 0 and abs(c['stale_usd'] - 45) < 1e-9, 'at +1 s pre-release asks are gone; the new 0.90 ask is counted as depth, not as surviving')
ok(abs(c['cost_200'] - 45) < 1e-9 and abs(c['pnl_200'] - (50 - 45 - 0.05 * 0.9 * 0.1 * 50)) < 1e-9, 'partial fill when depth < $200')

ok(abs(r['ceiling_pnl_all_any_instant'] - (600 - 220 - 0.05 * (0.2 * 0.8 * 100 + 0.4 * 0.6 * 500))) < 1e-9 and r['ceiling_at_ms_rel'] == -5000, 'ceiling = best take-all at any instant')

# A row stamped exactly R+L is visible at R+L; a row 1 ms later is not.
ev2 = [base(R - 10, [], [(0.30, 100)]), d(R + 100, 'SELL', 0.30, 0), d(R + 101, 'SELL', 0.10, 999), d(R + 5000, 'SELL', 0.10, 0)]
r2 = m.score_market(ev2, R, 'Yes')
ok(r2['lat']['100']['cost_200'] == 0, 'no look-ahead: the 0.10 ask at +101 ms is not taken at +100 ms')

# Already repriced before R: nothing below the cap, so $0 and no fill.
ev3 = [base(R - 10, [(0.98, 10)], [(0.99, 100)]), d(R + 4000, 'SELL', 0.99, 50)]
r3 = m.score_market(ev3, R, 'Yes')
ok(r3['pre_stale_usd'] == 0 and all(r3['lat'][k]['pnl_200'] == 0 for k in r3['lat']), 'ask at 0.99 gives zero fill and zero pnl')
ok(r3['stale_gone_ms'] is None, 'no stale ask means no lifetime, not zero')

# Winner NO: never priced from the YES book. Only a labelled cross-check.
ev4 = [base(R - 10, [(0.80, 100)], [(0.85, 100)]), d(R + 4000, 'BUY', 0.80, 0)]
r4 = m.score_market(ev4, R, 'No')
ok(r4['result'].startswith('NO token book not in ML') and 'lat' not in r4 and 'pre_stale_usd' not in r4, 'winner NO gets no $ from the YES book')
ok(abs(r4['derived_no_crosscheck']['pre_stale_usd'] - 20) < 1e-9, 'cross-check ladder = 1 - YES bid')

# Coverage and winner guards.
ok(m.score_market([base(R + 5, [], [(0.3, 1)]), d(R + 5000, 'SELL', 0.3, 0)], R, 'Yes')['result'].startswith('NOT COVERED'), 'data starting after R is not covered')
ok(m.score_market([base(R - 5, [], [(0.3, 1)]), d(R + 400, 'SELL', 0.3, 0)], R, 'Yes')['result'].startswith('NOT COVERED'), 'data ending before R+1 s is not covered')
ok(m.score_market(ev, R, None)['result'] == 'NO WINNER MAPPED', 'no winner, no score')

# Losing token is never bought: scoring the same book with winner No yields no pnl key at all.
ok('lat' not in m.score_market(ev, R, 'No'), 'loser YES token is not bought')

# Summary: per class totals and per-event mean.
rows = [dict(r, event='E1', event_class='X'), dict(r3, event='E2', event_class='X'), dict(r4, event='E3', event_class='X')]
s = m.summarize(rows)['X']
ok(s['events_listed'] == 3 and s['events_scored'] == 2 and s['events_with_stale_ask'] == 1 and s['markets_winner_no_unpriced'] == 1, 'class counts')
ok(abs(s['lat']['100']['pnl_200_per_scored_event'] - r['lat']['100']['pnl_200'] / 2) < 1e-9, '$ per scored event divides by scored events, zeros included')
print('ok', n, 'checks')
