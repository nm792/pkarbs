
## 2026-12-09T08:46:04Z P908d Prime PK variant daily timers (p908_daily.py, no model)

pk-mm-walk daily script and timer:
```
SYNTAX_OK
Created symlink '/etc/systemd/system/timers.target.wants/pk-mm-walk-daily.timer' → '/etc/systemd/system/pk-mm-walk-daily.timer'.
Thu 2026-12-10 00:30:00 UTC            15h -                                      - pk-mm-walk-daily.timer                 pk-mm-walk-daily.service
#!/bin/bash
# pk-mm-walk PK paper variant daily restart on Prime at 00:30 UTC (IT 2026-12-09T08:46:04Z, p908_daily.py; Nick decide record cmsg_013Uyk4Z71q532SC6wKjVkyhA61eiibP2SAiKAXPBvRXjp 2026-12-07T05:35:25Z; reviewer IT-OPS-2026-12-09-0755Z-ADDENDUM item 2)
set -u
D=$(date -u +%Y%m%d); LOG=/mnt/HC_Volume_107257520/pkarbs/mm/live-$D-walk
for x in $(systemctl list-units --all --no-legend --plain 'pk-mm-walk-*' 2>/dev/null | awk '$1 !~ /daily/ && ($3=="active"||$3=="activating"||$3=="failed"){print $1}'); do systemctl stop "$x" 2>/dev/null; systemctl reset-failed "$x" 2>/dev/null; done
sleep 5; mkdir -p "$LOG"
systemd-run -q --unit pk-mm-walk-$(date -u +%Y%m%dT%H%M%SZ) -p MemoryMax=1572864000 -p CPUWeight=200 -p Restart=no /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/reviewer/pkarbs/mentions-mece-paper/mm_live.py --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --logdir "$LOG" --run-s 86400 --fair-mode time_left --no-mentions --no-inplay --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle --depth-walk
echo "$(date -u +%FT%TZ) pk-mm-walk daily restart rc=$? logdir $LOG" >> /mnt/HC_Volume_107257520/pkarbs/mm/daily-restart-walk.log
```
P908d Prime pk-mm-walk DAILY DONE: unit pk-mm-walk-20261209T082757Z.service; daily 00:30 UTC timer installed (no model, p908_daily.py)
pk-late-p3-d1 daily script and timer:
```
SYNTAX_OK
Created symlink '/etc/systemd/system/timers.target.wants/pk-late-p3-d1-daily.timer' → '/etc/systemd/system/pk-late-p3-d1-daily.timer'.
Thu 2026-12-10 02:10:00 UTC            17h -                                      - pk-late-p3-d1-daily.timer              pk-late-p3-d1-daily.service
#!/bin/bash
# pk-late-p3-d1 PK paper variant daily restart on Prime at 02:10 UTC (IT 2026-12-09T08:46:06Z, p908_daily.py; Nick decide record cmsg_013Uyk4Z71q532SC6wKjVkyhA61eiibP2SAiKAXPBvRXjp 2026-12-07T05:35:25Z; reviewer IT-OPS-2026-12-09-0755Z-ADDENDUM item 2)
set -u
D=$(date -u +%Y%m%d); LOG=/mnt/HC_Volume_107257520/pkarbs/late-p3/live-$D-d1
for x in $(systemctl list-units --all --no-legend --plain 'pk-late-p3-d1-*' 2>/dev/null | awk '$1 !~ /daily/ && ($3=="active"||$3=="activating"||$3=="failed"){print $1}'); do systemctl stop "$x" 2>/dev/null; systemctl reset-failed "$x" 2>/dev/null; done
sleep 5; mkdir -p "$LOG"
systemd-run -q --unit pk-late-p3-d1-$(date -u +%Y%m%dT%H%M%SZ) -p MemoryMax=1572864000 -p CPUWeight=200 -p Restart=no /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir "$LOG" --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject --exact-time
echo "$(date -u +%FT%TZ) pk-late-p3-d1 daily restart rc=$? logdir $LOG" >> /mnt/HC_Volume_107257520/pkarbs/late-p3/daily-restart-d1.log
```
P908d Prime pk-late-p3-d1 DAILY DONE: unit pk-late-p3-d1-20261209T083813Z.service; daily 02:10 UTC timer installed (no model, p908_daily.py)
