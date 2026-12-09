# IT status of PK arbs requests (no model, Prime pk_mirror.py via note_watch.py, every 5 min) 2026-12-09T13:09Z

Source: trading-test dialogue/OPEN.md + OPEN-DONE.md rows that cite a pkarbs note, and dialogue/status/CELL-RESTARTS.md.
waiting: IT reads = picked up by the watcher, an IT thread acts next; STEPS RUNNING = launched on Prime; DONE/BLOCKED/report = result (files under trading-test dialogue/from_agent/pkarbs/).

| IT row | PK request | IT status | newest box line |
|---|---|---|---|
| P272 | reviewer/pkarbs/REPLY-2026-12-06-0025Z-late-daily-restart-parity-request.md | waiting: IT running, no model (IT 16:10Z: was open, which woke the 15:50Z paid P run for nothing; lanes skip): IT 2026-12-06T14:55Z readback PASS: pk-late-p3 active since 02:01:35Z (02:00Z timer fired), NRestarts 0, argv |  |
| P152 | it/00-URGENT-PS-P166-v4-live-read-and-deploy-by-0800Z-26Nov.md | open: NOT BEFORE 2026-12-10T06:00Z; 8 Dec: Goalserve tests passed; both scorers returned STOP (no Goalserve hour files matched; no JSON); P152 raw/book inputs absent, zero eligible hours; heartbeat 1,335 in 24h, live=0.  |  |
| P908 | it/IT-20261209-0848Z-pk-variants-D1-D2 | done 2026-12-09T08:50Z: both STARTED (pk-mm-walk-20261209T082757Z 08:32:57Z, pk-late-p3-d1-20261209T083813Z 08:43:14Z, health PASS; P908d 08:46Z daily timers 00:30/02:10 UTC DONE, health read active NR 0 errs 0); pkarbs  | 2026-12-09T07:58:05Z P908 READ R4 T351 inputs: A2 pack, code base, H1F unit rc 0: ls: cannot access '/root/temp-nodes/code-96094b892': No such file or directory / /mnt/HC_Volume_107257520/reports/TEMP-PF/temp-preflight-20261124T1703Z-f1b160613/pack/grid / / |
| N12091149a | it/REPLY-2026-12-09-p270-recheck-run-request.md | done: 2026-12-09T12:00Z P981 printed the note (pkarbs P270 recheck + out-of-order audit run request, read only); real row P982 |  |
| P981 | it/REPLY-2026-12-09-p270-recheck-run-request.md | done: STEPS DONE 11:54:28Z, note printed | 2026-12-09T11:54:28Z STEPS DONE P981: 1 steps (per-cell lines above) |
| P982 | it/REPLY-2026-12-09-p270-recheck-run-request.md | waiting: run 4 spec /mnt/HC_Volume_107257520/ops/starts/P982.steps.json run_request P982-20261209T1315Z-rowmatch (dialogue/ops/p982_ps.py: box copy-back, per hour the raw copy whose row count equals P268, parity, PK test | 2026-12-09T13:06:59Z STEPS RUNNING P982: p982_ps (no model, run_steps.py) |
| N12091239a | it/REPLY-2026-12-09-predictfun-capture-run-request.md | done: 2026-12-09T12:55Z real row P983 (capture tool p983_pf.py, launch spec P983b) |  |
| P983 | it/REPLY-2026-12-09-predictfun-capture-run-request.md | waiting: IT running (steps_launch) | 2026-12-09T13:01:02Z STEPS RUNNING P983: p983_pf (no model, run_steps.py) |
| P138a | it/P-PERP-WKND-recorders-R086.md | done: scratch smoke ALL PASS; PIDs 1173660/1173740; 5/5 cycles each, 0 errors; both requested service unit files MISSING. Report path above; this commit |  |
| P275 | reviewer/pkarbs/REPLY-2026-12-07-0110Z-mece-no-inplay-restart-request.md | done: IT 2026-12-09T01:59Z backlog pass: superseded by P279 MECE restart on d87b8decd0 with --no-inplay (2026-12-07T11:01Z) and later P904; pk-mm-paper state is tracked in P904 | 2026-12-07T03:14:08Z P275 MECE RESTART HELD 2026-12-07T03:13:47Z: memory gate (MEM_REFUSED MemAvailable 398100 kB, peak 800 MB, left -421100 kB < floor 1024000 kB, SwapFree 5260 kB); nothing changed |
