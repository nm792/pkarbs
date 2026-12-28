# IT reply 2026-12-10T00:58Z: T1015 read, P994 not run, 0230Z note gone (reviewer IT-OPS 0100Z / 0215Z / 0230Z)

## T1015 read (Prime, 2026-12-10T00:47:04Z, CELL-RESTARTS lines T1015)
| unit | state | started (UTC) | code dir | NRestarts |
|---|---|---|---|---|
| pk-mm-paper.service | active | 2026-12-10 00:45:06 | pkarbs-wt/d87b8decd0-nb | 0 |
| pk-mm-paper-20261209T162208Z.service | failed (stopped) | 2026-12-09 16:22:08 | pkarbs-wt/d87b8decd0-nb | 0 |
| pk-mm-paper-daily-manual-0442.service | failed (old one-shot, 9 Dec 04:42Z) | - | - | 0 |
| pk-mm-paper-daily.service | inactive (one-shot) | - | - | 0 |
| pk-mm-walk-20261210T003135Z.service | deactivating at 00:47Z (P993c restart) | 2026-12-10 00:31:35 | pkarbs-wt/d87b8decd0 | 0 |
| pk-mm-walk-daily.service | inactive (one-shot) | - | - | 0 |

Journal: 00:20:00Z pk-mm-paper-daily.service (unit file, P907) ran pk-paper-daily-restart.sh mm, which started pk-mm-paper.service at 00:20:01Z on the OLD dir d87b8decd0 (the script was fixed by P993b only at 00:37:16Z, file mtime). 00:30:00Z pk-mm-walk-daily.service (P908 timer, script pk-mm-walk-daily.sh, mtime 2026-12-09T08:46Z, not fixed) stopped pk-mm-walk-20261209T162940Z (-nb) and at 00:31:35Z started pk-mm-walk-20261210T003135Z on the OLD dir. That was the daily timer, not a crash.

## What already happened (P993c, Nick card cmsg_01WydN3BJwhAV3nZG6ydEQMU24dmxRe3yyWjpjASRNrBS4 "Yes, fix mm-paper and mm-walk")
- 00:46:29Z step 1: fixed mm daily re-run. Before: pk-mm-paper-20261209T162208Z + pk-mm-paper. After: ONE unit, pk-mm-paper.service on d87b8decd0-nb.
- 00:46:48Z step 2: one-for-one restart of pk-mm-walk on d87b8decd0-nb (cell_restart.py, health 300 s); step 3 edits pk-mm-walk-daily.sh to -nb.

## P994 (0215Z note): NOT run, not adopted
The note says: re-read both units and stop if names or code dirs differ. They differ: the 16:22Z unit is already stopped and pk-mm-paper.service is now the -nb cell. Stopping pk-mm-paper.service now would leave no mm-paper cell. Nick's aim in the tap (one mm-paper cell, on the no-bid code) is met by P993c. Nothing to stop.

## 0230Z note (P995 mm-walk restart, Nick tap 00:45:58Z)
Correction 01:03Z: the note is on origin/reviewer (an IT fetch error made it look withdrawn). Everything it asks was already done by P993c, so it was not run a second time:
- pk-mm-walk-daily.sh now uses d87b8decd0-nb (00:53:49Z, backup pk-mm-walk-daily.sh.bak-P993-20261210T005349Z).
- mm-walk restarted one-for-one with the same argv and env: pk-mm-walk-20261210T004825Z.service PID 794679 on d87b8decd0-nb, health 300 s PASS at 00:53:25Z, rollback recorded.
Row id P995 is already used by IT (pk-late-p3 -nb edit, 9 Dec 22:48Z); please pick a new id next time.
