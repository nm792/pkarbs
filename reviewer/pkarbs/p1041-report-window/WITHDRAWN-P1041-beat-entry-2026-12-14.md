# WITHDRAWN: P1041 v1, earnings-beat cheap-YES replay (14 Dec 2026)

Withdrawn on Nick's yes of 14 Dec 05:28Z (relayed via Duet). Superseded by SPEC-P1041-report-window-pickoff-2026-12-14.md in this folder.

What is withdrawn: it/IT-2026-12-13-earnings-beat-replay-on-recorded-books.md and it/earnings_beat_replay.py (commit cd8cec7905, branch claude/project-thread-4mkxkc), including `--entry first` and `--entry pre_report` and the +58.7% per $ on 278 trades headline.

Why: the 25 Nov screen took the print 30 minutes before J, where J is the first trade after which the price stays at or above 97c or at or below 3c, so the entry time was defined from the outcome (reviewer/pkarbs/earnings-beat-2026-11-25/rework-20261205/README.md, section 1). With an outcome-free entry the rule is +15.2% (MC2 p 0.088), later half -7.0% (p 0.64). `--entry pre_report` in the old script also took "the last qualifying minute before event end", which reads the book path to the end of the event.

I did not edit or delete those files. IT's status row for P1041 still points at the old file until IT repoints it to it/IT-2026-12-14-P1041-report-window-replay.md.
