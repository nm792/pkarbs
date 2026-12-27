import ll_core as L
bad = []
def ck(c, m):
    if not c: bad.append(m)
b = {'up': (0.60, 0.62, [(0.62, 100), (0.63, 300), (0.65, 999)]), 'dn': (0.37, 0.40, [(0.40, 50)])}
t, sh, lim, r = L.decide(b)
ck(t == 'up' and lim == 0.64 and sh == 200, 'leader up, depth 400 in +2c -> 200 sh, $200/0.62 = 322: %s' % ((t, sh, lim, r),))
b2 = dict(b, up=(0.60, 0.62, [(0.62, 1000)]))
ck(L.decide(b2)[1] == 322, '$200 cap binds: floor(200/0.62) = 322')
ck(L.decide({'up': (0.91, 0.93, [(0.93, 100)]), 'dn': (0.05, 0.08, [(0.08, 9)])})[3] == 'leader bid >= 0.90', 'skip leader bid >= 0.90')
ck(L.decide({'up': (0.50, 0.56, [(0.56, 900)]), 'dn': (0.40, 0.45, [])})[3] == 'ask too high or spread too wide', 'spread > 0.04 skips')
ck(L.decide({'up': (0.80, 0.84, [(0.84, 900)])})[1] > 0 and L.decide({'up': (0.82, 0.86, [(0.86, 900)])})[1] == 0, 'ask 0.85 bound')
ck(L.decide({'up': (0.6, None, []), 'dn': (None, 0.4, [(0.4, 9)])})[3] == 'no two-sided book', 'one-sided books skip')
ck(L.leader({'up': (0.6, None, []), 'dn': (0.3, 0.32, [(0.32, 50)])}) == 'dn', 'leader only among two-sided tokens (never the winner, never 1 - other)')
ck(L.decide({'up': (0.60, 0.62, [(0.62, 8)])})[3] == 'depth under 5 shares', '50% of 8 sh = 4 < 5 skips')
go, miss = L.due(1000, L.ARMS_15M, 400, set())
ck(go == ['B'] and not miss, 'arm B at end-600: %s %s' % (go, miss))
go, miss = L.due(1000, L.ARMS_15M, 890, {'B'})
ck(miss == ['A'] and go == ['C'], 'A missed after 30 s late, C due: %s %s' % (go, miss))
print('FAIL: ' + '; '.join(bad) if bad else 'PASS (10 checks)')
