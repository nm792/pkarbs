# REPLY 6 Dec 2026: MECE re-score read and reconciliation with I-61

1. Goal: find and build un-publicised edges, target $500/day automated, paper first.
2. Standing: IT P269 (69fb6b40cb, code f38c5e87d3, 17 checks PASS) gives 98 fires, -$2.22 settled. I-61 says -$108.27 on 31 sets (a374fce23a). They do NOT reconcile, and the cause is data coverage, not SELL handling (SELL handling is unit-tested in both tools).
3. Item: the logdir that holds the 2 Dec loss, live-20261202-tl, gave 0 fires in P269, as did live-20261203-nm and -nm2. I-61's -$127.91 on 18 sets (2 Dec) came from tl copies. So the largest loss is absent from the re-score. Until IT says why (fills.csv empty, no MECE rows, or ts column unparsed), no verdict on any fix is supportable.

## Per logdir (P269 AB outputs; fires / pnl): 29 Nov 48 / +20.16; 1 Dec 4 / -0.52; 1 Dec b 2 / -1.33; 2 Dec 4 / +12.22; 2 Dec tl 0; 3 Dec nm 0; nm2 0; 4 Dec 33 / -25.31; 5 Dec 7 / -7.44.
- 29 Nov run (+20.16 on 48) predates the flatten rule (2580bcf18b, 1 Dec 06:48Z) so it is a different rule. Post-flatten runs only: -$22.38 on 50 fires.
- Phase split, all runs: pre-game 15 fires -0.49; in-play 67 +6.93 (29 Nov +26.49, 4 Dec -11.83, 5 Dec -7.44: sign flips by day); unknown start 16 -8.66 (non-sport events, gamma has no start time; they are not pre-game).
- Variant A (no in-play) keeps -0.49 and drops +6.93 overall; post-flatten in-play is negative (about -19.8 on 4-5 Dec) but n is small. Not shown to help.
- Variant B (hindsight, equal legs): about +3.1 vs -2.2 all; unbalanced fires cost about $5 in total. Uneven fills are NOT the main driver in the parsed logdirs.
- Variant C: 1+0+1+2+6+4 qualifying fires across runs, books truncated (invalid gzip blocks) with dead zones in 1 Dec b, 2 Dec tl, 4 and 5 Dec; k>=2 keeps nothing on 4-5 Dec. Not testable.
- Different units: I-61 counts sets (strategy ids), P269 counts fires (30 s clusters), so 31 vs 98 differ by definition too.

## Verdict
No fix is supported. Do not pick A or C yet. MECE paper is UNPROVEN, stack-layer candidate only. Next, in order: (1) IT: head -3 and strategy_id counts of fills.csv and every fills-prev-* in live-20261202-tl, live-20261203-nm, nm2, plus the 2 Dec hourly copies used for I-61; (2) rescore tl once parsed; (3) only then re-test A and a depth rule. No deploy proposed.
Confidence 8/10 on the reconciliation diagnosis (missing tl data); 2/10 on any fix verdict.
