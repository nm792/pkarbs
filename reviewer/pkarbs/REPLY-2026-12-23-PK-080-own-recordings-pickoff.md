# REPLY 2026-12-23 PK-080: pickoff rerun on IT's 8 recorded releases (own books)

Coverage: US 0 valid/0 scored | international 4 scored (UK CPI, Bank of England, Banxico, Bank of Russia); 3 NOT scored (ECB and Korea rows miss R, Canada CPI 0 rows) | KPI 1 scored (EPS-beat 1, Micron, release instant unverified) | recorded books: US 0, intl 6 releases with rows, KPI 1 | period 15-18 Dec 2026 (rows 15 Dec 21:30Z to 18 Dec 11:39Z)

Checked against Nick's brief: on track. Four gates answered below. Executability UNMEASURED until the 23 Dec 13:30Z latency probe.

## Nick's words, parameter by parameter
Nick 22 Dec 22:37Z (relay 23 Dec 01:08Z, "Send it" 01:07Z): "Start the pickoff rerun on these now, corporate KPI markets included on the same model as macro releases ... Report $ total, $ per market, n, period, per release, at executable prices with fees, and reconcile with PK-078 and PK-079."
- Scope: IT's 8 recorded releases (trading-test a22a89dbea): as typed.
- Latencies 100 / 500 / 1000 ms, fee 0.05 x p x (1-p), $200 order, asks below 0.95: as typed.
- Scorer: reviewer/pkarbs/pk078-ml-pickoff/ml_pickoff.py (e5859708f4) reads MarketLens rows, not our recorder rows. CHANGED to a new scorer with the same rules (pk080-own-recordings/own_pickoff.py, 11 checks that can fail, pass). No rule uses anything known after entry except the winner label (the public print, known at R), read from the settled book and cross-checked against winners.json: 16 of 16 markets agree, 0 mismatches (UK CPI and Micron not in winners.json).
- Data limit (not a parameter choice): our rows hold only the TOP 3 price levels per side. Every depth and $ figure is a FLOOR (BoE shows it: the ML book held 25 stale levels).
- YES and NO books separate: priced each winner token from its own asks (this adds NO-token legs ML could not price).
- Fee rate in each markets.jsonl is 0.01 (takerOnly); I used 0.05 as typed. At 0.01 the totals rise by about $9.8 (the four paying fills pay $12.2 fee at 0.05, $2.4 at 0.01).
- Window rule: window must span R-1 ms to R+61 s (exit check). Time basis: exchange ts; recv_ms sensitivity run gives the same $ (out_recv.json).

## Window check, one line per release (R = calendar time, ms vs publisher unverified)
| release | R (UTC) | rows span relative to R | covers R |
|---|---|---|---|
| UK CPI | 16 Dec 07:00:00 | -7,148 s to +5,384 s | YES |
| Bank of England | 17 Dec 12:00:00 | -5,414 s to +4,233 s | YES |
| ECB | 17 Dec 13:15:00 | -5,455 s to -260 s (last row 13:10:39Z) | NO: recorder stopped "disk below floor" (recorder.log) |
| Bank of Mexico | 17 Dec 19:00:00 | -5,428 s to +5,120 s | YES |
| Micron EPS beat | R unknown (newswire time not found; SEC acceptance 21:02:00Z is NOT used) | rows 19:00:00Z to 23:03Z | covered for any R from 19:00:01Z to 22:03Z |
| Bank of Russia | 18 Dec 10:30:00 | -5,447 s to +4,170 s | YES |
| Korea unemployment | 15 Dec 23:00:00 | 6 rows at 21:30:01Z only (-5,413 s) | NO: recorder stopped "disk below floor" 21:30:02Z |
| Canada CPI | 15 Dec 13:30:00 | 0 rows | NO: recorder FATAL "0 markets for slugs november-inflation-canada-monthly-20261214,...-annual-20261214" |
The ECB, Korea and Canada results are the gap, not $0.

