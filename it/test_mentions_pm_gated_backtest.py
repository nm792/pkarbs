"""Offline checks. Run: python3 -I test_mentions_pm_gated_backtest.py <mentions_pm_gated_backtest.py> <mm_event_time.py>"""
import sys, importlib.util
def load(n, p):
    sp = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(sp); sys.modules[n] = m; sp.loader.exec_module(m); return m
G = load('g', sys.argv[1]); E = load('e', sys.argv[2])
s = E.parse_schedule('keynote on December 1, 2026, at 2:00 PM ET')            # 19:00Z = 1796151600
tr = {'c1': [(1796151599, 'BUY', .1, 5, 0), (1796151600, 'BUY', .1, 5, 0), (1796151601, 'BUY', .1, 5, 0)], 'c2': []}
g = G.gated_trades(tr, s)
assert g['c1'] == [(1796151599, 'BUY', .1, 5, 0)] and g['c2'] == []              # strictly before start; the print AT the start is out
assert G.gated_trades(tr, None) == {'c1': [], 'c2': []}                          # no schedule = no fills (fail closed)
assert tr['c1'] and len(tr['c1']) == 3                                           # input untouched
print('test_mentions_pm_gated_backtest: PASS (4 checks)')
