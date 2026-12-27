# Weekend perps, weekend 1 (Sun 29 - Mon 30 Nov 2026): offline score of the P138 recordings (Reviewer, 6 Dec 14:40Z)

OFFLINE SIM on recorded own books, NOT Nautilus, NOT P&L. Rules frozen in reviewer/pkarbs/specs/SPEC-weekend-perps-copper-drift-nautilus-paper-2026-11-27.md section 2 (no refit). Data: trading-test dialogue/from_agent/pkarbs/P138-weekend-perps-data/ (P257 copy, sha256 in its README). Script legb_offline_20261130.py, output legb_20261130.jsonl.

## Leg A (copper / metals Sunday reopen fade): NOT SCOREABLE this weekend
The recorders started 29 Nov 23:54Z (P218), after the 23:00Z COMEX reopen, and the only file is hl_20261130 (first row 30 Nov 00:00:42Z). No book exists at T-30 (22:30Z). Zero cells, not a fail.

## Leg B (Polymarket perps post-open drift)
T = Mon 30 Nov 14:30Z. Signal S = PM mark at first poll >= 14:00Z vs F, |S| >= 100 bp. Entry: first recorded poll in [14:01, 14:10] (14:01:46Z), $200 walked on the taker side of the own book. Exit: first poll in [14:35, 14:40] (14:35:46Z). Fee 4 bp per side.
F PROXY (deviation, stated): Yahoo is blocked here, so F = PM perp mark (mark-history 1m) at Fri 27 Nov 18:00Z, the NYSE early close after Thanksgiving. The nearest symbol to the 100 bp line is GOOG at 148.5 bp, so a proxy error under about 48 bp cannot change any signal.

| symbol | cell | S bp | signal | net bp | depth within 5 bp at entry |
|---|---|---|---|---|---|
| SP500 | index | +40.2 | no | (+17.4 if traded) | $346k |
| NAS100 | index | +45.7 | no | (+46.2 if traded) | $352k |
| MU | equity | +307.5 | yes | +305.0 | $59k |
| GOOG | equity | +148.5 | yes | +131.4 | $74k |
| NVDA | equity | -231.3 | yes | -157.8 | $0 (spread wider than 5 bp) |
| AMD | equity | +237.0 | yes | +54.3 | $132k |
| SNDK | equity | +560.6 | yes | +502.1 | $30k |

Equity cell: 5 signals, 4 right sign, mean +167.0 bp net, sum +$16.70 at $200 each (SIM). Index cell: 0 signals.
This is ONE weekend = one cluster: no CI, no p-value. The locked rule needs >= 30 signals over >= 10 weekends and no weekend > 40% of net; one weekend cannot pass or fail it. SNDK alone is 60% of the weekend's net.
Weekday placebo not scored (no weekday recording).

## What it settles / next
- Leg B is consistent with the history (+35 bp, CI -22 to +96) but adds one cluster only. Next weekend recording (Sun 6 Dec 22:00Z to Mon 7 Dec 15:00Z) is NOT scheduled: starts are restricted through 7 Dec 00:24Z (P138) and no row exists. Recording must start by 22:30Z Sunday to catch leg A.
- To replace the F proxy: an official Friday close source (Yahoo is blocked in this sandbox; IT can fetch it on Prime).

Confidence 7/10: rules and data checked; F is a proxy; offline not Nautilus; n = 1 weekend. To reach 9: official Friday closes, and the Nautilus replay (spec G2) on the same books.
