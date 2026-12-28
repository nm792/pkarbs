# PK-102 (28 Dec 2026): print-to-book latency on every recorded release, skip rule re-applied, PK-100 restated

Coverage: US 3 valid/3 scored (58 markets, 15 paying) | international 4 scored of 8 recorded (19 markets, 4 paying) | KPI 1 (EPS-beat 1, 0 paying) | recorded books: US 3, intl 8, KPI 1; nothing from public tape | 25 Nov to 23 Dec 2026

Nick's words (Duet relay, 28 Dec): "Measure it now without placing orders: for every release you have recorded (US, international and KPI, 25 Nov-23 Dec), take the official print time from the source's own feed or page and the time we first saw it on Prime, and compare both with the first move in the recorded Polymarket book. Report print-to-us and print-to-book in ms, with n, median and p90 per release. Add the known send-to-ack, J1 median 65.9 ms (n=84, 18 Dec). Then re-apply the skip rule on the measured figures and restate PK-100's $/day." All as typed, except two columns that cannot be filled (below).
Goal fit: this is the one number that turns the release pickoff (main line, +$1,553.43 paper) from paper into a measured $/day.

## Decisions first
1. **Print-to-us cannot be measured from anything we recorded: n = 0 for all 12 recorded releases.** The recorders (pm_event_books.js) wrote only Polymarket book rows. No folder holds an official print time or a "first seen on Prime" time. The "official print time" in every spec is the agency's scheduled minute, "ms unverified" (spec.json, PK-088). The only print-to-us datum ever taken is the BLS public API on CPI 10 Dec: 50 of 54 polls 503, first answer at R+15.2 s (n = 1, no book recorded); that is later than every stale window here (max 8.8 s), so if a public API were our print source the pickoff would pay $0. Missing input and IT row: R7 below, due 4 Jan 12:00Z.
2. **Print-to-book (first move in the recorded book, ms after the scheduled time R) is measured for 7 of 12 releases** (table A). The first token to move: PCE 23 Dec +121 ms, jobs 4 Dec +6 ms, PCE 25 Nov +1,034 ms, Bank of Russia +835 ms, BoE +810 ms, UK CPI +1,448 ms, Banxico +4,574 ms. For US prints the fastest participant reprices within about 0.1 s of the scheduled time, so the stale asks we score are the ones the first mover did not touch; they lived 0.81 to 8.8 s (stale_gone, table C).
3. **Skip rule re-applied with the J1 send figure.** Rule: skip a release when (stale window) minus (print-to-us) minus decide minus send is below 0. Send = J1 send-to-ack median 65.9 ms, p90 73.5 ms (n = 84, K2S orders, 18 Dec; all 86 orders p95 85.2 ms, p99 1,919 ms, max 5,890 ms). Decide 7.4 us (n = 16, container). With print-to-us unmeasured the rule gives a ceiling per release, in ms: print-to-us must be at most **BoE 737 ms, UK CPI 1,375 ms, jobs 1,785 ms, PCE 25 Nov 4,749 ms, PCE 23 Dec 8,604 ms** (window of the earliest paying fill minus 73.5 ms minus 0.0074 ms). This replaces PK-100's skip of BoE, which used the older ack p90 1,281 ms (n = 30, 21-22 Oct, not at a release) and gave -471 ms; with J1's 73.5 ms BoE is not skipped by send time alone, it is skipped only if print-to-us exceeds 737 ms. Gap: print-to-us unknown, so no release can be called executable or skipped yet.
4. **PK-100 restated as $ per day by print-to-us ceiling** (L = print-to-us + decide + send, send 73.5 ms; $200 orders; 29 calendar days; arithmetic on 6 release days, not a measured rate): table B2. In short: print-to-us up to about 425 ms keeps +$1,578.00 (+$54.41 a day, 10.9% of $500); up to about 925 ms +$1,018.21 (+$35.11 a day, 7.0%); up to about 1,425 ms +$728.72 (+$25.13, 5.0%); up to about 4,925 ms +$600.62 (+$20.71, 4.1%, US only); above about 8.9 s $0. Stand-alone it is a stack layer at every point; it never reaches $100 a day. The scheduled-time offset (print minus R) is ignored and is not measured.
5. **Next step and owner:** IT row R7 (Prime, read-only poll log of each official print source at the 5 Jan 15:00Z JOLTS/ISM slot and the next scheduled prints) so print-to-us gets its first n; then re-run this scorer with the measured number. Owner: IT (Prime) for the log, PK thread for the re-run. Open until then (item 8 of the check: not delivered as a result, stays open).

