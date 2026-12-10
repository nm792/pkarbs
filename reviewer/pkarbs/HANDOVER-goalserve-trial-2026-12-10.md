# HANDOVER: Goalserve trial as a faster feed (closed 10 Dec 2026)
Goal: find and build un-publicised Polymarket edges toward $500/day automated. Stand: no valid lead from Goalserve; no live or paper strategy uses it.
**Matters most:** result is DROP. Polymarket moves first, so paying for Goalserve buys nothing.
## Final result
- CS2 Match Winner, 24 matches, 772 events, controls OK: test block (12 matches) mean d10 -1.69c, se 0.37c, one-sided 95% upper bound -1.02c; only 31% of events moved the price after Goalserve. Source: reviewer/goalserve/KEEP-OR-DROP-2026-11-26.md (af78e475fa; scorer v3 c75edd53; IT P162, 25 Nov).
- CS2 Map 1 -2.46c (6 matches), Map 2 -1.90c (6): sizing only, same sign. NHL +1.1c on 6 matches, placebo and time-shift controls FAILED: no read. Tennis never testable (no PM tennis recorder).
- Goalserve reaches us about 1.8-1.9 s after its own update (19 Nov samples). LoL final 14-16 Nov: counters median 15 s behind the price.
- Daily scorer P152 8 Dec: both scorers returned STOP (no Goalserve hour files matched; zero eligible hours; heartbeat live=0). Source: it/IT-STATUS.md row P152.
- Cost if it had been kept (may be stale): all-sports $800/month, esports bundle $100/month, tennis $150/month. Trial ended ~27 Nov, not paid (no evidence of payment in repo; UNVERIFIED).
## Parked
- Formal CS2 close needed 30 test matches (had 12 of 32). Not worth finishing: sign is already clear.
- Goalserve Dota (esports-dota2 payload passes gzip -t, P124b) never scored. Capture lock/branches claude/goalserve-* are stale.
## Next step
None justifies a thread. Housekeeping only: IT removes the P152 daily 06:00Z run (it returns STOP every day).
