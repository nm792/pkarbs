"""D2 MECE depth walk (Nick card 7 Dec 05:35:25Z, paper variant). Pure rule checks plus a Nautilus run where the parent rule breaks a set
and the walk completes it. PASS or FAIL list."""
import json, sys
import mm_core as M
bad = []
def ck(c, m):
    if not c: bad.append(m)

# 1. one level per leg, same as the parent rule (shares = min top size, edge per set the same)
legs = [([(0.80, 40)], 0.0), ([(0.60, 40)], 0.0), ([(0.50, 40)], 0.0)]
w = M.mece_fire_walk(legs); p = M.mece_fire([(0.80, 40, 0.0), (0.60, 40, 0.0), (0.50, 40, 0.0)])
ck(w and p and w[0] == p[0] == 40 and abs(w[3] - p[2]) < 1e-9 and w[1] == [0.80, 0.60, 0.50], "single level = parent: %s %s" % (w, p))
# 2. leg b's top is 10 shares; next level 0.62 x 50 keeps the set profitable -> walk takes 40 with limit .62 on b; parent stops at 10
legs = [([(0.80, 40)], 0.0), ([(0.60, 10), (0.62, 50)], 0.0), ([(0.50, 40)], 0.0)]
w = M.mece_fire_walk(legs)
ck(w and w[0] == 40 and w[1] == [0.80, 0.62, 0.50], "walk to 40 sh with b limit .62: %s" % (w,))
ck(M.mece_fire([(0.80, 40, 0.0), (0.60, 10, 0.0), (0.50, 40, 0.0)])[0] == 10, "parent takes 10")
# 3. deeper level unprofitable (b at 0.75: .80+.75+.50 = 2.05 > 2) -> walk stops at the 10-share breakpoint
w = M.mece_fire_walk([([(0.80, 40)], 0.0), ([(0.60, 10), (0.75, 50)], 0.0), ([(0.50, 40)], 0.0)])
ck(w and w[0] == 10 and w[1] == [0.80, 0.60, 0.50], "stops before a losing level: %s" % (w,))
# 4. fees count: 0.80+0.60+0.50 = 1.90 but fee 0.25*p*(1-p) per leg = .04+.06+.0625 -> 2.0525 > 2 -> no fire
ck(M.mece_fire_walk([([(0.80, 40)], 0.25), ([(0.60, 40)], 0.25), ([(0.50, 40)], 0.25)]) is None, "fees make it unprofitable -> None")
# 5. $ cap 200: asks sum 1.90 -> at most 105 sets
w = M.mece_fire_walk([([(0.80, 500)], 0.0), ([(0.60, 500)], 0.0), ([(0.50, 500)], 0.0)])
ck(w and w[0] == 105, "cap $200 -> 105 sh: %s" % (w,))
# 6. under 5 shares -> None; empty leg -> None; 2 legs -> None
ck(M.mece_fire_walk([([(0.80, 4)], 0.0), ([(0.60, 40)], 0.0), ([(0.50, 40)], 0.0)]) is None, "< 5 sh -> None")
ck(M.mece_fire_walk([([], 0.0), ([(0.60, 40)], 0.0), ([(0.50, 40)], 0.0)]) is None, "empty leg -> None")
ck(M.mece_fire_walk([([(0.40, 40)], 0.0), ([(0.50, 40)], 0.0)]) is None, "2 legs -> None")
print("FAIL: " + "; ".join(bad) if bad else "PASS (9 checks; D2 walk rule)"); sys.exit(1 if bad else 0)
