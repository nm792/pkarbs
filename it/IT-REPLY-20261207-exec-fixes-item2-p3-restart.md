LINE 1: P279 P3 RESTART DONE 2026-12-08T04:06:24Z: pk-late-p3 on d87b8decd0 + --resend-reject since Tue 2026-12-08 04:04:24 UTC, PID 68636, NRestarts 0, errors 0, RSS_KB 320184, logdir live-20261208 reused; old PID 4175458; dialogue/from_agent/pkarbs/IT-REPLY-20261207-exec-fixes-item2-p3-restart.md

# P279 item 2: pk-late-p3 restart NOW on d87b8decd0 + --resend-reject (no model, p279_p3.py now) 2026-12-08T04:02:49Z

Approval: reviewer IT-OPS-2026-12-08-0225Z item 1 and 0235Z AMEND (Nick 2026-12-07T05:43:35Z "Yes, both"; Nick 2026-12-08T02:28:58Z).

## before
PID 4175458
```
/root/nautilus/venv/bin/python
/mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py
--p3
--logdir
/mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261208
--run-s
86400
--wallet
500
--drop-series
btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m
--wallet-pusd
500
--settle
--hold-ms
150
--net-ms
29
```
journal tail (last 30 min):
```
2026-12-08T03:37:52+00:00 ubuntu-4gb-hel1-3 systemd[1]: pk-late-p3.service: Consumed 5.429s CPU time over 3min 30.170s wall clock time, 418.2M memory peak.
2026-12-08T03:37:57+00:00 ubuntu-4gb-hel1-3 systemd[1]: Started pk-late-p3.service - [systemd-run] /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-2
2026-12-08T03:37:59+00:00 ubuntu-4gb-hel1-3 nice[4175458]: {"events": 19, "per_series": {"btc-up-or-down-daily": 1, "eth-up-or-down-daily": 1, "xrp-up-or-down-daily": 1, "bnb-up-or-down-daily": 1, "hype-up-or-down-daily": 1, "spx-daily-up-or-down": 1, "spy-daily-up-or-down": 1, "aapl-daily-up-down":
```
logdir listing (newest first):
```
total 28
-rw-r--r-- 1 root root     0 2026-12-08T04:02:06Z decisions.jsonl
-rw-r--r-- 1 root root     3 2026-12-08T04:02:06Z fills.csv
drwxr-xr-x 2 root root  4096 2026-12-08T03:38:06Z nautilus
-rw-r--r-- 1 root root   682 2026-12-08T03:37:59Z slugs.json
-rw-r--r-- 1 root root 13687 2026-12-08T03:37:59Z universe.json
```
## restart
systemctl start pk-late-p3-daily.service: rc=0
error lines of the new PID: none
## after +2 min
```
ActiveState=active
ActiveEnterTimestamp=Tue 2026-12-08 04:04:24 UTC
MainPID=68636
NRestarts=0
/root/nautilus/venv/bin/python
/mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py
--p3
--logdir
/mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261208
--run-s
86400
--wallet
500
--drop-series
btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m
--wallet-pusd
500
--settle
--hold-ms
150
--net-ms
29
--resend-reject
Traceback/[ERROR]/killed lines in 3 min: 0; RSS_KB 320184
```
