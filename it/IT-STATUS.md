# IT status of PK arbs requests (no model, Prime pk_mirror.py via note_watch.py, every 5 min) 2026-12-13T11:19Z

Source: trading-test dialogue/OPEN.md + OPEN-DONE.md rows that cite a pkarbs note, and dialogue/status/CELL-RESTARTS.md.
waiting: IT reads = picked up by the watcher, an IT thread acts next; STEPS RUNNING = launched on Prime; DONE/BLOCKED/report = result (files under trading-test dialogue/from_agent/pkarbs/).

| IT row | PK request | IT status | newest box line |
|---|---|---|---|
| P983 | it/REPLY-2026-12-09-predictfun-capture-run-request.md | waiting: PK arbs code fix. Result 13:02Z (README-1302Z.md; its final CELL-RESTARTS line was lost to a push race): 9/9 tests PASS, preflight FAIL, predict.fun GET /markets HTTP 403 Forbidden with the x-api-key header (sam |  |
| P1022 | it/00-RUN-ORDER-PS-death-signal-2026-12-10.md | waiting: held_run EXPIRED 2026-12-12T06:02:40Z, Prime gate never passed in 24 h (MemAvailable 6308 MB vs 9800 min; CELL-RESTARTS.md); nothing started; REQUEUED 2026-12-13T11:20Z (Nick tap 11:13Z via coordinator), run_req | 2026-12-13T11:17:03Z GATE WAITING P1022 until 2026-12-14T11:17:03Z: p1022_death on Prime needs CPU busy <= 80 pct over 300 s and 9800 MB free RAM, one held job at a time on Prime (held_run queue, no model) |
