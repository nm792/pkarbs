# HANDOVER 7 Dec 2026: MECE fix thread (R-096)

Goal: find and build un-publicised edges, target $500/day automated, paper first.

## State
- Re-score tool: reviewer/pkarbs/paper-score/mece_rescore.py + test_mece_rescore.py (f38c5e87d3, 17 checks PASS). settle.py SELL fix 9dd1456e23.
- IT results: P269 (69fb6b40cb) 9 logdirs; P273 (d555958ed0) recovered the 2 Dec tl run from hourly copies (live-20261202-tl fills.csv was overwritten by a Mentions restart; nm/nm2 are empty).
- Numbers (my sums, agree with IT files): tl 101 fires -$127.70 (matches I-61 -$127.91); run3 61 fires -$128.14, 5 unbalanced fires -$93.20; tl balanced 94 fires -$27.05, unbalanced 7 fires -$100.66. All data: pre-game 15 fires -$0.49; in-play about 166 fires -$113; unknown start 18 fires -$15. Variant B (hindsight) does not make MECE positive; variant C untestable (books truncated, 1-6 qualifying fires per run).
- Verdict (REPLY-2026-12-06-mece-fix-verdict.md, 474f674b4e): stop in-play buys (A). MECE UNPROVEN, stack-layer candidate only.

## Pending
1. NEEDS-NICK-MECE-1 (INBOX row, 6 Dec 04:30Z): stop-in-play guard. NOT answered by Nick as far as the branch shows (STRATEGY.md 6 Dec 22:45Z: "waits on Nick"). Default: node unchanged. The guard code and a test are NOT written yet; write them before any deploy (skip a fire once any leg's gamma start has passed; unknown start allowed).
2. Per-market taker hold commit 3d8c0534d3 (P-HOLD-1; mm_live.py, market_hold.py, pickoff_live.py, test_market_hold.py) is committed and awaits an IT restart of the paper node. It is a different fix from the in-play guard; after the restart, re-score MECE fills separately by node SHA so the two are not mixed.

## Next step
When Nick answers the NEEDS-NICK row: write guard + planted test, then IT deploys with the hold commit if not yet restarted. Then rerun mece_rescore.py (one fills file per run, --books streamed via it/.../mece_c_stream.py) on post-restart logdirs; judge A and a depth rule C on at least 20 kept sets.
Caveats: hourly copies can miss up to an hour of fills; fires (30 s clusters) differ from I-61 sets.
No scheduled task or loop owned by this thread.
