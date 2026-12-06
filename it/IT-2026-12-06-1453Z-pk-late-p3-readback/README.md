LINE 1: P272r PK-LATE-P3 READBACK 2026-12-06T14:53:03Z: PASS (flags 4/4, active, sha a22e3afddf); dialogue/from_agent/pkarbs/IT-20261206-1430Z-pk-late-p3-readback.md

# P272r pk-late-p3 readback (read only, no model, notes_0815 pk3) 2026-12-06T14:53:03Z

Reviewer IT-OPS-2026-12-06-1425Z / 1430Z. Nothing changed or restarted.

## 1. systemctl show pk-late-p3
```
ActiveState=active
SubState=running
ActiveEnterTimestamp=Sun 2026-12-06 02:01:35 UTC
MainPID=2344921
NRestarts=0
ExecStart={ path=/usr/bin/nice ; argv[]=/usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261206 --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 ; ignore_errors=no ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }
WorkingDirectory=
```
## 2. /proc/<MainPID>/cmdline
```
/root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261206 --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29
```
cwd: /
code sha from paths: ['a22e3afddf']; git HEAD at cwd: -

## 3. logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261206
```
total 28
-rw-r--r-- 1 root root 1031 2026-12-06T14:52:46Z decisions.jsonl
-rw-r--r-- 1 root root    3 2026-12-06T14:52:46Z fills.csv
-rw-r--r-- 1 root root    0 2026-12-06T14:00:00Z books-2026120614.jsonl.gz
-rw-r--r-- 1 root root 6875 2026-12-06T14:00:00Z books-2026120613.jsonl.gz
-rw-r--r-- 1 root root    0 2026-12-06T02:01:44Z settle.jsonl
drwxr-xr-x 2 root root 4096 2026-12-06T02:01:44Z nautilus
-rw-r--r-- 1 root root  141 2026-12-06T02:01:37Z slugs.json
-rw-r--r-- 1 root root 3564 2026-12-06T02:01:37Z universe.json
```
## 02:00Z timer / journal
```
Mon 2026-12-07 02:00:00 UTC            11h Sun 2026-12-06 02:00:00 UTC      12h ago pk-late-p3-daily.timer                 pk-late-p3-daily.service
2026-12-06T02:00:00+00:00 [HOST] systemd[1]: Starting pk-late-p3-daily.service - pk-late-p3 daily restart on Prime (IT P251)...
2026-12-06T02:00:00+00:00 [HOST] systemd[1]: Stopping pk-late-p3.service - [systemd-run] /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261205-par --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29...
2026-12-06T02:01:30+00:00 [HOST] systemd[1]: pk-late-p3.service: State 'stop-sigterm' timed out. Killing.
2026-12-06T02:01:30+00:00 [HOST] systemd[1]: pk-late-p3.service: Killing process 3751230 (python) with signal SIGKILL.
2026-12-06T02:01:30+00:00 [HOST] systemd[1]: pk-late-p3.service: Main process exited, code=killed, status=9/KILL
2026-12-06T02:01:30+00:00 [HOST] systemd[1]: pk-late-p3.service: Failed with result 'timeout'.
2026-12-06T02:01:30+00:00 [HOST] systemd[1]: Stopped pk-late-p3.service - [systemd-run] /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261205-par --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29.
2026-12-06T02:01:30+00:00 [HOST] systemd[1]: pk-late-p3.service: Consumed 12min 20.210s CPU time over 14h 45min 46.076s wall clock time, 267.2M memory peak, 158.1M memory swap peak.
2026-12-06T02:01:35+00:00 [HOST] systemd[1]: Started pk-late-p3.service - [systemd-run] /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261206 --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29.
2026-12-06T02:01:35+00:00 [HOST] systemd[1]: pk-late-p3-daily.service: Deactivated successfully.
2026-12-06T02:01:35+00:00 [HOST] systemd[1]: Finished pk-late-p3-daily.service - pk-late-p3 daily restart on Prime (IT P251).
```

Flags (PASS needs all four): --wallet-pusd 500 yes, --settle yes, --hold-ms 150 yes, --net-ms 29 yes
