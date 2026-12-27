# PK: where tests and replays differ from the live code path (5 Dec 05:05Z)

Nick 04:15-04:17Z: "what does paper trade mean?". For every PK cell and every replay: each place the history test or replay differs from the code the live paper node runs, file:line (pkarbs `reviewer` unless named), and the fix. Live paper = Nautilus TradingNode, Polymarket live data, sandbox exchange with 250 ms insert latency and PolymarketFeeModel (`metric-pickoff-2026-11-26/paper/pickoff_live.py:17,54-89`).

## 1. Late WTI (J1) and pk-late-p3 (Prime): live = `late-leader-paper/ll_live.py` -> `ll_strategy.py` -> `ll_core.py`

**Live decisions vs the rule: consistent.** All 1,220 logged live decisions (Prime 2 Dec, J1 4 Dec $200 and $15, P3 3-4 Dec) were re-run through `ll_core.decide` using the bid and ask the node logged. 1,213 match exactly. The other 7 differ only on "depth under 5 shares", because the log stores bid/ask but not the depth levels (`ll_strategy.py:95`).

**The history tests used a different rule.** This applies to I-58, I-62 and the P3 "15m -2.68c / daily +5.36c" history figures (`late-leader-paper/lw_hist.py`):
| # | History test | Live code |
|---|---|---|
| H1 | leader = higher LAST TRADE price (`lw_hist.py:3-8,16-18`) | leader = higher own best BID among two-sided books (`ll_core.py:12-15`) |
| H2 | ask assumed = trade price + 1c (`lw_hist.py:20`) | own best ASK from the book (`ll_strategy.py:78-79`) |
| H3 | no spread filter | skip if ask > bid + 4c (`ll_core.py:26`) |
| H4 | no depth, flat per-share P&L | shares = min($/ask, 50% of depth within ask+2c), min 5 (`ll_core.py:28-32`) |
| H5 | no caps | $ per trade, $2,000/day incl. pending, $500 wallet (`ll_strategy.py:96-102`, `ll_live.py:89-90`) |
| H6 | no latency, no fill model | 250 ms insert, Nautilus matching with liquidity consumption (`pickoff_live.py:83,87`) |
Verdict: lw_hist results describe a different rule, so they are withdrawn as evidence for or against the live cell. Only paper fills count (the go-live exact tests already use only those).

**I-64 $15-cap replay** (`lw_build.py:9-24`) re-sized the live fills at the same average price. A smaller order fills at the same or a better price, so the error runs against us, but the replay is still not the live code. The live $15 run since 4 Dec 14:46Z replaces it.

**Live paper vs real trading** (remaining differences, applying to every PK node):
- P1. No network latency on top of the 250 ms hold. M63 says 29 ms (`pickoff_live.py:17,83`).
- P2. trade_execution=False (`ll_live.py:116`): other traders' fills during the 250 ms are seen only through book updates.
- P3. The sandbox wallet is 100,000 (`pickoff_live.py:18`). The $500 wallet is enforced in the strategy (`ll_strategy.py:101`).
- P4. Settlement: `paper-score/settle.py` reads the gamma outcome. It is the same for paper and replay.

**Fix: a parity test.** New file `late-leader-paper/ll_replay.py` replays the live node's OWN recorded books (`ll_live.py:55-73` Recorder, top 5 levels) through the UNCHANGED LateLeaderStrategy in a Nautilus BacktestEngine with the live settings and caps. It then compares every (market, arm) decision and fill with the live decisions.jsonl and fills.csv. Planted test `test_ll_replay.py`: PASS (5 checks; it catches a planted decision mismatch and a planted fill mismatch). It runs on the J1 and P3 books as soon as IT's copy lands (trading-test reviewer cb01a4f044). Until it passes, no new late-type cell starts. Known limit: the recorder keeps 5 levels, so replay depth can only be lower than live.

## 2. MECE: live = `mentions-mece-paper/mm_core.py:69-79` via `mm_strategy.py:115`
The settled MECE P&L (-$108.27; 4 Dec +$46.68) comes from the live node's fills, so it stands. The screen that motivated MECE, `it/mece_score.py`, differs from live:
| # | Screen | Live |
|---|---|---|
| M1 | one fee 0.05 for every leg (`it/mece_score.py:15`) | each market's own fee rate (`mm_core.py:75`) |
| M2 | walks depth across levels (`it/mece_score.py:50-57,90`) | equal shares = min TOP-of-book size across legs (`mm_core.py:79`) |
| M3 | no latency; fires on every snapshot | 250 ms; one fire per set per 60 s (`mm_core.py:18`) |
| M4 | sports 3-way sets from the P133 recorder only (`it/mece_score.py:4`) | every open neg-risk event with 3+ legs (`mm_live.py:52-70`) |
`paper-score/mece_rescore.py` re-scores live fills (no substitution). Fix: the same parity harness for mm_strategy on the node's recorded books (`mm_live.py:87` Recorder). Not built yet; next after the late test.

## 3. Mentions (OFF): live `it/mentions_pm_ws_paper.py`, fair value `it/mentions_pm_daily_scorer.py` (q_for). The cell is off by card, so the audit is held. Same parity harness needed before any restart.

## 4. Macro / announcement pickoff: replay = `paper/capture_replay.py`, live = `paper/pickoff_live.py`
- Same decision code: the replay runs the live PickoffStrategy class (`capture_replay.py:83,124`), with the same 250 ms insert and fee model (`capture_replay.py:87-89`).
- X1. **Release number substituted**: the replay injects the TRUE number at R+L (`capture_replay.py:120-125`). Live gets it from a polled source module (`pickoff_live.py:118-133`). There is **no working BLS source**: bls.gov returned 403 to our proxy and the parsers are untested (`release_sources.py:2,8-9`). So the replay measures a source we do not have.
- X2. Books are the recorder's top 3 levels (`capture_replay.py:4-5`); live sees full depth. This understates depth, so the error runs against us.
- X3. Coverage bug in shared code: "≤3.8%" is not parsed (`pickoff_core.py:67` handles "<=" but not "≤"), so the ≤3.8% market is skipped in live and in replay alike.

**Jobs report 4 Dec 13:30Z, Nautilus replay** (P245 capture, 16 markets, 35,162 book rows; unemployment 4.0%, payrolls <25k, from gamma resolutions):
| L after release | fills | won | cost | P&L |
|---|---|---|---|---|
| 0.5 s | 9 | 9 | $600.79 | +$108.44 |
| 1 s | 9 | 9 | $716.93 | +$108.27 |
| 2 s | 8 | 8 | $595.29 | +$77.68 |
| 5 s | 0 | - | - | $0 |
This is one release, so every decision rests on one number: there is one draw, and a p-value is not meaningful. It matches PCE (+$91.62 at L ≤ 2 s). The edge exists only if the number reaches us within about 2-5 s, and we have no source that does.

## 5. Earnings beat (screen only, no live code)
The original screen chose its entry using the outcome (J). The outcome-free re-run is in EARNINGS-BEAT-REWORK-20261205.md. There is no own-ask replay yet: IT's P121 copy matched 0 rows because of the wrong field name, and a re-filter is requested (cb01a4f044).

## 6. Recorders behind parked items (data, not cells)
- P137 perp catch-up: the cron has SKIPPED every weekday since 25 Nov because load was 11-13 against a 3.2 gate (cron.log), so only 24 Nov exists.
- Goalserve: goalserve-capture-locked has been inactive, with no files since 26 Nov.
- P138 weekend perps: 30 Nov 00:00-15:00Z only; scoring next.
