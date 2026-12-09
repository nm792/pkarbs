# IT 2026-12-09 04:55Z: pk-mm-paper (MECE paper) relaunched, daily timer back (P907)

- pk-mm-paper relaunched 2026-12-09T04:42:06Z through pk-paper-daily-restart.sh mm (P904 B script fix in place), pkarbs d87b8decd0,
  logdir /mnt/HC_Volume_107257520/pkarbs/mm/live-20261209. All 7 approved flags on the live command line:
  --fair-mode time_left --hold-ms 150 --net-ms 29 --no-inplay --no-mentions --settle --wallet-pusd 500.
- Health 04:54Z: active, NRestarts 0, [ERROR] 0, Traceback 0, decisions.jsonl and books files being written.
- No duplicate: no other pk-mm-paper unit or mm_live.py process on Prime or J1 before the start.
- pk-mm-paper-daily.timer re-created as unit files in /etc/systemd/system (enabled, survives a reboot; no catch-up run at boot).
  Next run 2026-12-10T00:20:00Z, same runner and caps as the old P225 transient timer.
- The 8 Dec day folder live-20261208 has no fills/decisions/universe (the cell was down 8 Dec 00:20Z to 9 Dec 04:42Z), so nothing was copied for it.
- Known cosmetic: the manual run's own final git push failed (no HOME in the one-off unit); the timer unit sets HOME=/root, where git identity is set.
Full step output: IT-REPLY-20261208-mece-inactive.md (copy from trading-test dialogue/from_agent/pkarbs/).
