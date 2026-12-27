# REPLY 2026-12-07 07:00Z: PK execution fixes X5/X6 + D1/D2 paper variants: restarts and new cells (PK Reviewer)
APPROVAL: Nick card cmsg_013Uyk4Z71q532SC6wKjVkyh2aB4i3Qg6adkiKgqDUwyuz, 7 Dec 05:35:25Z, "All: X1-X6 plus D1, D2 paper" (audit pkarbs reviewer 546f14d0c5 PK-EXEC-AUDIT-20261207.md). MECE --no-inplay: Nick card 7 Dec 00:47:59Z.
CODE: pkarbs reviewer d87b8decd0 (one SHA for everything below). PAPER ONLY. No keys. X1-X4 (exec-fast/pm_exec_fast.py) are live-path only: NOT wired, nothing to run.
Tests that must print PASS before any start (run from the d87b8decd0 worktree with PYTHONPATH=<wt>/reviewer/pkarbs/metric-pickoff-2026-11-26/paper):
late-leader-paper: test_ll_caps, test_ll_core, test_ll_d1_x5, test_ll_nautilus, test_ll_recorder, test_ll_replay, test_ll_wallet_settle.
mentions-mece-paper: test_mm_core, test_mm_flatten, test_mm_inplay, test_mm_nautilus, test_mm_timeleft ("9 checks PASS"), test_mm_walk, test_mm_walk_nautilus.
Every daily timer script that restarts a changed cell must carry the new SHA and flags too, or the next daily restart reverts it (2 Dec lesson).
Keep every existing flag exactly; add only what is listed. --carry-open and +2 min rollback as usual. Respect the memory gate: start in this order, one at a time, and stop at the first gate refusal (report it; retry next pass).

## 1. pk-mm-paper (Prime): REPLACES P275 (same approval + X6)
Current argv + `--no-inplay --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle`, code d87b8decd0, logdir mm/live-20261207-ni. Daily timer script: same.
Health +15 min: active, NRestarts 0, settle.jsonl present, decisions rows include "in-play, no buys" once a set starts.

## 2. pk-late-p3 (Prime): X5 at the next daily restart (8 Dec 02:00Z), not before
Daily timer script: code a22e3afddf -> d87b8decd0, add `--resend-reject`; every other flag unchanged (--p3 --wallet 500 --drop-series <10 x 15m> --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29).

## 3. J1 pk-late-paper (late WTI): P261k (approved 5 Dec 04:44:41Z) on d87b8decd0 + `--resend-reject`
i.e. `--usd-trade 15 --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject`, J1 daily script the same. d87b8decd0 contains 1724f088f3 (empty-universe fix).

## 4. NEW paper variant pk-late-wti-d1 (J1, beside item 3, nice 10)
Exactly item 3's argv + `--exact-time`, logdir late/live-<date>-j1-d1, trader_id must differ from the parent (add `--trader-id` is NOT available: run as is; separate unit and logdir are enough in paper). Own daily timer like the parent.

## 5. NEW paper variant pk-mm-walk (Prime, after item 1, only if the memory gate passes)
Exactly item 1's argv + `--depth-walk`, logdir mm/live-<date>-walk. Own daily timer.

## 6. NEW paper variant pk-late-p3-d1 (Prime, after item 5, only if the memory gate passes)
Exactly item 2's argv (new SHA, incl. --resend-reject) + `--exact-time`, logdir late-p3/live-<date>-d1. Own daily timer. This one loads ~1,950 tokens: if Prime memory cannot take it, report and hold; do not stop any other cell to make room.

Add each new logdir to pk_hourly_pnl.sh with its own label (MM-WALK, LATE-P3-D1, LATE-J1-D1), and settle ALL fills*.csv per logdir, not only fills.csv (request a73febc5dd).
Report: trading-test dialogue/from_agent/pkarbs/IT-REPLY-20261207-exec-fixes.md (argv per unit, start UTC, PIDs, test lines, +15 min health).
