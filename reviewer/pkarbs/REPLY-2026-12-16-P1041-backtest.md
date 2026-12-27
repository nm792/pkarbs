# REPLY 16 December 2026: P1041 backtest on every resolved earnings-beat market at executable prices (PK arbs)

**Goal:** find and build an automated, un-publicised edge worth $500/day; here, test the earnings-beat report-window pickoff properly, on all resolved markets, at prices a taker actually paid.
**Where we stand (measured):** 1,610 resolved Polymarket earnings-beat markets (closed.json, ends 29 Sep 2025 to 2 Dec 2026; 1,609 have a YES taker buy), Polymarket data-api v2 trades pulled 16 Dec (tapes: /mnt/project-files/earnings-beat/tapes2-data-api-v2-2026-12-16.tar.gz). Code reviewer/pkarbs/p1041-backtest-2026-12-16/ (eb_backtest.py, test_eb_backtest.py 21 checks pass, repro_prints.py), results result_wait600/3600/14400/86400.json, commit in the git log of this file. Register PK-017, PK-018; STRATEGY row 3 and INSIGHTS I-69 updated in the same commit.
**Matters most:** at executable prices the report-window pickoff does NOT work: entering 5 minutes after the nominal report time loses, -19.6% per $ on 101 trades (95% interval -31.6 to -7.3; wait 24 h). The earlier +22% to +29% was on last prints. The pre-news rule stays UNPROVEN, not dead: +8% to +25% per $, every interval includes 0.

## Method (frozen before the sweep, gates answered)
- **G1 no future info:** entry = FIRST taker BUY of the market's own YES token at or after the cut (D-1 20Z, D 00Z, D 08Z, D 11Z from the slug date; report = endDate + 300 s). Pre-news fills must come before endDate. The entry function takes no outcome argument (test); flipping and shuffling every outcome leaves the chosen trades and prices identical (test); a planted always-winner set gives +271% with MC p 0 and a no-edge set about -8% with p 0.81.
- **G2 executable:** price = what a taker really paid (side BUY, own YES token, never the NO token); fee = feeSchedule rate x p x (1-p) per share; hold to resolution. Size = min($200 / p, YES shares other takers bought within +2c of that price inside the window): a LOWER BOUND on book depth, not the book. Median first fill is only $8 to $9, so no $ figure here is a capacity figure. Assumption: `side` in v2 is the taker side and each row is one fill (single-sided rows, no pairs by transaction); UNVERIFIED against docs.
- **G3 count:** per cut 184 to 212 rule-band trades at wait 24 h (59 to 80 at 1 h); report window 13 (rule band) and 101 (all prices). Below 100 in most cells, so most cells are UNPROVEN whatever the sign.
- **G4:** register read PK-001 to PK-016; PK-004's -22.2% not reproduced (PK-018). Waits 600 s, 1 h, 4 h, 24 h and 5 cuts were all tried, so a single winner needs a stricter bar than 0.05 (spec: 0.0125 for 4 sweeps); none passes (smallest MC p 0.0198, D 00Z later half, n 33, wait 1 h).
- **Input check:** the print table of 5 Dec is reproduced from the new tapes: n 263, 266, 272, 250 vs 263, 266, 273, 250; all-trade means 15.2, 13.4, 30.2, 51.9 vs 15.2, 13.3, 29.7, 51.1; halves differ by up to 2.5 points (D-1 20Z later -4.5 vs -7.0; cause not found, tapes were re-pulled 11 days later).
- Not a clean test of price at T: a fill "at or after T" arrives a median 17 to 33 min (wait 1 h) or 32 to 170 min (wait 24 h) later. Short waits keep timing but cut n.

**Wait 3600 s, rule band 3c to under 50c:**

| Entry cut (UTC) | all trades | 95% CI of all, % per $ | early half | later half | split date |
|---|---|---|---|---|---|
| D-1 20Z | n 59, 4.63%, $-2.41/trade | [-32.7, 42.29] | n 29, 3.43%, $-9.27/trade | n 30, 5.78%, $4.21/trade | 2026-02-23 |
| D 00Z | n 65, 43.45%, $9.52/trade | [-14.69, 124.54] | n 32, 9.77%, $-6.79/trade | n 33, 76.11%, $25.34/trade | 2026-02-17 |
| D 08Z | n 71, 44.04%, $19.54/trade | [-12.54, 110.05] | n 35, 64.55%, $36.03/trade | n 36, 24.1%, $3.5/trade | 2026-02-12 |
| D 11Z | n 80, 18.04%, $23.75/trade | [-31.02, 74.35] | n 40, 15.52%, $33.26/trade | n 40, 20.56%, $14.24/trade | 2026-02-19 |
| report +300s | n 3, -100.0%, $-24.77/trade | None | n 1, -100.0%, $-15.33/trade | n 2, -100.0%, $-29.49/trade | None |

**Wait 3600 s, all prices 3c to 97c:**

