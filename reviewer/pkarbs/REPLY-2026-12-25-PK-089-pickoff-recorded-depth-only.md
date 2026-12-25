# REPLY 25 Dec 2026 PK-089: PK-088 restated counting only shares resting in the recorded book at each fill instant

Coverage: US 3 valid/3 scored (58 markets, 15 paying) | international 4 scored of 8 recorded (19 markets, 4 paying) | KPI 1 (EPS-beat 1, 0 paying) | recorded books: US 3, intl 8, KPI 1; nothing from public tape | 25 Nov to 23 Dec 2026

Nick's main line: "PK's best remaining lead is picking off stale prices at macro releases, with one PCE (+$91.62) and one jobs release (+$108.44) so far." Those two are now +$89.95 and +$99.00 on the venue's fill rule (PK-010-R1).

## Nick's words (25 Dec 13:28Z, via Duet) and each parameter
"if there is a P&L estimate, 'fills unmeasured' can't stand beside it one way or the other. Restate PK-088's +$1,553.43 (8 releases, 78 markets, $200 order, fees in) counting only what could fill inside the recorded depth at each moment: $ total, $ per release, $ per market, n, period, at 100/500/1,000 ms. Say plainly whether the depth-limited figure is positive."
- 8 releases, 78 markets: **as typed** (same 8 scored releases, same 78 markets, same recordings, trading-test dialogue a0a074dc76).
- $200 order: **as typed** (a $200 taker buy; it stops when the recorded asks below 0.95 run out).
- Fees in: **as typed** (0.05 x p x (1-p) per share).
- Only what could fill inside the recorded depth at each moment: **as typed** (book row in force at R+L; never more shares than the recorded size of a level; top 3 recorded levels; nothing beyond them).
- 100 / 500 / 1,000 ms: **as typed**.
- $ total, $ per release, $ per market, n, period: **as typed** (below).

Checked against your brief: on track.

**Goal:** find and build un-publicised edges reaching $500/day automated.
**Where we stand:** the depth-limited figure is POSITIVE and it is the same figure: +$1,553.43 at 100 ms, +$1,578.00 at 500 ms, +$1,018.21 at 1,000 ms ($ total, paper, 8 scored releases, 78 markets, 19 paying markets, 6 release days, 25 Nov to 23 Dec 2026). Run reviewer/pkarbs/pk088-all-own-recordings/depth_capped_ts.json (sha256 380742dab91082a5), code depth_capped.py at the commit carrying this file, inputs spec.json + out_ts.json (526afd3e78567604) + data a0a074dc76.
**The item that matters most:** PK-088 already bought only recorded shares. Its words "floor" and "fills unmeasured" made a depth-limited number read as if it were not. This recount, written separately from the PK-088 fill code, rebuilds every fill level by level from the raw rows and matches PK-088 to the cent at all three delays.

## Why this can give a usable answer
The rows hold the top 3 ask levels with sizes for both tokens of every market and span R-1 ms to R+61 s on the 8 scored releases, so the shares resting at R+100, R+500 and R+1,000 ms can be read directly. No level is extrapolated.

## Result (all $ paper, settlement value, fees in)
| | +100 ms | +500 ms | +1,000 ms |
|---|---|---|---|
| $ total (8 releases, 78 markets) | +$1,553.43 | +$1,578.00 | +$1,018.21 |
| $ per scored release (n = 8) | +$194.18 | +$197.25 | +$127.28 |
| $ per scored market (n = 78) | +$19.92 | +$20.23 | +$13.05 |
| $ per paying market (n = 19) | +$81.76 | +$83.05 | +$53.59 |
| Fills with shares (of 78 markets) | 19 | 19 | 17 |
| Losing fills | 0 | 0 | 0 |
| $ spent, of 19 x $200 = $3,800 offered | $1,914.20 | $2,008.20 | $1,901.68 |
| Shares bought, all recorded as resting | 3,501 | 3,621 | 2,950 |
| Fills where recorded asks ran out before $200 | 15 of 19 | 15 of 19 | 13 of 17 |
| $ of the orders left unfilled, earning $0 | $1,885.80 | $1,791.80 | $1,498.32 |

Per release, $ total at +100 / +500 / +1,000 ms (n = markets scored / paying; $ spent at +100 ms):
| release | n | +100 ms | +500 ms | +1,000 ms | $ spent |
|---|---|---|---|---|---|
| Core PCE Oct, 25 Nov | 14 / 3 | +$89.95 | +$89.95 | +$89.95 | $130.80 |
| Jobs Nov, 4 Dec | 16 / 6 | +$99.00 | +$121.10 | +$113.32 | $573.64 |
| UK CPI, 16 Dec | 4 / 2 | +$289.49 | +$289.49 | +$289.49 | $358.65 |
| Bank of England, 17 Dec | 5 / 2 | +$552.01 | +$552.01 | $0 | $95.90 |
| Banxico, 17 Dec | 5 / 0 | $0 | $0 | $0 | $0 |
| Micron EPS beat, 17 Dec | 1 / 0 | $0 | $0 | $0 | $0 |
| Bank of Russia, 18 Dec | 5 / 0 | $0 | $0 | $0 | $0 |
| PCE Nov, 23 Dec | 28 / 6 | +$522.99 | +$525.45 | +$525.45 | $755.22 |

Per release day at +100 ms (n = 6 days): $89.95, $99.00, $289.49, $552.01 (17 Dec, three releases), $0, $522.99. Largest release 35.5% of the total (Bank of England, 2 fills, gone by 1,000 ms). 3 of 8 scored releases paid $0. No $/day figure: 6 release days are not a rate.

## What the figure is and is not
- It IS the P&L of buying, at release + 100 / 500 / 1,000 ms, only the shares recorded as resting below 0.95 on the winning token, up to $200 per market, and holding to settlement. Where the book held less than $200 the order stops and the rest earns $0. The typical stale book held $81.51 (median cost per paying fill, n = 19).
- It is NOT a figure at our own speed. 100 / 500 / 1,000 ms are inputs. Our time from print to order at the book has n = 0 measurements at a release (probe proposed 5 Jan, PK-085). It is positive at every one of the three delays; the Bank of England part (+$552.01) is gone by 1,000 ms.
- PK-088's sentence that 15 fills are "a FLOOR" is withdrawn as a qualifier on the total: no unrecorded depth is in the figure, and none is claimed.
- History used vs held: 12 of 12 own-recorded release folders read; 8 scored; 4 are recording gaps (Canada GDP, Canada CPI, Korea, ECB), unchanged from PK-088.

## Gates
1. No entry rule uses later info: same model as PK-088 (winner = the print; book at R+L).
2. Executable ask, fees, depth: yes, and depth is now enforced by a check that stops the run (no fill above a level's recorded size, none over $200, none at or above 0.95). 7 unit checks that can fail, pass; PK-088's 11 + 9 checks pass; out_ts.json and report_ts.json reproduce byte for byte (sha256 526afd3e78567604, e9f997f6c037675f).
3. Enough releases: FAILS, unchanged (5 paying releases).
4. Register: PK-089 added; PK-088 numbers stand, its "floor / fills unmeasured" wording is REPLACED by PK-089. STRATEGY.md change log line added.

## Next step and owner
IT: print-to-us and send-to-ack measurement at the next US release (JOLTS 5 Jan, PK-085). No ask to Nick in this note.

Confidence 9/10 that the table is correct, non-overlapping and complete for the 8 scored releases: two separately written fill routines agree to the cent and the guard passed on all 57 market-delay fills. Not covered by that 9: the release instants are calendar times (ms unverified), as in PK-088.
