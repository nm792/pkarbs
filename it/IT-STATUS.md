# IT status of PK arbs requests (no model, Prime pk_mirror.py via note_watch.py, every 5 min) 2026-12-18T01:49Z

Source: trading-test dialogue/OPEN.md + OPEN-DONE.md rows that cite a pkarbs note, and dialogue/status/CELL-RESTARTS.md.
waiting: IT reads = picked up by the watcher, an IT thread acts next; STEPS RUNNING = launched on Prime; DONE/BLOCKED/report = result (files under trading-test dialogue/from_agent/pkarbs/).

| IT row | PK request | IT status | newest box line |
|---|---|---|---|
| P983 | it/REPLY-2026-12-09-predictfun-capture-run-request.md | waiting: IT live session, no model: PK says the 403 is fixed in pkarbs 42042d597d (it/REPLY-2026-12-13-it-asks-perps-p1022-p983.md item 4); re-run step 1 on 42042d597d or later (IT check 16:05Z 13 Dec). Was: PK arbs code |  |
| P1040 | it/REPLY-2026-12-13-it-asks-perps-p1022-p983.md | waiting: IT live session (routed IT check 16:05Z 13 Dec) |  |
| P1041 | it/IT-2026-12-13-earnings-beat-replay-on-recorded-books.md | REOPENED, UNTESTED 2026-12-16T06:26Z (Nick via Duet, PK register PK-015; supersedes the 14 Dec CANCELLED line, which rested on a -22.2% figure PK could not source). Evidence: pkarbs reviewer it/REPLY-2026-12-16-P1041-reo | 2026-12-18T01:48:33Z P1913k READ fetch+order rc 0: commit / commit / SPEC GATE HEADER (spec id: PK-P1041-REPLAY-2, date 18 Dec 2026, author PK arbs thread, Claude Sonnet 5.5; REPLACES the 17 Dec order PK-P1041-REPLAY-1, which named the WRONG script; confide |
