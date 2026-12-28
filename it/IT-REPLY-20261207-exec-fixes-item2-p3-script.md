LINE 1: P279 P3 SCRIPT DONE 2026-12-08T02:33:31Z: /mnt/HC_Volume_107257520/ops/pk-late-p3-daily.sh now runs d87b8decd0 with --resend-reject (old code a22e3afddf); 7/7 tests PASS; running pk-late-p3 untouched; takes effect at the next timer run 2026-12-09T02:00Z; backup .bak-p279

# P279 item 2: pk-late-p3 daily script -> d87b8decd0 + --resend-reject (no model, p279_p3.py script) 2026-12-08T02:33:10Z

Approval: reviewer IT-OPS-2026-12-07-0545Z RELEASE item 2 (Nick card 2026-12-07T05:43:35Z). Running pk-late-p3 is NOT restarted.

## current ll_live.py line (setenv values removed)
```
systemd-run -q --unit pk-late-p3 -p MemoryMax=1572864000 -p CPUWeight=50 -p Nice=0 -p Restart=no /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py --p3 --logdir "$LOG" --run-s 86400 --wallet 500 --drop-series btc-up-or-down-15m,eth-up-or-down-15m,sol-up-or-down-15m,xrp-up-or-down-15m,doge-up-or-down-15m,bnb-up-or-down-15m,hype-up-or-down-15m,gold-up-or-down-15m,silver-up-or-down-15m,natgas-up-or-down-15m --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29
```
## tests (d87b8decd0 worktree, PYTHONPATH metric-pickoff paper)
```
test_ll_caps.py: rc 0 |                    Memory peak: 435.3M (swap: 0B)
test_ll_core.py: rc 0 |                    Memory peak: 6.9M (swap: 0B)
test_ll_d1_x5.py: rc 0 |                    Memory peak: 180.2M (swap: 0B)
test_ll_nautilus.py: rc 0 |                    Memory peak: 183.4M (swap: 0B)
test_ll_recorder.py: rc 0 |                    Memory peak: 13.5M (swap: 0B)
test_ll_replay.py: rc 0 |                    Memory peak: 184.5M (swap: 0B)
test_ll_wallet_settle.py: rc 0 |                    Memory peak: 206.8M (swap: 0B)
```
## after
Word diff: removed ['/mnt/HC_Volume_107257520/pkarbs-wt/a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py']; added ['/mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py', '--resend-reject']. Backup /mnt/HC_Volume_107257520/ops/pk-late-p3-daily.sh.bak-p279.
```
SYNTAX_OK
1
1
Wed 2026-12-09 02:00:00 UTC
ActiveEnterTimestamp=Tue 2026-12-08 02:01:35 UTC
MainPID=3846145
```
