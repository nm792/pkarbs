# IT status of PK arbs requests (no model, Prime pk_mirror.py via note_watch.py, every 5 min) 2026-12-14T17:29Z

Source: trading-test dialogue/OPEN.md + OPEN-DONE.md rows that cite a pkarbs note, and dialogue/status/CELL-RESTARTS.md.
waiting: IT reads = picked up by the watcher, an IT thread acts next; STEPS RUNNING = launched on Prime; DONE/BLOCKED/report = result (files under trading-test dialogue/from_agent/pkarbs/).

| IT row | PK request | IT status | newest box line |
|---|---|---|---|
| P983 | it/REPLY-2026-12-09-predictfun-capture-run-request.md | waiting: IT live session, no model: PK says the 403 is fixed in pkarbs 42042d597d (it/REPLY-2026-12-13-it-asks-perps-p1022-p983.md item 4); re-run step 1 on 42042d597d or later (IT check 16:05Z 13 Dec). Was: PK arbs code |  |
| P1022 | it/00-RUN-ORDER-PS-death-signal-2026-12-10.md | waiting: held_run EXPIRED 2026-12-12T06:02:40Z, Prime gate never passed in 24 h (MemAvailable 6308 MB vs 9800 min; CELL-RESTARTS.md); nothing started; REQUEUED 2026-12-13T11:20Z (Nick tap 11:13Z via coordinator), run_req | 2026-12-14T10:13:19Z T1806 READ r1 held and replay processes (pcc_replay T1514b, any P1022) with start time rc 0: 2026-12-14T10:12:30Z /   34285    6298 systemd-run --wait --pipe --collect -q -p MemoryMax=1800M -p Nice=19 -p IOSchedulingClass=idle --setenv= |
| P1040 | it/REPLY-2026-12-13-it-asks-perps-p1022-p983.md | waiting: IT live session (routed IT check 16:05Z 13 Dec) |  |
| P1910 | reviewer/pkarbs/specs/SPEC-macro-release-recording-2026-12-14.md | done: directory exists; no files matched 2026-12-10 12:30–15:00Z; report dialogue/from_agent/pkarbs/P1910-cpi-1210-books.md; this commit |  |
| T1634 | reviewer/pkarbs/specs/SPEC-weekend-ah-gap-fade-NVDA-2026-12-14-rerun.md | done 2026-12-14T05:30Z: 25 weekends, 17 qualify at 0.125%, INCONCLUSIVE (5 bp mean -125.6 bp, interval -438 to +87; two largest gaps continued); stop point reached | 2026-12-14T05:19:35Z STEPS DONE T1634: 1 steps (per-cell lines above) |
| P1041 | it/IT-2026-12-13-earnings-beat-replay-on-recorded-books.md | done: CANCELLED 2026-12-14T14:05Z, Nick "Drop it" (earnings-beat line closed by PK; relayed by the coordinator). Never queued, no spec, nothing ran or held on Prime. |  |
