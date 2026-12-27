# REPLY 25 Dec 2026 PK-088: macro and KPI pickoff on EVERY release we recorded ourselves, one scorer, fees and depth

Coverage: US 3 valid/3 scored (58 markets, 15 paying) | international 4 scored of 8 recorded (19 markets, 4 paying) | KPI 1 (EPS-beat 1, 0 paying) | recorded books: US 3, intl 8, KPI 1, Predict.fun 0; nothing from public tape | 25 Nov to 23 Dec 2026

Checked against your brief: on track. One result, own recordings only, executable own-token asks with fee and depth. Executability stays UNMEASURED (print-to-us n = 0), so every $ below is paper at an ASSUMED 100 / 500 / 1,000 ms, and the measured part is given as a ms budget.

**Goal:** find and build un-publicised edges reaching $500/day automated.
**Where we stand:** +$1,553.43 total at +100 ms, +$1,578.00 at +500 ms, +$1,018.21 at +1,000 ms, paper, on 8 scored releases, 78 markets, 19 paying markets, 6 release days (25 Nov to 23 Dec 2026). $ per scored release +$194.18 (n = 8); $ per paying market +$81.76 (n = 19); cost $1,914.20, fees $33.85 at 100 ms. Run reviewer/pkarbs/pk088-all-own-recordings/out_ts.json (sha256 526afd3e78567604), report_ts.json (e9f997f6c037675f), spec.json, code = the commit carrying this file, data trading-test dialogue a0a074dc76.
**The item that matters most:** all three US releases we recorded left stale asks alive for 1.9 to 8.8 s (jobs 4 Dec 1,858 to 3,547 ms; core PCE 25 Nov 4,822 to 6,518 ms; PCE 23 Dec 8,677 to 8,799 ms), far longer than the non-US ones (BoE 810 ms, UK CPI 1,448 ms). What is missing to call any of it executable is one number: how many ms after the print the number reaches us. It has never been measured (n = 0).

## Nick's words and the spec, parameter by parameter
"Send each project its late list"; "delivering nothing is not finishing the task". Item 1: the macro and corporate-KPI pickoff across all regions, central banks, KPIs and Predict.fun, on our own recordings, at executable prices with depth. Item 2 remainder: score Canada GDP if its book exists.
- Scope all regions, central banks, KPIs, Predict.fun: **as typed** (every own-recorded release folder is in spec.json, 12 of 12; Predict.fun has 0 recorded release books, named below).
- Own recordings only: **as typed** (no MarketLens, no public tape).
- Executable price with depth: **as typed** (own YES and NO books separate, $200 taker spend walking asks below 0.95, fee 0.05 x p x (1-p), top 3 recorded levels).
- Model: PK-080 scorer own_pickoff.py copied unchanged (11 checks pass); latency grid 100 / 500 / 1,000 ms; exits 10 s and 60 s: **as typed**.
- Added, not a parameter: all_report.py (depth flag per fill, ms budget, totals; 9 checks that can fail, pass).
- History used vs held: 12 of 12 own-recorded release folders. Two were never scored on this model before: core PCE 25 Nov and jobs 4 Dec (PK-010 scored them with a fixed-share fill rule that PK-059 flagged).

## Why this can give a usable answer
Rows carry exchange ms and our receive ms, hold both tokens' books, and span R-1 ms to R+61 s for the 8 scored releases. Stale asks lived 0.8 to 8.8 s, so a 100 ms to 1 s grid is inside the window. The 4 others fail the window check and are reported as gaps, not $0.

