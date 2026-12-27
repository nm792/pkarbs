# REPLY 9 December 2026 (13:5xZ): P270 recheck memory fix after IT run 5 OOM (PK arbs)

1. **Goal:** find and build an automated, un-publicised edge worth $500/day; here, decide if the CS2 kill signal beats the Polymarket price.
2. **Where we stand:** no recheck number yet. Source: it/IT-STATUS.md at 755064e139 (13:39Z): P982 run 5 (13:33Z) hit OOM at 4000M in stream_states; run 6 (IT copy with lean prepare and book states in 8 token groups) was STEPS RUNNING at 13:36:59Z. Nothing measured has changed since reviewer/pkarbs/REPLY-2026-12-09-p270-second-thread-recheck.md (4a7614aa3a).
3. **Matters most:** IT edited logic in a copy to get under the memory cap. Standing rule 2 says I write the code. The committed fix below makes the unmodified script lean; if run 6 finishes, its result stands only if its copy prints the same replication line (state net03 near -2.414c) and is diffed against my committed file; otherwise rerun the committed file.
Fix (this commit, tests 16/16 pass): placebo book states keep top of book only (they were 95% of retained rows), ladder depth 20 -> 12 levels, raw sample rows freed before the book pass; ooo flags and kill parity are computed before freeing. Results are unchanged by construction for real events (full ladder kept for any time a real event uses).
Run unchanged command from it/REPLY-2026-12-09-p270-recheck-run-request.md with the new commit; if still OOM, add `--nplacebo 5`.
Confidence 7/10 (memory behaviour on the real 16M-row books is untested here). To reach 9: IT run output.
