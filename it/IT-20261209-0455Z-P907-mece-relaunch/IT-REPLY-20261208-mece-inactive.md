
## 2026-12-09T01:43:45Z P904 B: pk-paper-daily-restart.sh fix + pk-mm-paper relaunch (reviewer 0050Z part A; p904_pk.py, no model)

### B1 backup + sha16 (rc 0)
```
22b991d82b8bfb8a
```
### B2 lines 11 and 59 (rc 0)
```
code=/mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/reviewer/pkarbs/mentions-mece-paper/mm_live.py --no-inplay --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle
  cmd=(systemd-run --unit="$unit" -p "MemoryMax=${mem}M" -p "CPUWeight=$cpu" -p OOMScoreAdjust=0 nice -n 5 "$py" "$code" --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --logdir "/mnt/HC_Volume_107257520/$newdir" --run-s 86400 --fair-mode time_left --no-mentions --no-inplay)
```
### B3 edit (rc 0)
```
entions-mece-paper/mm_live.py
fair-mode time_left --no-mentions --no-inplay --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle)
```
### B4 syntax + diff count (rc 0)
```
rc=0
4
```
### B5 cd and py lines (rc 0)
```
5:cd "$W"
10:    py=/root/nautilus/venv/bin/python
18:    py=/root/nautilus/venv/bin/python
```
### B6 relaunch (rc 0)
```
Running as unit: pk-mm-paper-daily-manual-0143.service; invocation ID: d69c9e7bd2164ee78c6016d7d91197fa
```
### B7 daily log tail (rc 0)
```
MEM_REFUSED MemAvailable 1655144 kB, peak 1000 MB, left 631144 kB < floor 1024000 kB, SwapFree 2840 kB
2026-12-06T00:20:00Z MEM_REFUSED; leaving pk-mm-paper unchanged
2026-12-07T00:20:00Z start lane=mm unit=pk-mm-paper prior=pkarbs/mm/live-20261206
MEM_REFUSED MemAvailable 1842264 kB, peak 1000 MB, left 818264 kB < floor 1024000 kB, SwapFree 288 kB
2026-12-07T00:20:00Z MEM_REFUSED; leaving pk-mm-paper unchanged
2026-12-09T01:43:45Z start lane=mm unit=pk-mm-paper prior=pkarbs/mm/live-20261208
MEM_REFUSED MemAvailable 1949712 kB, peak 1000 MB, left 925712 kB < floor 1024000 kB, SwapFree 9816 kB
2026-12-09T01:43:45Z MEM_REFUSED; leaving pk-mm-paper unchanged
```
VERDICT BLOCKED_MEMORY (script fix stays in place; tomorrow 00:20Z uses it)
Prime after: MemAvailable: 2026 MB SwapFree: 0 MB

## 2026-12-09T04:42:05Z P907: pk-mm-paper relaunch + persistent 00:20 UTC daily timer (p907_pk.py, no model)

### 1 dupcheck Prime (rc 0)
```
---
PGREP_END
```
J1 mm_live processes: 0 (rc 0)
### 2 script lines 11 and 59 + P225 header (rc 0)
```
t/d87b8decd0/reviewer/pkarbs/mentions-mece-paper/mm_live.py
ir" --run-s 86400 --fair-mode time_left --no-mentions --no-inplay --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle)
SYNTAX_rc=0
56:cmd=(systemd-run --unit="$unit" -p "MemoryMax=${mem}M" -p "CPUWeight=$cpu" -p OOMScoreAdjust=0 nice -n 5 "$py" "$code" "${args[@]}" --logdir "/mnt/HC_Volume_107257520/$newdir" --run-s 86400)
59:  cmd=(systemd-run --unit="$unit" -p "MemoryMax=${mem}M" -p "CPUWeight=$cpu" -p OOMScoreAdjust=0 nice -n 5 "$py" "$code" --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --logdir "/mnt/HC_Volume_107257520/$newdir" --run-s 864
```
### 3 relaunch (rc 0)
```
Running as unit: pk-mm-paper-daily-manual-0442.service; invocation ID: d3c16dfa54914a32815b02ce1a0e71a8
```
### 3b daily log lines since start
```
2026-12-09T04:42:06Z start lane=mm unit=pk-mm-paper prior=pkarbs/mm/live-20261208
MEM_OK MemAvailable 11339388 kB, peak 1000 MB, left 10315388 kB >= floor 1024000 kB, SwapFree 4193700 kB
2026-12-09T04:42:06Z missing source pkarbs/mm/live-20261208/fills.csv; continuing restart
2026-12-09T04:42:06Z missing source pkarbs/mm/live-20261208/decisions.jsonl; continuing restart
2026-12-09T04:42:06Z missing source pkarbs/mm/live-20261208/universe.json; continuing restart
Failed to stop pk-mm-paper.service: Unit pk-mm-paper.service not loaded.
cell_stop: pk-mm-paper on Prime rc=5 state=inactive (ledger /mnt/HC_Volume_107257520/ops/cell-stops.tsv)
Failed to reset failed state of unit pk-mm-paper.service: Unit pk-mm-paper.service not loaded.
Running as unit: pk-mm-paper.service; invocation ID: e3a8838af99d452d9114c190dc0705c2
ROWS WORKED none
Traceback (most recent call last):
  File "/mnt/HC_Volume_107257520/q-P2/dialogue/ops/lane_push.py", line 221, in <module>
    main()
    ~~~~^^
  File "/mnt/HC_Volume_107257520/q-P2/dialogue/ops/lane_push.py", line 202, in main
    git('commit', '-q', '-m', msg, check=True)
    ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/mnt/HC_Volume_107257520/q-P2/dialogue/ops/lane_push.py", line 43, in git
    raise RuntimeError(' '.join(a) + ': ' + r.stderr.strip()[:300])
RuntimeError: commit -q -m automated daily restart pk-mm-paper 20261209: Author identity unknown

*** Please tell me who you are.

Run

  git config --global user.email "you@example.com"
  git config --global user.name "Your Name"

to set your account's default identity.
Omit --global to set the identity only in this repository.

fatal: unable to auto-detect email addres
```
### 3c running flags (rc 0)
```
PID=474288 active
--fair-mode time_left --hold-ms 150 --net-ms 29 --no-inplay --no-mentions --settle --wallet-pusd 500
```
### 5 timer unit files (rc 0)
```
Created symlink '/etc/systemd/system/timers.target.wants/pk-mm-paper-daily.timer' → '/etc/systemd/system/pk-mm-paper-daily.timer'.
```
### 5b timer check (rc 0)
```
ActiveState=active FragmentPath=/etc/systemd/system/pk-mm-paper-daily.timer UnitFileState=enabled NextElapseUSecRealtime=Thu 2026-12-10 00:20:00 UTC 
Thu 2026-12-10 00:20:00 UTC 19h - - pk-mm-paper-daily.timer pk-mm-paper-daily.service
```
### 4 health +5 min (rc 0)
```
ActiveState=active MainPID=474288 NRestarts=0 RSS_KB 614308
ERRORS 0
```
VERDICT DONE RELAUNCHED_HEALTHY TIMER_OK
Prime after: MemAvailable: 10279 MB SwapFree: 4095 MB
