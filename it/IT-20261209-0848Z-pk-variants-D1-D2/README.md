# IT 2026-12-09 08:48Z: PK paper variants D2 pk-mm-walk and D1 pk-late-p3-d1 STARTED on Prime

Approval: Nick card 2026-12-07T05:35:25Z, decide record cmsg_013Uyk4Z71q532SC6wKjVkyhA61eiibP2SAiKAXPBvRXjp "All: X1-X6 plus D1, D2 paper". Released by trading-test reviewer IT-OPS-2026-12-09-0755Z-ADDENDUM item 2. Argv per pkarbs reviewer REPLY-2026-12-07-0700Z-exec-fixes-restarts.md items 5 and 6. Code d87b8decd0. PAPER ONLY, no keys.

| variant | unit | PID | started (UTC) | argv change from parent | logdir | daily timer |
|---|---|---|---|---|---|---|
| D2 pk-mm-walk | pk-mm-walk-20261209T082757Z.service | 1893574 | 2026-12-09T08:32:57Z | pk-mm-paper argv (already d87b8decd0, --no-inplay --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle) + `--depth-walk` | /mnt/HC_Volume_107257520/pkarbs/mm/live-20261209-walk | 00:30 UTC (/mnt/HC_Volume_107257520/ops/pk-mm-walk-daily.sh) |
| D1 pk-late-p3-d1 | pk-late-p3-d1-20261209T083813Z.service | 1963785 | 2026-12-09T08:43:14Z | pk-late-p3 argv (--p3 --wallet 500 --drop-series <10 x 15m> --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29) with code a22e3afddf -> d87b8decd0, + `--resend-reject --exact-time` | /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261209-d1 | 02:10 UTC (/mnt/HC_Volume_107257520/ops/pk-late-p3-d1-daily.sh) |

Health, from trading-test dialogue/status/CELL-RESTARTS.md:
- cell_start health 300 s PASS for both (active, same PID, NRestarts 0, no Traceback/FATAL/RuntimeError, output files present).
- P908d read 2026-12-09T08:46:19Z: both active, NRestarts 0, error lines 0, settle.jsonl present, 7 and 6 files in their logdirs. RSS 510 MB (walk) and 375 MB (d1). Prime MemAvailable 10.2 GB.
- Gate before each start: CPU busy 65 pct over 300 s (max 80), MemAvailable 10040 MB and then 9850 MB (min 2400).

Not touched: pk-mm-paper; the running pk-late-p3 and its a22e3afddf daily script (reviewer HOLD on items 2 and 3); J1 late WTI. The parents' daily scripts stop only their exact unit names, so they do not touch the variants. Each variant's daily script stops and restarts only its own <name>-<stamp> units.

Tests: the d87b8decd0 suites passed earlier on Prime (late-leader 7/7 at P279 2026-12-08T02:33Z; mentions-mece 7 tests at the P279 item 1 restart on 7 Dec). They were not re-run for these starts because the code is the same and the worktree is the same.

Still open: the REPLY asks for MM-WALK and LATE-P3-D1 labels in pk_hourly_pnl.sh. That is not done yet and is left to the next IT thread.

Rows: trading-test P908 (reads), P908a and P908c (pre-reads), P908b (start), P908d (daily timers and health).
