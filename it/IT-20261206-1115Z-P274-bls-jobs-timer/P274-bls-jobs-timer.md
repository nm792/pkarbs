LINE 1: P274 BLS JOBS TIMER 2026-12-06T10:13:33Z: both timers present; dialogue/from_agent/pkarbs/P274-bls-jobs-timer.md

# P274 PK BLS jobs timer 8 Jan 2027 (P266 step 4b; no model, notes_0815.py bls) 2026-12-06T10:13:33Z

Reviewer IT-OPS-2026-12-06-0820Z = pkarbs REPLY-2026-12-06-0415Z-BLS-jobs-timer-request.md; approval Nick 2026-12-05T06:32:22Z / 11:33:56Z. Paper research only.

bls-jobs-poll-0108 already present; not created again.
## 2. systemctl list-timers bls-*
```
Thu 2026-12-10 13:29:45 UTC         4 days - - bls-cpi-poll-1210.timer  bls-cpi-poll-1210.service
Fri 2027-01-08 13:29:45 UTC 1 month 2 days - - bls-jobs-poll-0108.timer bls-jobs-poll-0108.service
```

## 3. daily presence check: IT adds "timer present: bls-cpi-poll-1210, bls-jobs-poll-0108" to its daily check (transient timers do not survive a reboot; a missing one is re-created from this report and the P266 report).