## A. Print-to-book: first move in the recorded book (ms after scheduled R, exchange timestamp; any token whose best bid or ask differs from its last state before R)
| release (R, UTC) | tokens moved / recorded | first move | per-token median | per-token p90 | tokens moved within 2 s | our feed lag, recv minus venue ts, R..R+10 s (n rows, median / p90) |
|---|---|---|---|---|---|---|
| Core PCE Oct, 25 Nov 13:30 (US) | 26 / 28 | +1,034 | +6,536 | +12,566 | 2 | 566, 63 / 174 ms |
| Jobs Nov, 4 Dec 13:30 (US) | 32 / 32 | +6 | +2,209 | +7,103 | 14 | 606, 52 / 152 ms |
| UK CPI, 16 Dec 07:00 | 8 / 8 | +1,448 | +1,452 | +1,455 | 8 | 132, 104 / 149 ms |
| Bank of England, 17 Dec 12:00 | 4 / 10 | +810 | +816 | +821 | 4 | 368, 37 / 131 ms |
| Banxico, 17 Dec 19:00 | 6 / 10 | +4,574 | +4,932 | +57,765 | 0 | 16, 17 / 26 ms |
| Bank of Russia, 18 Dec 10:30 | 6 / 10 | +835 | +869 | +2,317 | 4 | 150, 20 / 37 ms |
| PCE Nov, 23 Dec 13:30 (US) | 56 / 56 | +121 | +8,684 | +8,987 | 12 | 626, 24 / 102 ms |
| Micron EPS beat, 17 Dec | not measurable | R is a placeholder (SEC 8-K acceptance time); first move 7,278 s later, so R is not the print | | | | |
| Canada GDP 23 Dec | not measurable | R in file 12:30Z, StatCan prints 13:30Z; rows end 13:00Z | | | | |
| ECB 17 Dec, Korea 15 Dec | not measurable | rows end 260 s before R / 5,413 s before R | | | | |
| Canada CPI 15 Dec | not measurable | 0 rows | | | | |
Reading: n is tokens, not independent events; one release is one observation of print-to-book. The first move can be an anticipatory quote change, not a reaction to the print; jobs +6 ms is probably that. First-move stats say how fast the best participant is, not how fast we would be.

## B. Print-to-us (what Nick asked for) and send path, per release
| release | official print time and source | first seen on Prime | print-to-us (n, median, p90) | print-to-book first move | decide | send-to-ack (J1, n = 84) |
|---|---|---|---|---|---|---|
| all 7 measurable and 5 not | scheduled minute from the agency calendar, ms unverified; no feed or page timestamp recorded | not recorded anywhere | n = 0, none | table A | 7.4 us (n = 16) | median 65.9 ms, p90 73.5 ms |
Only print-to-us datum ever: BLS API, CPI 10 Dec, first answer R+15.2 s, n = 1 (PK-010). BoE site probes from J1 (20 fetches, not at a release): first byte median 94.0 ms, total 144.3 ms; that times the web page, not the print.

## B2. Paper $ by total latency L after the scheduled time ($200 order, own books, recorded top-3 depth, fee 0.05 x p x (1-p), asks below 0.95, hold to settlement; reproduces PK-100 +$1,553.43 at 100 ms to the cent)
| L ms | 100 | 500 | 750 | 1,000 | 1,500 | 3,000 | 5,000 | 9,000 |
|---|---|---|---|---|---|---|---|---|
| US (3 releases) | +$711.93 | +$736.50 | +$746.96 | +$728.72 | +$728.72 | +$673.79 | +$600.62 | $0 |
| UK CPI | +$289.49 | +$289.49 | +$289.49 | +$289.49 | $0 | $0 | $0 | $0 |
| BoE | +$552.01 | +$552.01 | +$552.01 | $0 | $0 | $0 | $0 | $0 |
| Total | +$1,553.43 | +$1,578.00 | +$1,588.46 | +$1,018.21 | +$728.72 | +$673.79 | +$600.62 | $0 |
| $ a day (29 d) | +$53.57 | +$54.41 | +$54.77 | +$35.11 | +$25.13 | +$23.23 | +$20.71 | $0 |
| % of $500 | 10.7% | 10.9% | 11.0% | 7.0% | 5.0% | 4.6% | 4.1% | 0% |
Finer grid (25 to 9,000 ms) in reports/pk102/pk102_output.txt. Print-to-us ceiling for a column = L minus 73.5 ms minus 0.0074 ms.

