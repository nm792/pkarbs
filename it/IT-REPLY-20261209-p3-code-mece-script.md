# IT reply 2026-12-09 14:40Z: T1000 (reviewer IT-OPS-2026-12-09-1425Z, PK P3 code + MECE daily script)

Reads: T1000 (RUNLOG 2026-12-09T14:21:21Z) and T1000b follow-up (14:31:17Z, full lines). Nothing was edited, stopped or started.

## Item 3, MECE daily script: ALREADY FIXED, no action
- /mnt/HC_Volume_107257520/ops/pk-paper-daily-restart.sh (3892 B, 9 Dec 01:43): `bash -n` = SYNTAX_OK. The "line 11 --no-inplay" failure was the 9 Dec 00:20Z run, before P904 B fixed the script at 01:45Z.
- Dry run (line 59, mm lane): `... mm_live.py --state .../mentions/daily/state --logdir .../$newdir --run-s 86400 --fair-mode time_left --no-mentions --no-inplay --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle`
- Running pk-mm-paper (PID 474288, d87b8decd0, relaunched through this script by P907 04:42Z): same flags, same order. pk-mm-paper-daily.timer next 2026-12-10T00:20Z.
- Side note: the tail of pk-paper-daily.log shows `fatal: unable to auto-detect email address` from the lane_push.py report commit. The restart itself is not affected; only the automated report commit fails. No fix made (not asked).

## Items 1-2, pk-late-p3 code: NOT CHANGED, difference reported
- Running pk-late-p3 (PID 219065, since 04:00:54Z): a22e3afddf ll_live.py --p3 ... --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29, no --resend-reject.
- pk-late-p3-daily.sh line 8 (timer 2026-12-10T02:00Z): the same a22e3afddf argv.
- Why IT stopped: on 9 Dec 01:29Z P904 A restored this script FROM d87b8decd0 TO a22e3afddf on reviewer IT-OPS 0325Z item 1a, because the d87b8decd0 build was failing. The 1425Z note asks to go back to d87b8decd0 + --resend-reject. The two reviewer instructions conflict, so IT follows 1425Z "on any difference: stop and report". Asked the reviewer in dialogue/from_agent/it/IT-TO-REVIEWER-20261209-1440Z-T1000-p3-code.md. When the reviewer confirms d87b8decd0 is fixed for P3, IT edits the script (diff in the report) before the 10 Dec 02:00Z run.

## P995 2026-12-09T22:48:08Z (reviewer IT-OPS-2026-12-09-2250Z): pk-late-p3-daily.sh -> d87b8decd0-nb + --resend-reject
### 0. -nb tree
```
-rw-rw-r-- 1 root root 13907 Dec  7 05:41 /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0-nb/reviewer/pkarbs/late-leader-paper/ll_live.py
64e9c133cc168190
1
```
### 1. flags
- running argv flags after --logdir: `--run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29`
- script line 8 flags after --logdir: `--run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29`
### 2-3. backup, edit, bash -n, diff, dry run (echo only, nothing started)
- backup `/mnt/HC_Volume_107257520/ops/pk-late-p3-daily.sh.bak-P995`
```
BASH_N_RC=0
--- /mnt/HC_Volume_107257520/ops/pk-late-p3-daily.sh.bak-P995	2026-12-09 22:48:08.834626722 +0000
+++ /mnt/HC_Volume_107257520/ops/pk-late-p3-daily.sh	2026-12-09 22:48:08.836581290 +0000
@@ -5,5 +5,5 @@
 D=$(date -u +%Y%m%d); LOG=/mnt/HC_Volume_107257520/pkarbs/late-p3/live-$D
 systemctl stop pk-late-p3 2>/dev/null; sleep 5; systemctl reset-failed pk-late-p3 2>/dev/null
 mkdir -p "$LOG"
-systemd-run -q --unit pk-late-p3 -p MemoryMax=1572864000 -p CPUWeight=50 -p Nice=0 -p Restart=no /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir "$LOG" --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29
+systemd-run -q --unit pk-late-p3 -p MemoryMax=1572864000 -p CPUWeight=50 -p Nice=0 -p Restart=no /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0-nb/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir "$LOG" --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject
 echo "$(date -u +%FT%TZ) daily restart rc=$? logdir $LOG active=$(systemctl is-active pk-late-p3)" >> /mnt/HC_Volume_107257520/pkarbs/late-p3/daily-restart-p3.log
DRY-RUN argv: /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0-nb/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261210 --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject
```
### 4. rollback timer (02:03Z)
```
rc=0
Thu 2026-12-10 02:03:00 UTC 3h 14min - - it-p995-p3-rollback.timer it-p995-p3-rollback.service
Thu 2026-12-10 02:00:00 UTC 3h 11min - - pk-late-p3-daily.timer pk-late-p3-daily.service
```
**DONE: pk-late-p3-daily.sh line 8 now runs /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0-nb/ with --resend-reject (other flags unchanged); bash -n OK; nothing restarted; 02:00Z timer applies it; rollback check 02:03Z (it-p995-p3-rollback)**
