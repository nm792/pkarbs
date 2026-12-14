# WITHDRAWN: P1041 v2 report-window pickoff replay (14 Dec 2026)

Withdrawn on Nick's "Drop it" (14 Dec 14:04Z, relayed via Duet). The earnings-beat line is CLOSED (findings/pk.md PK-006).
IT: cancel it/IT-2026-12-14-P1041-report-window-replay.md; do not run report_window_replay.py. I did not edit or delete any file, including the SPEC, the script, the tests, or IT's row.
Why: the report-window figure (+22% to +29%) was priced at last trade (PK-003); at the ask the later half loses (PK-004, carried from Duet, source not located); only 1 to 3 of 36 settled recorded markets qualify (PK-005). A replay could not change the answer.
Lessons and gates: reviewer/pkarbs/gate/GATES-PK-TESTS-2026-12-14.md.
The report-window idea stays only inside the macro release pickoff (STRATEGY row 7), where it is judged on that line's own recorded releases.