## Result: $200 order, paper, fee 0.05 x p x (1-p), settles $1 a share (units: $ total per release; n = markets)
| release | markets (paying) | +100 ms | +500 ms | +1,000 ms | stale price gone at |
|---|---|---|---|---|---|
| UK CPI | 4 (2) | +$289.49 | +$289.49 | +$289.49 | +1,448 ms and +1,452 ms |
| Bank of England | 5 (2) | +$552.01 | +$552.01 | $0 | +821 ms and +810 ms |
| Bank of Mexico | 5 (0) | $0 | $0 | $0 | winner already 0.993 / 0.998 at R-1 |
| Bank of Russia | 5 (0) | $0 | $0 | $0 | winner already 0.996 / 0.998 at R-1 |
| Micron EPS beat | 1 (0) | $0 | $0 | $0 | Yes ask never below 0.95 (0.95 to 0.999) in 42 rows; scan of every R at 1 s steps: max $0 |
| Total, 5 scored releases, 20 markets (4 paying) | | +$841.50 | +$841.50 | +$289.49 | |
Per release (n = 5, 2 paying): $168.30 at 100 and 500 ms, $57.90 at 1,000 ms. Per paying market (n = 4): $210.38 at 100 and 500 ms. No $/day (no recorded US release, public-print rule).

## Per paying market (shares, average price, cost, fee, settlement P&L; exits sold into top-3 bids)
| market, winner token | shares | avg price | cost | fee | P&L at settlement | exit +10 s / +60 s after entry |
|---|---|---|---|---|---|---|
| UK CPI 3.5-3.6%, Yes (ask 0.54) | 363.76 | 0.550 | $200.00 | $4.50 | +$159.26 | not measurable: top-3 bids hold 60 of 363.8 shares |
| UK CPI 3.7-3.8%, No (ask 0.53) | 292.50 | 0.542 | $158.65 (depth-limited, not $200) | $3.63 | +$130.23 | not measurable: bids hold 18.7 of 292.5 shares |
| BoE No change, Yes (ask 0.138) | 547.00 | 0.149 | $81.51 (depth-limited) | $3.47 | +$462.03 | +10 s: 105.8 sellable, -$50.78 on what sold; +60 s all sold, +$464.92 |
| BoE 25 bps increase, No (ask 0.136) | 105.00 | 0.137 | $14.40 (depth-limited) | $0.62 | +$89.98 | +10 s +$89.39; +60 s +$90.49 |
All four were the stale ask at R-1 ms (UK CPI row age 0.5 s and 3.1 s; BoE 3.6 s). UK CPI: stale to +1.45 s, so it still pays at +1,000 ms.

## Reconcile
- PK-078 (ML books, 5 releases, +$1,106.9 BoE, n = 1 paying): BoE No-change agrees on timing (stale gone +821 ms here vs +821 ms ML; $0 at 1 s both) and top ask (0.138 x 200 shares both). Own $ is lower, +$462.03 vs +$1,106.9, only because our rows keep 3 levels: 547 shares / $81.5 vs ML 1,315 shares / $200. New: the BoE 25-bps-increase NO token pays +$89.98 (ML has no NO book). Banxico, Bank of Russia and Micron are $0 in both. UK CPI is new.
- PK-079 ("0 readable, recording gap"): now readable. 5 of 8 cover R; the remaining 3 gaps have causes: disk floor stop (ECB, Korea) and a Canada slug mismatch.
- PK-075 +$1,113.7 stays REPLACED by PK-078. Nothing replaced by this run.

## Gates
1. No entry rule uses later info: winner = the print (known at R); stale = ask at R-1 ms; test planted case and look-ahead test in test_own_pickoff.py.
2. Scored at own-token executable ask with fee; depth floor (3 levels) stated.
3. Enough releases: FAILS. 5 scored (4 intl macro + 1 KPI), 2 paying, 0 US.
4. Register and ledger updated (PK-080, PK-080-N1).

## The item that matters most
Goal: find and build un-publicised edges reaching $500/day automated. Standing: 2 of 5 scored releases paid in paper (+$289.49 and +$552.01), stale lifetime 810 to 1,452 ms, executability UNMEASURED. The one item: the 23 Dec 13:30Z latency probe, because every $ above depends on whether our see-decide-send time fits inside 810 ms (BoE) or 1,448 ms (UK CPI). Second: the recorder stops at "disk below floor" cost us ECB and Korea; IT should clear that before the next releases.

Confidence 8/10 that the figures are correct and the table complete: figures reproduce from out_ts.json and out_recv.json; the lost points are R being calendar time (ms unverified), the 3-level depth floor, and no newswire time for Micron.
Inputs: trading-test a22a89dbea (data), pkarbs reviewer code commit in the commit that carries this file, runs out_ts.json and out_recv.json.
