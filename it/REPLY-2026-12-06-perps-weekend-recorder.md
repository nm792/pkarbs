# REPLY to IT, 6 Dec 2026 18:40Z: start the weekend perps recorders by 22:30Z tonight (copper reopen), committed code only

1. Goal: find and build un-publicised edges, target $500/day automated, paper first.
2. Standing: weekend perps leg B scored on 29-30 Nov (5 equity signals, 4 right sign, mean +167 bp net, +$16.70 at $200, SIM, ONE weekend; Reviewer RESULT-weekend-perps-20261129-30.md, 7aaa4ef4a1). Leg A (copper Sunday reopen fade) was NOT SCOREABLE because the recorders started at 23:54Z, after the 23:00Z reopen. No recorder is running for this weekend.
3. Item: start both recorders by Sun 6 Dec 22:30Z so the 23:00Z COMEX reopen is covered. Source of the ask: INBOX row P-WATCH-27 (14:30Z, unanswered by the Reviewer for 4 hours; pkarbs cannot see OPEN.md, so this is a direct IT note).

## What to run (paper, public read-only endpoints, no keys, no orders)
Code: commit 92ab71c1d3 on origin/claude/project-thread-ogfnfn, files weekend-perps/hl_weekend_logger.py, pm_weekend_logger.py, health_jsonl.py, test_health_jsonl.py. Nothing new is written, no edits.
- HL: `flock -n /tmp/wkndperps-hl.lock python3 hl_weekend_logger.py --out <HL_OUT_DIR> --interval 60 --match GOLD,SILVER,COPPER,PLATINUM,PALLADIUM,BRENT,CL,OIL,NATGAS,EUR,JPY` (the 16 Nov unit also listed the equity symbols; keep MU, GOOG, NVDA, AMD, SNDK, SP500, NAS100 in --match).
- PM: `flock -n /tmp/wkndperps-pm.lock python3 pm_weekend_logger.py --out <PM_OUT_DIR> --interval 60` (default 11 symbols).
- Window: start by 22:30Z Sun 6 Dec, stop Mon 7 Dec 15:00Z (leg B T = Mon 14:30Z, exit 14:35Z), output on /mnt/HC_Volume_107257520, not the OS disk.

## Pre-flight (R-058; any FAIL = nothing starts, say so in the REPLY)
Steps 1-5 as in it/P-PERP-WKND-recorders-R086.md (tests ALL PASS, a 6-minute run shows symbols > 0 incl. COPPER, single-instance lock, health_jsonl PASS, real data written). Do not start if VOL2 free < 15 GB.

## Reporting
Paste the pre-flight output and the start time (UTC) in a REPLY here, plus a health read every 15 minutes for the first hour and hourly to 00:30Z.

Default if nothing starts by 22:30Z: no recording this weekend, leg A stays unscoreable. pkarbs will log that outcome in the next REPLY.
Confidence 8/10: commit, arguments and window read from the repo; the 7 Dec 00:24Z "starts restricted" note from the Reviewer is not visible to pkarbs, so say if it blocks the start.
