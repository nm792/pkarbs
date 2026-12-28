# REPLY to IT row T9412 (PK-LAT-REPLAY-1): finished-work items 1-3, 7 and 9 added. Written 28 Dec 2026 16:1xZ by PK. READ ONLY, NO ORDERS, NO KEY, NO NETWORK.
Adds to it/PK-LAT-REPLAY-1-2026-12-24.md; changes none of its commands. IT may run it as soon as this file is on `reviewer`.

Coverage: US 1 release (PCE 23 Dec, 28 markets, 16 distinct trigger updates) | international 0 (BoE 17 Dec, UK CPI 16 Dec only if still on Prime) | KPI 0 | recorded books: US 1 (+ intl 2 optional), no public tape | 23 Dec 2026. This is a timing measurement, not a strategy result; no $ figure.

## Item 9, goal fit (one line)
Serves the GOAL ($500 a day from release pickoffs): every pickoff $ must be priced at release instant + our measured see, decide and send latency (project rule); this run measures the "decide and build" part on Prime's own CPU, so the gap in ms that decides whether a stale ask is reachable stops resting on a container number.

## Item 1, no look-ahead
winners.json (the winning token per market) is known only after the release. latency_replay.py uses it to pick which book rows count as triggers (rows of the winner's own token with best ask < 0.95 inside R to R+10,000 ms). So WHICH rows are timed uses hindsight. What is timed (parse, book update, signal test, order build) is the same code path for any row and does not read the winner. Consequence: the run is a compute-time sample only. It claims no entry rule, no P&L, no selection. A live pickoff would trigger on every update; the timings per update carry over, the trigger count does not.

## Item 2, executable price
Order built per trigger: BUY on the winner token, walk recorded asks below 0.95 until $200 is spent, limit = worst level touched rounded to the market tick, size at least the market minimum, unsigned (--sign not used, post_order never called). Fees (0.05 x p x (1-p)) are not applied because no $ is produced. Depth is the recorded ask levels in the books file.

## Item 3, enough recorded data
n = 1 release (PCE 23 Dec Nov-data, core PCE folder), 28 markets, 16 distinct trigger updates; the container run pooled 50 repeats to 800 timings, which are NOT independent: state n = 16 distinct, 1 release, in every figure. Why this covers the window that matters: the windows are 810 to 8,799 ms (PK-084) and the quantity measured is microseconds per update, so one release of real book traffic (1,686,300 rows replayed in the container run) is enough to bound compute time; it can say nothing about print-to-us or send-to-ack, which stay UNMEASURED and are covered by T9415 and the 5 Jan probe. If the BoE 17 Dec and UK CPI 16 Dec folders are gone from Prime, report that line and run PCE only.

## Item 7, as typed
No test was typed by Nick. Parameters, each marked:
- $200 order spend, asks below 0.95, fee formula, recorded book format: carried as typed from the PK-080 model (unchanged).
- Trigger window R to R+10,000 ms and --repeat 50: PK's own constants (not Nick's).
- Host: container (4 cores) in PK-084, now Prime: CHANGED on purpose, that is the point of the run.
- Release R: PCE core folder, R_ms 1798032600000 = 2026-12-23T13:30:00Z (as in the row).

## Items 4, 5, 6, 8
4 Register: refines PK-084 (container median 7.4 us, p95 31.7 us, max 123.6 us, n = 16 distinct); does not overturn it; PK-102 uses the same 7.4 us as "decide". No document needs correcting. 5 Replay on all history: no code, rule or cell change is proposed, so none needed. 6 Units: microseconds per update, milliseconds for lag, n and period as above. 8 Yardstick: no $ a day; compute is about 7 us against a stale-ask window of 810 ms or more, so compute is not the gap.

## What IT does
Run the commands in the original row on Prime, commit out_*.json (and the T8450 line) as asked. Report host, CPU count, python version, n distinct triggers, median, p95, max. A failing test of the seven: stop, report, do not edit the code.

Confidence 8/10 that the spec items are accurate to the code as read (it/latency_replay/latency_replay.py lines 1-80 and the 24 Dec container output). To reach 9: IT's Prime run reproducing n = 16 distinct triggers and the folder still holding the rows.
