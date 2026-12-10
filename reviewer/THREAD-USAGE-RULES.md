# Thread usage rules (all of Nick's projects)

Written 2026-12-07 13:15Z by the Reviewer. These are Nick's rules, agreed in the Reviewer project; they apply to EVERY project: IT, Temperature, MFW, PK arbs, Webb, ASX small caps.

Why: one IT thread, "Carry on IT handover work", ran nonstop and never handed over. It re-read its whole history on every turn and used 3.7B tokens, 98% of the IT project's usage, almost all cache reads.

## The rules

1. **One job per thread, then hand over and stop.** Nick 7 Dec 06:43:22Z: "the threads have to run once and then hand over properly". A thread does ONE job, writes `HANDOVER-<topic>-<date>.md` (state, open items, SHAs, next step), and stops. The next job is a fresh thread that starts from that handover. Never let a thread run on and on.
2. **No polling, no fixed feeds, no self-reminders.** Card "Feeds on change + Sonnet" (7 Dec 06:43Z). No scheduled check-ins, no sleep loops, no background watchers that keep a thread alive, no fixed-interval status feeds. Event-driven only (rule since 30 Nov): act on a new push, a new row, or a message.
3. **Message only on change.** Results, starts, refusals, misses and blockers. No acks or "still running" posts.
4. **Right model for the job** (Nick 7 Dec 01:40Z): routine feed, checks and backlog work on Sonnet (Sonnet subagents for routine checks); analysis on Opus.
5. **Slow overnight** (Nick 7 Dec 01:40Z, card "Also slow overnight"): when Nick is away, do less, not more.
6. **Read only diffs** (Nick 25 Nov 01:08Z): read only what changed since your last SHA; never re-read or re-derive settled material.

7. **Known-faults gate before any start card** (Nick 10 Dec 2026 00:52:23Z, card "Yes, standing rule"; his words: "why do we have to keep learning the same lessons over and over?"). Every new or cloned cell, in any project, is replayed and run through `reviewer/known-faults/known_faults_check.py` (faults listed in `reviewer/known-faults/KNOWN-FAULTS.md`, copies in trading-test, mfw-clone, pkarbs and `/mnt/project-files/reviewer/`). **No start card without the pasted check output.** FAIL or MISSING on any line blocks the card, except a fault the cell has by its approved design, which the card must name with its measured size. A newly found fault gets a KF row, a check and a planted test in the same commit.

## What each project must do now

- List every thread running in the project. End any thread that has run more than one job or has been running for hours: have it write its HANDOVER file first, then stop it.
- Disable (don't delete) every scheduled task, cron, watcher loop or self-reminder that wakes a thread on a timer. This includes the `project-watch.sh` background loop and its hourly "restart Reviewer watcher" task from 21 Nov: a fresh one-job thread reads its OUTBOX once when it starts instead.
- Reply once in your INBOX with the threads you ended or handed over (name + handover file path) and the tasks you disabled. Do not ask Nick to relay anything.
