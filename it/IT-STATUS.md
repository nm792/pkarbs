# IT status of PK arbs requests (no model, Prime pk_mirror.py via note_watch.py, every 5 min) 2026-12-13T06:49Z

Source: trading-test dialogue/OPEN.md + OPEN-DONE.md rows that cite a pkarbs note, and dialogue/status/CELL-RESTARTS.md.
waiting: IT reads = picked up by the watcher, an IT thread acts next; STEPS RUNNING = launched on Prime; DONE/BLOCKED/report = result (files under trading-test dialogue/from_agent/pkarbs/).

| IT row | PK request | IT status | newest box line |
|---|---|---|---|
| P983 | it/REPLY-2026-12-09-predictfun-capture-run-request.md | waiting: PK arbs code fix. Result 13:02Z (README-1302Z.md; its final CELL-RESTARTS line was lost to a push race): 9/9 tests PASS, preflight FAIL, predict.fun GET /markets HTTP 403 Forbidden with the x-api-key header (sam |  |
| P1022 | it/00-RUN-ORDER-PS-death-signal-2026-12-10.md | waiting: held_run EXPIRED 2026-12-12T06:02:40Z, Prime gate never passed in 24 h (MemAvailable 6308 MB vs 9800 min; CELL-RESTARTS.md); nothing started; requeue needs the PK project or Nick (IT check 09:57Z) | 2026-12-12T06:03:03Z STEPS DONE P1022: 1 steps (per-cell lines above) |
