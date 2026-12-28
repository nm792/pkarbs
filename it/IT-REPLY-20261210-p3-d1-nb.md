
## P1020 2026-12-10T03:59:07Z step 1: pk-late-p3-d1-daily.sh (p1020_d1.py)
a. /mnt/HC_Volume_107257520/ops/pk-late-p3-d1-daily.sh sha 39b0b79b719a9343
b. running unit pk-late-p3-d1-20261210T021135Z.service; script flags == unit flags: True
c/d. bash -n and diff -u:
```
bash -n rc=0
--- /mnt/HC_Volume_107257520/ops/pk-late-p3-d1-daily.sh.bak-P1020	2026-12-09 08:46:06.232668007 +0000
+++ /mnt/HC_Volume_107257520/ops/pk-late-p3-d1-daily.sh	2026-12-10 03:59:07.921124991 +0000
@@ -4,5 +4,5 @@
 D=$(date -u +%Y%m%d); LOG=/mnt/HC_Volume_107257520/pkarbs/late-p3/live-$D-d1
 for x in $(systemctl list-units --all --no-legend --plain 'pk-late-p3-d1-*' 2>/dev/null | awk '$1 !~ /daily/ && ($3=="active"||$3=="activating"||$3=="failed"){print $1}'); do systemctl stop "$x" 2>/dev/null; systemctl reset-failed "$x" 2>/dev/null; done
 sleep 5; mkdir -p "$LOG"
-systemd-run -q --unit pk-late-p3-d1-$(date -u +%Y%m%dT%H%M%SZ) -p MemoryMax=1572864000 -p CPUWeight=200 -p Restart=no /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir "$LOG" --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject --exact-time
+systemd-run -q --unit pk-late-p3-d1-$(date -u +%Y%m%dT%H%M%SZ) -p MemoryMax=1572864000 -p CPUWeight=200 -p Restart=no /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0-nb/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir "$LOG" --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject --exact-time
 echo "$(date -u +%FT%TZ) pk-late-p3-d1 daily restart rc=$? logdir $LOG" >> /mnt/HC_Volume_107257520/pkarbs/late-p3/daily-restart-d1.log
```
P1020 P1020 SCRIPT DONE 2026-12-10T03:59:07Z: pk-late-p3-d1-daily.sh -> d87b8decd0-nb, flags already had --resend-reject --exact-time; bash -n clean; rollback .bak-P1020

## P1020 step 2-3 (IT 2026-12-10T04:12Z): restart on d87b8decd0-nb
LINE: CELL RESTART DONE P1020 2026-12-10T04:06:25Z Prime pk-late-p3-d1-20261210T021135Z.service: now pk-late-p3-d1-20261210T040125Z.service PID 2238357 on /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0-nb/; env unchanged; health 300s PASS; rollback recorded (/mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/).
- Approval: Nick's own tap "Yes, restart d1 on -nb" 2026-12-10T03:42:37Z, card cmsg_013Uyk4Z71q532SC6wKjVkyh8mo6CfxSD9ViMStSs6W18s.
- cell_restart.py (dry run first): same argv and env as the running unit, with only the code path changed from d87b8decd0/ to d87b8decd0-nb/. --resend-reject and --exact-time were already in the argv (--require=--resend-reject checked). Health over 300 s: active the whole time, same PID, NRestarts 0, no Traceback. pk-late-p3 and every other unit were left alone.
- The daily script (step 1 above) already stops every pk-late-p3-d1-* unit, -2* names included, so the 02:10Z run on 11 Dec starts -nb.
- nobid_fix in the first log row: not read in this run. IT will check it if the PK side asks.