| Entry cut (UTC) | all trades | 95% CI of all, % per $ | early half | later half | split date |
|---|---|---|---|---|---|
| D-1 20Z | n 473, 0.77%, $1.93/trade | [-5.02, 6.87] | n 236, 4.15%, $3.28/trade | n 237, -2.59%, $0.59/trade | None |
| D 00Z | n 497, 5.35%, $-0.19/trade | [-3.4, 16.62] | n 248, 0.65%, $-0.95/trade | n 249, 10.03%, $0.57/trade | None |
| D 08Z | n 585, 5.11%, $3.46/trade | [-2.36, 13.82] | n 292, 9.03%, $6.64/trade | n 293, 1.21%, $0.28/trade | None |
| D 11Z | n 492, 2.15%, $3.65/trade | [-6.16, 12.69] | n 246, 3.91%, $3.25/trade | n 246, 0.4%, $4.04/trade | None |
| report +300s | n 42, -13.6%, $-14.8/trade | [-32.14, 4.13] | n 21, -1.41%, $-10.24/trade | n 21, -25.8%, $-19.37/trade | None |

**Wait 86400 s, rule band 3c to under 50c:**

| Entry cut (UTC) | all trades | 95% CI of all, % per $ | early half | later half | split date |
|---|---|---|---|---|---|
| D-1 20Z | n 212, 8.24%, $-1.07/trade | [-16.04, 35.43] | n 106, 20.71%, $-12.42/trade | n 106, -4.23%, $10.29/trade | 2026-05-04 |
| D 00Z | n 211, 13.26%, $-9.63/trade | [-13.5, 44.63] | n 105, -6.5%, $-34.44/trade | n 106, 32.83%, $14.94/trade | 2026-04-28 |
| D 08Z | n 184, 17.5%, $-7.24/trade | [-9.36, 47.22] | n 92, 13.34%, $-34.79/trade | n 92, 21.65%, $20.31/trade | 2026-03-31 |
| D 11Z | n 152, 25.42%, $-6.64/trade | [-11.04, 66.11] | n 76, 19.72%, $-22.71/trade | n 76, 31.12%, $9.44/trade | 2026-03-09 |
| report +300s | n 13, -84.04%, $-87.6/trade | [-100.2, -51.92] | n 6, -100.0%, $-117.31/trade | n 7, -70.36%, $-62.13/trade | 2025-11-11 |

**Wait 86400 s, all prices 3c to 97c:**

| Entry cut (UTC) | all trades | 95% CI of all, % per $ | early half | later half | split date |
|---|---|---|---|---|---|
| D-1 20Z | n 1320, 0.88%, $-1.61/trade | [-3.56, 5.53] | n 660, -1.35%, $-6.84/trade | n 660, 3.12%, $3.61/trade | None |
| D 00Z | n 1287, 2.23%, $-3.57/trade | [-2.77, 7.78] | n 643, -1.53%, $-9.77/trade | n 644, 5.98%, $2.63/trade | None |
| D 08Z | n 1142, 2.1%, $-5.75/trade | [-3.25, 7.72] | n 571, -1.14%, $-14.8/trade | n 571, 5.35%, $3.3/trade | None |
| D 11Z | n 868, 3.91%, $-4.31/trade | [-2.92, 11.44] | n 434, 2.69%, $-9.6/trade | n 434, 5.13%, $0.99/trade | None |
| report +300s | n 101, -19.56%, $-26.67/trade | [-31.59, -7.33] | n 50, -12.42%, $-28.89/trade | n 51, -26.57%, $-24.49/trade | None |

## What this says
- **Report window:** all prices, R+300 s, n 101 (29 Sep 2025 to 24 Nov 2026): -19.6% per $ (-$26.67 per trade, total -$2,693.87 on $12,354 staked); under-50c band n 13: -84.0% (95% -100 to -52). Cheap YES five minutes after the report mostly loses (the market has already priced the number). The pickoff as written is not supported; the rule-band count (13) is too small to call it dead, the all-price result (n 101) is the sourced negative.
- **Pre-news rule (D-1 20Z to D 11Z):** under-50c +8.2% to +25.4% per $ at wait 24 h (152 to 212 trades), later halves -4.2% to +32.8%; none significant, and total $ is negative at depth-capped size (-$1.07 to -$9.63 per trade) because the larger fills lost. Prints said +13% to +51%; executable entries are 0.2 to 2.8 cents above the last print. Prices 0.80 to 0.97 lose 0.7% to 2.3%.
- **Stand-alone $/day:** none claimed; no figure here has book depth. **Stack layer:** not shown. **What would settle it:** book depth at the entry times (below) and the Q4 season forward test as a check.

## Historical book data (asked: what exists)
- CLOB `prices-history` is retired (API answers "retired", points to data-api v2 prices-history); CLOB `/book` returns nothing for closed markets. Not used.
- Oddpool lists historical order-book snapshots and trades on a free tier from 20 Mar 2026 (search result, docs host blocked in this session: UNVERIFIED), which would cover roughly the later half. The key is on Prime. **Ask to IT (added to the order, item 11):** coverage check for these 1,610 slugs and, where it covers, the top-10 ask ladder at each cut. PolyOrderBooks (free tier: 7 days, crypto) and a Hugging Face stream (5-minute batches) do not cover history. Dune and Telonex: not checked.

## Next step and owner
IT: Oddpool coverage and depth (item 11). PK: rerun with real ask depth where it covers, same code. Forward recording of Micron and Q4 season continues as a check only. Nick: nothing to decide.
Confidence 7/10. Not verified: the taker-side meaning of `side`, Oddpool coverage, the cause of the 2.5-point half difference, and the true report times. To reach 9: Oddpool depth on the same entries.
