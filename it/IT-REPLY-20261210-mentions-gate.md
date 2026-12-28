LINE 1: P1021 MENTIONS HEALTH OK 2026-12-10T04:41:25Z: active 2464636 0  | universe events 2 tokens ? | books_files 1 bytes 0 | decisions 26 blocked_event_gate 0 | fills_rows 1 | journal_ERROR 0 Traceback 0

# P1021 mentions event-gate paper cell (pkarbs it/00-URGENT-MENTIONS-event-gate-paper-cell-2026-12-10.md, Nick tap "Yes, redeploy" 2026-12-10T03:42:52Z), mm_gate_start.py

## 0. style from pk-mm-paper.service: prefix /usr/bin/nice -n 5 /root/nautilus/venv/bin/python; MemoryMax 1572864000, CPUWeight 200, Nice 0, WorkingDirectory , Environment keys ; new logdir /mnt/HC_Volume_107257520/pkarbs/mm/live-mentions-gate-20261210
## 1a. fetch + worktree
```
HAVE_SHA
WT_NEW 2e8e878bb0fca2de2cc1ac71e5f79f2751487cb6
```
## 1b. tests
```
== test_mm_event_time.py
test_mm_event_time: PASS 89 -> 28
EXIT test_mm_event_time.py 0
== test_mm_core.py
PASS (13 checks)
EXIT test_mm_core.py 0
== test_mm_timeleft.py
test_mm_timeleft: 9 checks PASS
EXIT test_mm_timeleft.py 0
```
P1021 MENTIONS TESTS OK 2026-12-10T04:24:51Z: worktree /mnt/HC_Volume_107257520/pkarbs-wt/2e8e878bb0 at 2e8e878bb0; test_mm_event_time PASS 89 -> 28, core and timeleft exit 0
mem_gate: MEM_OK MemAvailable 9210808 kB, peak 700 MB, left 8494008 kB >= floor 1024000 kB, SwapFree 616 kB
## 2. start: systemd-run -q --unit pk-mm-mentions-gate -p Restart=no --working-directory=/mnt/HC_Volume_107257520/pkarbs-wt/2e8e878bb0/reviewer/pkarbs/mentions-mece-paper -p MemoryMax=1572864000 -p CPUWeight=200 -p Nice=0 /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/2e8e878bb0/reviewer/pkarbs/mentions-mece-paper/mm_live.py --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --logdir /mnt/HC_Volume_107257520/pkarbs/mm/live-mentions-gate-20261210 --run-s 86400 --no-mece --event-gate --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle
```
active
```
P1021 MENTIONS STARTED 2026-12-10T04:25:06Z: pk-mm-mentions-gate on 2e8e878bb0 with --event-gate (no --no-mentions), logdir /mnt/HC_Volume_107257520/pkarbs/mm/live-mentions-gate-20261210; health read in 16 min
## +1 min
```
active 2464636 0 
universe events 2 tokens ?
books_files 1 bytes 0
decisions 26 blocked_event_gate 0
fills_rows 1
journal_ERROR 0 Traceback 0
total 40
drwxr-xr-x  3 root root  4096 2026-12-10T04:26:05Z .
drwxr-xr-x 12 root root  4096 2026-12-10T04:25:01Z ..
-rw-r--r--  1 root root     0 2026-12-10T04:25:10Z books-2026121004.jsonl.gz
-rw-r--r--  1 root root  2821 2026-12-10T04:26:05Z decisions.jsonl
-rw-r--r--  1 root root     3 2026-12-10T04:26:05Z fills.csv
-rw-r--r--  1 root root  3173 2026-12-10T04:25:05Z holds.json
drwxr-xr-x  2 root root  4096 2026-12-10T04:25:05Z nautilus
-rw-r--r--  1 root root     0 2026-12-10T04:25:05Z settle.jsonl
-rw-r--r--  1 root root   116 2026-12-10T04:25:01Z slugs.json
-rw-r--r--  1 root root 11056 2026-12-10T04:25:01Z universe.json
```
## 4. health +16 min
```
active 2464636 0 
universe events 2 tokens ?
books_files 1 bytes 0
decisions 26 blocked_event_gate 0
fills_rows 1
journal_ERROR 0 Traceback 0
total 40
drwxr-xr-x  3 root root  4096 2026-12-10T04:26:05Z .
drwxr-xr-x 12 root root  4096 2026-12-10T04:25:01Z ..
-rw-r--r--  1 root root     0 2026-12-10T04:25:10Z books-2026121004.jsonl.gz
-rw-r--r--  1 root root  2821 2026-12-10T04:41:05Z decisions.jsonl
-rw-r--r--  1 root root     3 2026-12-10T04:41:05Z fills.csv
-rw-r--r--  1 root root  3173 2026-12-10T04:25:05Z holds.json
drwxr-xr-x  2 root root  4096 2026-12-10T04:25:05Z nautilus
-rw-r--r--  1 root root     0 2026-12-10T04:25:05Z settle.jsonl
-rw-r--r--  1 root root   116 2026-12-10T04:25:01Z slugs.json
-rw-r--r--  1 root root 11056 2026-12-10T04:25:01Z universe.json
```
P1021 MENTIONS HEALTH OK 2026-12-10T04:41:25Z: active 2464636 0  | universe events 2 tokens ? | books_files 1 bytes 0 | decisions 26 blocked_event_gate 0 | fills_rows 1 | journal_ERROR 0 Traceback 0

## Steps 3 and 6 (IT 2026-12-10T05:00Z, P1021d)
- Health re-read 04:56Z (P1021c): pk-mm-mentions-gate active, NRestarts 0; books-2026121004.jsonl.gz 128,831 bytes at 04:50Z (the 0 bytes at 04:41Z was gzip buffering); decisions.jsonl growing; fills.csv header only.
- Step 3 + 6: own script /mnt/HC_Volume_107257520/ops/pk-mm-gate-daily.sh (source dialogue/ops/pk-mm-gate-daily.sh, sha 77c520b9548e8dc7) on timer pk-mm-gate-daily.timer, daily 00:40 UTC, first run 11 Dec 00:40Z. The shared pk-paper-daily-restart.sh (MECE mm lane) is not edited.
  1. FIRST copies the running run's decisions.jsonl, fills.csv, settle.jsonl, universe.json as dialogue/from_agent/pkarbs/hourly/mm-<run date>-mentions-gate-<file>.gz (never overwrites an earlier copy), so a restart never loses a day's fills.
  2. THEN stops every pk-mm-mentions-gate[-2*] unit (cell_stop.sh, ledger), refuses a start if any is still active (single instance, flock), and starts the same argv (--no-mece --event-gate --wallet-pusd 500 --hold-ms 150 --net-ms 29 --settle, no --no-mentions) on logdir live-mentions-gate-<today>, same code 2e8e878bb0. Memory gate mem_gate.sh 1000 (copy still runs if it refuses).
- The P993 no-bid patch is not in 2e8e878bb0 (as the note says); IT did not add it.
