# IT status of PK arbs requests (no model, Prime pk_mirror.py via note_watch.py, every 5 min) 2026-12-14T05:29Z

Source: trading-test dialogue/OPEN.md + OPEN-DONE.md rows that cite a pkarbs note, and dialogue/status/CELL-RESTARTS.md.
waiting: IT reads = picked up by the watcher, an IT thread acts next; STEPS RUNNING = launched on Prime; DONE/BLOCKED/report = result (files under trading-test dialogue/from_agent/pkarbs/).

| IT row | PK request | IT status | newest box line |
|---|---|---|---|
| P983 | it/REPLY-2026-12-09-predictfun-capture-run-request.md | waiting: IT live session, no model: PK says the 403 is fixed in pkarbs 42042d597d (it/REPLY-2026-12-13-it-asks-perps-p1022-p983.md item 4); re-run step 1 on 42042d597d or later (IT check 16:05Z 13 Dec). Was: PK arbs code |  |
| P1022 | it/00-RUN-ORDER-PS-death-signal-2026-12-10.md | waiting: held_run EXPIRED 2026-12-12T06:02:40Z, Prime gate never passed in 24 h (MemAvailable 6308 MB vs 9800 min; CELL-RESTARTS.md); nothing started; REQUEUED 2026-12-13T11:20Z (Nick tap 11:13Z via coordinator), run_req | 2026-12-14T04:27:06Z GATE WAITING P1022 until 2026-12-15T04:27:06Z: p1022_death on Prime needs CPU busy <= 80 pct over 300 s and 5600 MB free RAM, one held job at a time on Prime (held_run queue, no model) |
| P1040 | it/REPLY-2026-12-13-it-asks-perps-p1022-p983.md | waiting: IT live session (routed IT check 16:05Z 13 Dec) | 2026-12-13T11:24:39Z STEPS DONE P1040: 1 steps (per-cell lines above) |
| P1041 | it/IT-2026-12-13-earnings-beat-replay-on-recorded-books.md | waiting: IT live session (routed IT check 16:05Z 13 Dec) |  |
| T1634 | reviewer/pkarbs/specs/SPEC-weekend-ah-gap-fade-NVDA-2026-12-14-rerun.md | done 2026-12-14T05:30Z: 25 weekends, 17 qualify at 0.125%, INCONCLUSIVE (5 bp mean -125.6 bp, interval -438 to +87; two largest gaps continued); stop point reached | 2026-12-14T05:19:35Z STEPS DONE T1634: 1 steps (per-cell lines above) |
