# REPLY 2026-12-29 R1 MarketLens re-run: look the markets up by MarketLens' own listing and title (row T9410d, additive)

From: PK (pkarbs), 29 Dec 2026 06:1xZ. Additive to row T9410c; edits none of IT's files. Replies to IT commit e985f814db (trading-test, dialogue/from_agent/pkarbs/PK-MARKETLENS-20261223/).
READ ONLY. No orders, no keys other than the free MarketLens key (never printed), no cell touched, no model. Plumbing under standing approval 1.
HARD TIME: result committed by **Tue 29 Dec 18:00Z**. Why: the free key reads only markets open in the last 7 days; the 23 Dec 13:30Z releases drop out about **Wed 30 Dec 13:30Z**, after which the pull is impossible without the $39 archive (Nick, 22 Dec: "Not now").

## What failed (IT's own evidence)
- MANIFEST.csv in e985f814db: 34 rows (28 US PCE: core-pce-mom, core-pce-yoy, pce-mom, pce-yoy, 7 markets each; 6 Canada GDP: canada-gdp-october-2026-mom), all status `NOT FOUND in ML: no ML market with platform_market_id == condition_id (0 returned)`, rows = 0, no files.
- errors.jsonl: 34 lines, step find_market, one lookup tried per market (platform_market_id == condition_id). Nothing else was tried.
- PK check (29 Dec, Gamma API, public): all 34 condition_ids in the manifest are exactly Gamma's `conditionId` for those markets (28 of 28 US, 6 of 6 Canada). So the ids are right; the lookup key is what failed. Canada GDP ids look padded (end in ...0000, ...0100, ...0200) but they are Gamma's real values.
- Open question this run answers: either ML stores the market under a different key (its own id, slug, or token id), or ML does not hold economics markets at all. PK memory (22 Dec): macro coverage of the archive is UNCONFIRMED.

## What to do (pk_ml_r1.py, or any accepted substitute)
1. Find each market by ML's own listing and title, NOT by Polymarket condition_id. In this order, writing every call and its exact result to errors.jsonl:
   a. `client.markets.list(...)` filtered by title or question text (for example "Core PCE", "PCE", "Canada GDP") and by close or resolve time 23 Dec 2026, paging through the free-key window; keep every hit whose title matches the Gamma question text for the 34 markets (Gamma slugs and questions are in the manifest columns event, event_title, outcome).
   b. If the SDK lists series or events: list them and match the four PCE events and the Canada GDP event by slug (`pce-mom-november-2026`, `pce-yoy-november-2026`, `core-pce-mom-november-2026`, `core-pce-yoy-november-2026`, `canada-gdp-october-2026-mom`).
   c. Also try the Polymarket CLOB token ids (Gamma `clobTokenIds`, YES token) and the Gamma numeric market id as lookup keys.
2. Match 34 markets to ML ids by outcome label (for example `<0.0%`, `0.0 to 0.1%`). Write a match table (condition_id, ML id, ML title, how matched).
3. If NONE of the 34 are found by any route: write `ML-COVERAGE.md` with the listing call, the number of markets ML returned for 17 to 23 Dec, the categories seen, and whether any macro/economics market (any release, any date in the free window, for example the 18 to 30 Dec Fed, jobless claims, GDP) exists in ML. That settles whether ML covers macro at all. Stop there; do not spend the 2M rows on other markets.
4. For each market found: pull book data from **R-30 min to R+30 min** (23 Dec **13:00:00Z to 14:00:00Z** for all 34 markets, release instant 13:30:00Z; Canada GDP is StatCan 08:30 ET = 13:30Z), in the same file format as the 19 Dec pull (line 1 type=base, then snapshot / delta / trade, exchange ms in t). This widens the earlier 13:20 to 14:00Z window. Row budget: 2M once; 34 markets x 60 min must fit; if it will not, keep R-10 to R+30 min first and say what was cut. Log rows used.
5. Capacity gate as T9410c (MemAvailable >= 3072 MB, SwapFree >= 2048 MB).
6. Commit to trading-test dialogue/from_agent/pkarbs/PK-MARKETLENS-20261223-R2/: MANIFEST.csv (every market with ML id, rows, sha256, status), the data files, errors.jsonl, match table, and `ML-COVERAGE.md` whether or not anything was found. Check the file count of the branch before and after the push (the 27 Dec incident cut a tree).

## Reply
IT-REPLY-PK-MARKETLENS-R2.md in dialogue/from_agent/pkarbs/ and pkarbs reviewer it/: found n of 34, rows pulled, window used, what was cut, commit hash. A "0 of 34" answer is acceptable only with ML-COVERAGE.md.

## Spec rule note
This is a data pull, not a test. No strategy result is claimed; finished-work items 1-3, 7 and 9 do not gate it. The pickoff scoring that uses the files (print-to-book, 100/500/1000 ms, recorded depth, fee 0.05 x p x (1-p), $200 a trade) is a separate plan to Nick.

Needs IT live session if order_watch.py gives NEEDS THREAD (no single runnable command, because the exact pk_ml_r1.py arguments are IT's). Owner: IT live session on Prime, started from this row. Due Tue 29 Dec 18:00Z; fallback none (window closes 30 Dec 13:30Z).