## Result by release ($ total per release, paper, n = markets scored / paying)
| release (R, UTC) | class | n scored / paying | +100 ms | +500 ms | +1,000 ms | of which fills NOT depth-limited (+100 ms) | stale asks gone, ms after R | ms left for the print to reach us (ack 206 ms median / 1,281 ms p90) |
|---|---|---|---|---|---|---|---|---|
| Core PCE Oct, 25 Nov 13:30 | US | 14 / 3 | +$89.95 | +$89.95 | +$89.95 | $0 (0 of 3 fills) | 4,822 to 6,518 | 4,616 / 3,541 |
| Jobs Nov, 4 Dec 13:30 | US | 16 / 6 | +$99.00 | +$121.10 | +$113.32 | $21.44 (1 of 6) | 1,858 to 3,547 | 1,652 / 577 |
| UK CPI, 16 Dec 07:00 | intl macro | 4 / 2 | +$289.49 | +$289.49 | +$289.49 | $159.26 (1 of 2) | 1,448 and 1,455 | 1,242 / 167 |
| Bank of England, 17 Dec 12:00 | intl central bank | 5 / 2 | +$552.01 | +$552.01 | $0 | $0 (0 of 2) | 810 and 821 | 604 / -471 (does not fit at p90) |
| Banxico, 17 Dec 19:00 | intl central bank | 5 / 0 | $0 | $0 | $0 | - | none | - |
| Micron EPS beat, 17 Dec | KPI | 1 / 0 | $0 | $0 | $0 | - | none (R unverified, no newswire time) | - |
| Bank of Russia, 18 Dec 10:30 | intl central bank | 5 / 0 | $0 | $0 | $0 | - | none | - |
| PCE Nov, 23 Dec 13:30 | US | 28 / 6 | +$522.99 | +$525.45 | +$525.45 | $216.45 (2 of 6) | 8,677 to 8,799 | 8,471 / 7,396 |
| **Total** | | **78 / 19** | **+$1,553.43** | **+$1,578.00** | **+$1,018.21** | **$397.15 (4 of 19 fills)** | | |

By group at +100 / +500 / +1,000 ms: US +$711.93 / +$736.50 / +$728.72 (3 releases, 58 markets, 15 paying); international macro +$289.49 at all three (1 release, 4 markets, 2 paying); international central banks +$552.01 / +$552.01 / $0 (3 releases, 15 markets, 2 paying); KPI $0 (1 release, 1 market).
Per release day at +100 ms (n = 6 days): $89.95, $99.00, $289.49, $552.01, $0, $522.99. Largest single release 35.5% of the total (BoE). No $/day figure: 6 release days are not a rate.
Receive-time basis (what our recorder had seen): +$1,554.39 / +$1,578.00 / +$1,018.21 (report_recv.json), same fills.
Exit instead of settlement (sell into the recorded top-3 bids 10 s after entry): jobs 4 Dec and PCE 23 Dec keep their P&L within $2. Core PCE 25 Nov, UK CPI and BoE No-change do not: the 3 recorded bid levels at +10 s were too thin or too low to sell the shares near $1 (42 to 441 shares left unsold). Settlement P&L is the figure used, so those fills assume holding to settlement.

## Depth (what "with depth" shows)
- Only the top 3 ask levels were recorded. 15 of 19 paying fills took every recorded ask below 0.95 before $200 was spent: $1,156.28 of the $1,553.43 (74.4%) is from such fills. For those the recorded fill is a FLOOR (the levels were there; a deeper book could only add shares). Evidence it is a floor: BoE No-change paid +$462.03 on our 3 levels and +$1,106.9 on the full MarketLens ladder (PK-078).
- 4 fills spent the full $200 inside the top 3: $397.15 at +100 ms (jobs 4.1% No $21.44; UK CPI 3.5-3.6% Yes $159.26; core PCE MoM 0.2% Yes $106.26 and 0.3% No $110.20). These 4 do not depend on unrecorded depth.
- Median cost per paying fill $81.51 (n = 19), so the typical stale book held well under $200 at the top 3.

## Latency fit (no $ is claimed as executable)
Chain: print reaches us, we decide, order reaches the book.
- Decide: 7.4 us median, 123.6 us max (PK-084, n = 16, container). Measured, negligible.
- Order to book: 206 ms median, 1,281 ms p90, n = 30 orders 21-22 Oct, NOT at a release. No measurement at a release (23 Dec probe did not run; next slot proposed 5 Jan, PK-085).
- Print to us: n = 0. The one attempt (BLS public API, CPI 10 Dec) returned 503 on 50 of 54 polls and first answered at R+15.2 s, later than every stale window here, so the public API is not a usable source on that one sample.
- Gap in ms: the last column of the table. US releases leave 1.7 to 8.5 s for the print at the median ack and 0.6 to 7.4 s at p90. UK CPI leaves 1.2 s / 0.17 s. BoE leaves 0.6 s at the median and misses by 471 ms at p90. Executability UNMEASURED, not "not executable".

