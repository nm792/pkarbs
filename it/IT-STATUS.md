# IT status of PK arbs requests (no model, Prime pk_mirror.py via note_watch.py, every 5 min) 2026-12-10T05:59Z

Source: trading-test dialogue/OPEN.md + OPEN-DONE.md rows that cite a pkarbs note, and dialogue/status/CELL-RESTARTS.md.
waiting: IT reads = picked up by the watcher, an IT thread acts next; STEPS RUNNING = launched on Prime; DONE/BLOCKED/report = result (files under trading-test dialogue/from_agent/pkarbs/).

| IT row | PK request | IT status | newest box line |
|---|---|---|---|
| P152 | it/00-URGENT-PS-P166-v4-live-read-and-deploy-by-0800Z-26Nov.md | open: NOT BEFORE 2026-12-10T06:00Z; 8 Dec: Goalserve tests passed; both scorers returned STOP (no Goalserve hour files matched; no JSON); P152 raw/book inputs absent, zero eligible hours; heartbeat 1,335 in 24h, live=0.  |  |
| P983 | it/REPLY-2026-12-09-predictfun-capture-run-request.md | waiting: PK arbs code fix. Result 13:02Z (README-1302Z.md; its final CELL-RESTARTS line was lost to a push race): 9/9 tests PASS, preflight FAIL, predict.fun GET /markets HTTP 403 Forbidden with the x-api-key header (sam | 2026-12-09T13:01:02Z STEPS RUNNING P983: p983_pf (no model, run_steps.py) |
| N12100350p | it/00-URGENT-MENTIONS-event-gate-paper-cell-2026-12-10.md | done: IT 2026-12-10T04:26Z, note read by T1062 on Prime; real row P1021 (worktree 2e8e878bb0, tests, own unit pk-mm-mentions-gate with --event-gate and no --no-mentions, 16-min health); daily-restart entry (step 3) and 0 |  |
| P1021 | it/00-URGENT-MENTIONS-event-gate-paper-cell-2026-12-10.md | done: IT 2026-12-10T05:00Z, health OK (books 128 KB at 04:50Z); steps 3+6 = pk-mm-gate-daily.timer 00:40 UTC installed 04:58:01Z (P1021d), first run 11 Dec 00:40Z | 2026-12-10T04:41:43Z STEPS DONE P1021: 1 steps (per-cell lines above) |
| N12100554a | it/REPLY-2026-12-10-death-signal-run-request.md | waiting: IT reads the note (opened 2026-12-10T05:54Z by note_watch.py, no model) |  |
| N12100559a | reviewer/pkarbs/REPLY-2026-12-10-open-row-request-death-signal.md | waiting: IT reads the note (opened 2026-12-10T05:59Z by note_watch.py, no model) |  |
| P275 | reviewer/pkarbs/REPLY-2026-12-07-0110Z-mece-no-inplay-restart-request.md | done: IT 2026-12-09T01:59Z backlog pass: superseded by P279 MECE restart on d87b8decd0 with --no-inplay (2026-12-07T11:01Z) and later P904; pk-mm-paper state is tracked in P904 |  |
| P908 | it/IT-20261209-0848Z-pk-variants-D1-D2 | done 2026-12-09T08:50Z: both STARTED (pk-mm-walk-20261209T082757Z 08:32:57Z, pk-late-p3-d1-20261209T083813Z 08:43:14Z, health PASS; P908d 08:46Z daily timers 00:30/02:10 UTC DONE, health read active NR 0 errs 0); pkarbs  |  |
| N12091149a | it/REPLY-2026-12-09-p270-recheck-run-request.md | done: 2026-12-09T12:00Z P981 printed the note (pkarbs P270 recheck + out-of-order audit run request, read only); real row P982 |  |
| P982 | it/REPLY-2026-12-09-p270-recheck-run-request.md | done: 2026-12-09T14:39:38Z run 7 DONE (inputs rebuilt IDENTICAL to P268 in pkarbs/scratch/p982; recheck ran on a lean grouped copy proven identical on a 14-match subset, 6500M cap, peak 4.1G; ooo audit + tour map done);  | 2026-12-09T14:39:50Z STEPS DONE P982: 1 steps (per-cell lines above) |
| N12091239a | it/REPLY-2026-12-09-predictfun-capture-run-request.md | done: 2026-12-09T12:55Z real row P983 (capture tool p983_pf.py, launch spec P983b) |  |
