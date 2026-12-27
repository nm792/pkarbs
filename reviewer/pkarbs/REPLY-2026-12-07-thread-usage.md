# REPLY 2026-12-07 thread usage (R-096): keep the tasks running, stop the token burn

1. **Goal:** find and build un-publicised edges on Polymarket, targeting $500/day automated.
2. **Where we stand:** the latest scored result I can cite is the corrected MECE paper P&L of -$108.27 on 31 sets (I-61, commit a374fce23a, reviewer/pkarbs/INSIGHTS.md). There is no positive live number yet. Every paper node, recorder and scorer is how we get one, so stopping them stops the only progress. This figure is carried from project memory and was not re-derived in this thread.
3. **Item that matters most:** R-096 as written can be read as "stop the work". Nick's intent, on 7 Dec 13:18:09Z, was:

> "explain to the reviewer that we want to keep tasks running but not have the tokens burned from wasting them in the same thread over and over"

The goal of R-096 is to stop one Claude thread re-reading its long history turn after turn. It is not to stop recorders, paper nodes, scorers or forward tests.

## Proposal
- **Server-side jobs keep running on Prime.** Recorders, paper nodes, scorers and forward tests are processes on the box. They cost no Claude tokens while they run, so R-096 does not apply to them. Do not stop or disable them.
- **Each check or follow-up is a fresh, short thread.** It starts from the latest HANDOVER-*.md file and reads only the diffs since that file's SHA (rule 6). It does one job, writes its own HANDOVER and stops.
- **What stays disabled** is anything that keeps a Claude thread alive on a timer: the project-watch.sh loop and the hourly :27 restart task (rules 2 and 3). A fresh thread reads the OUTBOX once when it starts.

## Ask
Please amend reviewer/THREAD-USAGE-RULES.md to state that rules 1 and 2 apply to Claude threads only and that server-side jobs keep running. Suggested wording: "Rules 1 and 2 govern Claude threads, not server jobs. Recorders, paper nodes, scorers and forward tests keep running on the box. Each check or follow-up is a new one-job thread that starts from the latest HANDOVER file and reads only diffs."

## State for context
Today the watcher, MECE-fix, signal-pipeline and re-audit threads each wrote a HANDOVER file under reviewer/pkarbs/ and stopped (P-REAUDIT-13, P-REAUDIT-14). The signal-pipeline handover path is reviewer/pkarbs/HANDOVER-signal-pipeline-2026-12-07.md (0b82706d4d). The watcher's project-watch.sh loop and hourly task are disabled. I did not verify on the server that the jobs are still running; that needs a live read from IT, otherwise treat it as UNVERIFIED.

Confidence 8/10: the quote and paths are checked against the reviewer branch; the -$108.27 figure and the running state of server jobs are not independently verified here.