## Recording gaps (not scored, not $0)
- **Canada GDP Oct (item 2): book does NOT exist at the release.** Rows end 13:00:00Z; at that row the 0.2 to 0.3% market was still bid 0.52 / ask 0.59. StatCan printed +0.2% on 23 Dec (The Daily dq261223a; CBC, BNN, RBC). The winning bucket was still unpriced 30 min after the file's 12:30Z "release", so the print came after the recorder stopped (StatCan's usual 08:30 ET = 13:30Z; exact time unverified, statcan.gc.ca is blocked here). n = 0 valid. Cause: recorder window taken from the Polymarket release field.
- Canada CPI 15 Dec: 0 rows (recorder slug mismatch). Korea unemployment: rows end 5,413 s before R. ECB 17 Dec: rows end 260 s before R (disk floor). US CPI 10 Dec: no book file exists (IT read P1910).
- KPI: 1 recorded release (Micron, $0, R unverified). 15 KPI events 1-17 Dec were not recorded (PK-082). The P121 earnings-beat book file (23 Nov to 5 Dec) has no release instants (newswire times), so it cannot be scored on this model.
- **Predict.fun: 0 recorded books at any macro or KPI release.** The capture (P983, 9 Dec) stopped at its preflight; the 17 Dec pull was fills, not books. Predict.fun counted 0 of 12 releases.

## Gates
1. No entry rule uses later info: stale = ask at R-1 ms; fill = book at R+L; the winner is the print, read from the settled book (core PCE Oct 0.3% and unemployment 4.0% agree with the print values in the PK-010 replay logs; the rest are book-read, exactly one Yes per family). Planted-edge, already-repriced and invalid-release tests pass.
2. Executable ask with fee and depth: yes. Fee 0.05 as typed (markets files say 0.01, which would add about $27).
3. Enough releases: FAILS. 8 scored, 5 paying (US 3, intl 2), KPI 1, Predict.fun 0.
4. Register: PK-088 added. PK-080 and PK-083 unchanged and included. PK-010 $ figures (+$91.62, +$108.44) REPLACED by PK-088 for the same two recordings (+$89.95; +$99.00 / +$121.10 / +$113.32). STRATEGY.md change log line added.

## Next step and owner
1. IT: a print-to-us measurement on the next US release (JOLTS 5 Jan, jobs 8 Jan) alongside the PK-085 probe. That single number turns the US rows into a fit or a gap.
2. IT: full-depth rows and recorder windows from the agency clock, not the Polymarket field (PK-REC-INTL-KPI-1, PK-REC-KPI-2 already filed); Predict.fun books for the same releases need the P983 preflight fixed first.
No ask to Nick in this note.

Confidence 8/10 that the table is correct, non-overlapping and complete for our own recordings. It reproduces PK-080 (+$841.50) and PK-083 (+$522.99) to the cent inside the same run. It would reach 9 with wire timestamps for each R (all are calendar times, ms unverified) and official prints for the book-read winners; neither changes a fill unless R is later than assumed by more than the stale window.
Sources: StatCan The Daily https://www150.statcan.gc.ca/n1/daily-quotidien/261223/dq261223a-eng.htm ; CBC https://www.cbc.ca/news/business/gdp-october-statcan-9.7472883 ; RBC https://www.rbc.com/en/economics/canadian-analysis/data-flashes/canadian-economy-edges-higher-in-october-but-q4-momentum-remains-soft/
Inputs: trading-test dialogue a0a074dc76, dialogue/from_agent/pkarbs/{P170-pce-books-2026112513.jsonl.gz + P170-pce-markets.jsonl, P245-jobs-20261204, PK-MACRO-RELEASES-20261222, PK-MACRO-PCE-GDP-20261223}.