## C. Stale-ask window of the paying fills and the print-to-us budget it leaves (ms)
| release | paying fills | window (stale ask gone, ms after R): min / median / max | print-to-us ceiling at J1 median ack | at J1 p90 ack |
|---|---|---|---|---|
| Core PCE 25 Nov | 3 | 4,822 / 6,417 / 6,518 | 4,756 | 4,749 |
| Jobs 4 Dec | 6 | 1,858 / 2,482 / 3,547 | 1,792 | 1,785 |
| UK CPI 16 Dec | 2 | 1,448 / 1,452 / 1,455 | 1,382 | 1,375 |
| Bank of England 17 Dec | 2 | 810 / 816 / 821 | 744 | 737 |
| PCE 23 Dec | 6 | 8,677 / 8,723 / 8,799 | 8,611 | 8,604 |
Ceiling = minimum window minus decide minus ack. Banxico, Bank of Russia, Micron: 0 paying fills.

## D. Risk metrics, restated (paper, 6 scored release days; max drawdown $0 and 0 losing fills in every row because the paper buys the known winner: flat by construction, not evidence of safety)
| scenario ($200 orders) | total | worst paying day | days positive | per release day (25 Nov, 4 Dec, 16 Dec, 17 Dec, 18 Dec, 23 Dec) | max day spend incl. fees | 100% wrong-side stress, total / worst day |
|---|---|---|---|---|---|---|
| L 100 | +$1,553.43 | +$89.95 | 5 of 6 | 89.95, 99.00, 289.49, 552.01, 0, 522.99 | $770.55 | -$1,948 / -$771 |
| L 500 | +$1,578.00 | +$89.95 | 5 of 6 | 89.95, 121.10, 289.49, 552.01, 0, 525.45 | $770.60 | -$2,043 / -$771 |
| L 1,000 (BoE gone) | +$1,018.21 | +$89.95 | 4 of 6 | 89.95, 113.32, 289.49, 0, 0, 525.45 | $770.60 | -$1,932 / -$771 |
| L 1,500 (UK CPI gone) | +$728.72 | +$89.95 | 3 of 6 | 89.95, 113.32, 0, 0, 0, 525.45 | $770.60 | -$1,565 / -$771 |
| L 5,000 | +$600.62 | +$75.17 | 2 of 6 | 75.17, 0, 0, 0, 0, 525.45 | $770.60 | -$1,019 / -$771 |
Controls tested, same replay (total at L 100 / 500 / 1,000 / 1,500): $100 per order +$1,243.91 / +$1,261.93 / +$708.06 / +$543.99, max day spend about $498; $50 +$816.13 / +$817.48 / +$437.46 / +$354.62, about $269 to $294; $25 +$490.48 / +$490.98 / +$248.77 / +$206.59, about $144 to $151. A $50 order lowers the 100% wrong-side loss to -$823 (L 100) and the worst day to -$269. Per-event and per-day loss caps do not bite (all fills of an event land within one second; PK-100). PK-100 quoted max day spend $755.22 without fees; with fees it is $770.55. The wrong-side rate is not measured (stress rows are hypothetical).

## Gates
1 No look-ahead: first-move and window figures read rows after R only; fills use the book at R+L; winner = settled book (as PK-088). 2 Executable price: own YES and NO books, fee, recorded top-3 depth: yes. 3 Enough data: FAILS (print-to-us n = 0; 5 paying releases; KPI n = 1). Print-to-book design fits (ms rows spanning R..R+10 s for the 7 measurable releases). 4 Register: refines PK-100 (skip rule and $ a day now conditional on print-to-us), PK-088 (its "ms left" column used the 206/1,281 ms ack), PK-084 and Section 1 item 4; agrees with PK-089, PK-098; overturns none. 5 Full replay: all 12 recorded folders, 78 markets, same fills. 6 Units shown. 7 As typed: the two requested columns (official print time, first seen on Prime) cannot be filled: no source recorded them; rerun to Nick's spec needs R7. 8 Yardstick shown: 10.9% of $500 at best, UNPROVEN. 9 Goal fit stated.

Files: reports/pk102/pk102.py (+ firstmove.py, grid.py), pk102_output.txt, pk102_stdout.txt. Scorer own_pickoff.py = reviewer/pkarbs/pk088-all-own-recordings unchanged; books from trading-test dialogue (from_agent/pkarbs P170, P245, PK-MACRO-RELEASES-20261222, PK-MACRO-PCE-GDP-20261223). Send figure: trading-test branch marketlens-releases-20261219, pk076-latency/README.md and orders-joined-20261218.csv.gz (the brief's n = 84 is the K2S cell; PK-078 quoted n = 86 all cells, p90 76.1 ms).

Confidence 7/10 that the figures are right and complete for what the files can show (baseline reproduces to the cent; first-move statistics are one observation per release and may include anticipatory moves). To reach 9: the first print-to-us measurements from R7 and a send-to-ack taken at a release on Prime.
