# REPLY 3 Dec 2026: MECE re-score, pre-game vs in-play (Nick "yes", 15:25Z)

1. Goal: find and build un-publicised edges, target $500/day automated, paper first.
2. Where we stand: MECE paper P&L is -$108.27 on 31 sets (30 Nov-3 Dec), not +$245.18 (INSIGHTS I-61, a374fce23a, settle.py 9dd1456e23). This thread has NOT re-scored the split yet: the fills.csv, decisions.jsonl, universe.json and books-*.jsonl.gz live only on Prime, and no copy is in the pkarbs repo or the project files folder. So there is no pre-game vs in-play number in this REPLY. Any such number would be unsupported.
3. Most important item: one read-only run on Prime (command below) produces the split and all three variants in one go. Code and planted test are committed; nothing else is needed from Nick.

## Delivered (offline, tested)
- `reviewer/pkarbs/paper-score/mece_rescore.py` + `test_mece_rescore.py` (PASS 17 checks; planted 3-set case with independent cash accounting; mutation checks: SELL-as-buy and a shifted in-play boundary both make it FAIL). settle.py test still PASS 5.
- Per MECE fire (one set): phase PREGAME / INPLAY / UNKNOWN (UNKNOWN = no gamma start time; never folded into pre-game), legs filled, balanced or not, shares sold at flatten, settled P&L with SELL as sell, OPEN if any leg is unsettled, zero_fill_legs when decisions.jsonl shows a leg that never filled.
- Variants (filters on realised fires; a filter only drops fires):
  - A: no in-play buys (keep PREGAME).
  - B: all legs end equal. HINDSIGHT upper bound, not tradable; shown only to bound what fixing uneven fills could be worth.
  - C: tradable depth rule from recorded books: keep a fire only if at decision time each leg's own ask depth at or below its limit is at least k times shares and the leg's book has been unchanged for at least `age` seconds. Grid k 1,2,3 and age 0,5,30. YES and NO books are separate; each NO token is priced from its own asks.
- Why C: the strategy already sizes shares to the smallest top-of-book size, so uneven fills come from the book moving during the 250 ms insert latency; a depth margin or a book-age margin is the observable fix. B and C together say whether it works.

## Run needed on Prime (read-only, no server code change)
```
cd <pkarbs checkout at reviewer c39c48163a or later>/reviewer/pkarbs/paper-score
python3 mece_rescore.py --fills <logdir>/fills.csv,<logdir>/fills-prev-*.csv --decisions <logdir>/decisions.jsonl,<logdir>/decisions-prev-*.jsonl --universe <logdir>/universe.json --books '<logdir>/books-*.jsonl.gz' --detail > mece_rescore_out.txt
```
Pass one fills file per run (never two hourly copies of one run). Fills lost to the 2 Dec ~16Z and 3 Dec ~07Z restarts cannot be recovered; the output counts only fires present in the files, so say in the report which runs are covered. Variant C needs decisions, universe and books from the SAME run as the fills; runs before f46130b866 (14:10Z 3 Dec) have no books, so C will be built on the post-14:10Z node only and will be small. A and B work on every run.

## Honest limits
- The earlier 31-set figure came from hourly copies with missing fills; the re-score may differ.
- C will have few sets for days. Verdict rule set now: A or C counts only if it raises settled P&L AND the dropped fires carry the loss (so it is not just fewer trades), on at least 20 kept sets; otherwise label UNPROVEN. MECE stays a stack-layer candidate: a positive small edge is not discarded for missing $200/day.
- Deploy of any rule goes to Reviewer as a NEEDS-NICK row; none proposed yet.

Confidence 8/10 that the code does what it says (tested, mutation-checked, but not yet run on real Nautilus CSV columns: ts column is read from ts_last then ts_init, UNVERIFIED on a real file). Confidence 3/10 on any claim about which fix works, because no real re-score exists yet. To reach 9: the Prime run output above.
