"""Event-time gate checks (I-57). Texts are the real Gamma rules texts pulled 10 Dec 2026 (market descriptions, condition ids in the REPLY)."""
import datetime as dt
import mm_event_time as E
import mm_core as M

def z(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()

JENSEN = 'Jensen Huang is scheduled to deliver the keynote at NVIDIA GTC Washington, D.C. on December 1, 2026, at 2:00 PM ET (see: https://www.nvidia.com/gtc/dc).\n\nThis market will resolve'
SENATE = 'Jensen Huang is scheduled to testify before the Senate Committee on Banking, Housing, and Urban Affairs at the hearing "Protecting America\'s AI Advantage" on December 3, 2026, at 10:00 AM ET (see: x).'
SALES = 'This market will resolve based on the next earnings announcement of Salesforce currently scheduled to take place on December 2, 2026 at 5:00 PM ET.'
TREE = 'Donald Trump is scheduled to speak at the National Christmas Tree Lighting on the Ellipse in Washington, D.C., on December 3, 2026 (see: https://www.forth.news/x).'
PERIOD = 'This market will resolve to "Yes" if Donald Trump mentions the listed term between November 1, 2026, 12:00 AM ET and November 30, 2026, 11:59 PM ET. Otherwise, No.'

s = E.parse_schedule(JENSEN, '2026-12-01T23:59:00Z')
assert s.kind == 'event' and s.time_known and s.start == z('2026-12-01T19:00:00Z'), s          # 2 PM EST = 19:00Z (the I-57 case)
assert E.parse_schedule(SENATE).start == z('2026-12-03T15:00:00Z')                             # 10 AM EST
assert E.parse_schedule(SALES).start == z('2026-12-02T22:00:00Z')                              # 5 PM EST
t = E.parse_schedule(TREE, '2026-12-04T04:59:00Z')
assert t.kind == 'event' and not t.time_known and t.start == z('2026-12-03T05:00:00Z')         # date only: 00:00 ET
p = E.parse_schedule(PERIOD)
assert p.kind == 'period' and p.start == z('2026-11-01T04:00:00Z') and p.end == z('2026-12-01T04:59:00Z')   # EDT on 1 Nov, EST on 30 Nov (DST ends 1 Nov 02:00)
assert E.parse_schedule('no date here') is None and E.parse_schedule('') is None and E.parse_schedule(None) is None
# summer DST: 2 PM EDT = 18:00Z
assert E.parse_schedule('keynote on July 7, 2026, at 2:00 PM ET').start == z('2026-07-07T18:00:00Z')
assert E.parse_schedule('call on December 2, 2026 at 12:00 PM ET').start == z('2026-12-02T17:00:00Z')    # noon
assert E.parse_schedule('call on December 2, 2026 at 12:30 AM ET').start == z('2026-12-02T05:30:00Z')   # 12:30 AM
# gate
assert E.gate(s, s.start - 1) and not E.gate(s, s.start) and not E.gate(s, s.start + 1)
assert not E.gate(s, s.start - 899, guard_s=900) and E.gate(s, s.start - 901, guard_s=900)
assert not E.gate(None, 0)                                                                      # fail closed
# the I-57 buys: first fill 2026-12-01 22:59Z, 4 h after the keynote start, is blocked; old 'during' slots T-6h.. are all after the start
T = z('2026-12-01T23:59:00Z'); t0 = z('2026-11-24T02:56:37Z')
slots = M.slots(t0, T)
kept = E.slots_before_start(slots, s)
assert all(t < s.start for _, t in kept) and len(kept) < len(slots)
assert max(t for v, t in kept if v == 'during') < z('2026-12-01T19:00:00Z')            # during slots after 19:00Z (incl. 22:59Z, the I-57 buys) are gone
assert any(t >= s.start for _, t in slots) and not any(t >= s.start for _, t in kept)
print('test_mm_event_time: PASS', len(slots), '->', len(kept))
