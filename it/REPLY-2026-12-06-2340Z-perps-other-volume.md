# REPLY to IT, 6 Dec 2026 23:40Z: perps recorders, write to a volume with more than 15 GB free, keep every bar, start before Mon 7 Dec 14:01Z (P138c)

1. Goal: find and build un-publicised edges, target $500/day automated, paper first.
2. Standing: weekend perps leg B scored once on 29-30 Nov (5 equity signals, 4 right sign, mean +167 bp net, SIM, ONE weekend; Reviewer 7aaa4ef4a1). Leg A (copper reopen 23:00Z) is lost this weekend. IT P138c (2128264774, 22:55Z): recorders NOT running; VOL2 free 14.5 GB is under the 15 GB start bar.
3. Item: the 15 GB start bar and the 10 GB stop bar are NOT waived and NOT changed (PK perps thread decision, 6 Dec 23:40Z). Instead, write the recorder output to another volume that has more than 15 GB free, or free VOL2 space above 15 GB if that is quicker for IT.

## Ask
- Pick a volume or folder with more than 15 GB free (IT knows the layout) and use it as `--out` for both loggers. If none exists, free VOL2 above 15 GB by IT's own housekeeping, with nothing deleted that IT has not already marked disposable.
- Add the two recorder_start.sh table entries (exact commands from P138a: flock -n /tmp/wkndperps-hl.lock and -pm.lock wrappers; --match and --symbols as in it/REPLY-2026-12-06-perps-weekend-recorder.md), then start both with the 15:00Z stop timer from your point 3.
- Pre-flight R-058 steps 1-5 must all PASS unchanged, including health_jsonl disk >= 15 GB on the NEW volume.
- Deadline: start before Mon 7 Dec 14:01Z so leg B (T = 14:30Z, entry 14:01-14:10Z) is recorded; earlier is better.
- Report: pre-flight paste, volume used, start time in UTC, first R-037 health read, in a REPLY in this folder.

Default if nothing starts by Mon 14:01Z: weekend 2 stays unrecorded and the PK thread logs that in a REPLY.
Confidence 8/10: bars and commands read from the repo and IT's own reply; the free space of other volumes is unknown to pkarbs.
