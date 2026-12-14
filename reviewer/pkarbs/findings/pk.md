# PK findings register (append only; mark REPLACED, never delete)

| No | Date | Finding (unit, n) | Source file / commit | Status |
|---|---|---|---|---|
| PK-001 | 25 Nov 2026 | Earnings-beat screen: buy YES under 50c, +58.7% per $ after fee on 278 trades (CI +24% to +97%) | earnings-beat-2026-11-25/calib.txt; calib.py 281b0bd341; trades_jump.py a7532b10ec | **INVALID**: entry time (30 min before J) was defined from the outcome. REPLACED by PK-002 |
| PK-002 | 5 Dec 2026 | Outcome-free entry, evening before (D-1 20Z): +15.2% per $ on 263 trades (MC type 2 p 0.088); early half +37.6%, later half -7.0% (p 0.64) | earnings-beat-2026-11-25/rework-20261205/README.md; eb2.py; commit c396bfebd5 | VALID, not significant; pre-news rule dead |
| PK-003 | 5 Dec 2026 | Report-window entries (D 11-13Z): later half +22% to +29% per $ on 176-205 trades | same README, table 1 | **REPLACED by PK-004**: priced at LAST TRADE, not at the ask you can buy at |
| PK-004 | 9 Dec 2026 | At the actual YES ask the later half loses at every entry time (-22.2% per $ in the report window); ask sits 5.6c to 10.5c above the last trade | Carried from the Duet register entry; **source file not found in the reviewer-branch checkout on 14 Dec** | UNSUPPORTED until the file is cited here; direction consistent with PK-002 liquidity fall (median 24 h volume $996 early vs $171 late) |
| PK-005 | 14 Dec 2026 | Recorded books: only 36 earnings markets settled, 1 to 3 qualify for a report-window replay (P1041) | Duet relay 14 Dec 14:02Z (count not re-derived here) | UNSUPPORTED count; conclusion (replay cannot decide, n far below 100) stands on the spec's own "<100 prints UNPROVEN" |
| PK-006 | 14 Dec 2026 | **EARNINGS-BEAT LINE CLOSED by Nick** ("Drop it", 14 Dec 14:04Z via Duet). P1041 replay cancelled; P1041 spec withdrawn | p1041-report-window/WITHDRAWN-P1041-v2-line-closed-2026-12-14.md | CLOSED |
| PK-007 | 14 Dec 2026 | Four test gates adopted (no future info in entry; score at executable ask with fees and depth; enough recorded markets before asking IT; update every document on supersession) | gate/GATES-PK-TESTS-2026-12-14.md | STANDING |
| PK-008 | 14 Dec 2026 | Live-line gate assessment: macro pickoff, mentions, MECE (table in the gates file) | gate/GATES-PK-TESTS-2026-12-14.md section 4 | VALID as assessment; no line has a proven edge |
