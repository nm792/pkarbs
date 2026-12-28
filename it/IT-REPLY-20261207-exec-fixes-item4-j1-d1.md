
## 2026-12-08T09:42:43Z P279f J1 pk-late-wti-d1 daily timer (p279e_daily.py, no model)

J1 daily script and timers:
```
SYNTAX_OK
Created symlink '/etc/systemd/system/timers.target.wants/pk-late-wti-d1-daily.timer' → '/etc/systemd/system/pk-late-wti-d1-daily.timer'.
Wed 2026-12-09 00:20:00 UTC           14h Tue 2026-12-08 00:20:00 UTC       9h ago pk-late-paper-daily.timer      pk-late-paper-daily.service
Wed 2026-12-09 00:25:00 UTC           14h -                                      - pk-late-wti-d1-daily.timer     pk-late-wti-d1-daily.service
#!/bin/bash
# pk-late-wti-d1 (P279 item 4, J1 D1 variant) daily restart on J1 at 00:25 UTC (IT 2026-12-08T09:42:44Z, p279e_daily.py; Nick decide record cmsg_013Uyk4Z71q532SC6wKjVkyhA61eiibP2SAiKAXPBvRXjp 2026-12-07T05:35:25Z; reviewer IT-OPS-2026-12-07-0555Z item 4)
set -u
D=$(date -u +%Y%m%d); LOG=/opt/trading/logs/pkarbs/late/pk-late-wti-d1-$D
for x in $(systemctl list-units --no-legend --plain 'pk-late-wti-d1-*' 2>/dev/null | awk '$1 !~ /daily/ && ($3=="active"||$3=="activating"||$3=="failed"){print $1}'); do systemctl stop "$x" 2>/dev/null; systemctl reset-failed "$x" 2>/dev/null; done
sleep 5; mkdir -p "$LOG"
systemd-run -q --unit pk-late-wti-d1-$(date -u +%Y%m%dT%H%M%SZ) -p MemoryMax=1572864000 -p Restart=no -p Nice=5 --working-directory=/opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir "$LOG" --run-s 86400 --usd-trade 15 --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject --exact-time
echo "$(date -u +%FT%TZ) d1 daily restart rc=$? logdir $LOG" >> /opt/trading/logs/pkarbs/late/daily-restart-d1.log
```
read once: CELL 216596480 PID 1078160 NR 0 ERRS 0 SETTLE 1 FILES 11 MEMAVAIL 2353
P279f J1 pk-late-wti-d1 DAILY DONE: unit pk-late-wti-d1-20261208T053720Z.service; daily 00:25 UTC timer installed; CELL 216596480 PID 1078160 NR 0 ERRS 0 SETTLE 1 FILES 11 MEMAVAIL 2353 (no model, p279e_daily.py)
