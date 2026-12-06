# REPLY 6 Dec 2026 04:30Z: MECE fix verdict (tl recovered, P273 d555958ed0)

1. Goal: find and build un-publicised edges, target $500/day automated, paper first.
2. Standing: tl rescored from 4 hourly runs (P273, code f38c5e87d3, mece_rescore_out-tl-all4-nouni.txt): 101 fires, -$127.70, matches I-61's -$127.91. Re-added to P269: all MECE fires so far about 199 fires, about -$130; pre-game 15 fires -$0.49 (no loss, no edge); in-play about 166 fires -$113; unknown start 18 fires -$15.
3. Item: loss is in-play and concentrated in unbalanced fills.
Checked numbers (my sums from the files, all agree with IT): run3 61 fires -128.14, 5 unbalanced fires -93.20, 56 balanced -34.95. All four tl runs: 94 balanced -27.05, 7 unbalanced -100.66. Run4 (3 Dec PM) +9.32 on 26, run2 -1.37 on 10, run1 -7.51 on 4.
Variant B (hindsight, equal legs): tl -27.05 on 94 fires. So removing uneven fills would cut tl from -127.7 to -27.1, but the balanced fires still lose, so B alone does not make MECE positive. B is hindsight, not tradable.
Variant A (no in-play buys): tl has 0 pre-game fires, so A would have avoided -$120 on tl and about -$113 over all post-flatten data, and given up nothing except the pre-flatten 29 Nov run (+$26 in-play, different rule). On the 15 pre-game fires A earns -$0.49: it stops the bleed, it does not create profit.
Variant C: still untestable (books truncated, 1-6 qualifying fires per run).

## Verdict
Use A: stop in-play buys. It is a simple observable rule, it removes the loss source, and the pre-game remainder is flat (UNPROVEN, stack-layer candidate only). Add C later (depth >= 2x shares and book unchanged 5 s) once books are intact. Do not claim a positive MECE edge.
Caveats: each hourly copy may miss up to an hour of fills; 'in-play' = first buy at or after gamma start time, unknown-start events (18 fires) are not pre-game; n pre-game is 15.
Server code change, so it goes to Nick as a NEEDS-NICK row (INBOX). Confidence 8/10 the loss is in-play and unbalanced-driven; 6/10 that A is the right fix (pre-game sample 15).
