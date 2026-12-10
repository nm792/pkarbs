# HANDOVER: PK MECE score, depth and go-live check, 10 Dec 2026 (thread "Get PK MECE ready for live review", 03:28-04:0xZ)
Paper only. Nothing started, stopped or changed. No keys touched. Ask: Nick 03:28:34Z "why is MECE not being correctly scored, tested for depth and being considered for live trading?"
Files: reviewer/pk-mece-golive-20261210/ (score.py, analyse.py, decomp.py, ptest.py, outputs, kf_out.txt, manifest.json).
Inputs: trading-test origin/dialogue 615bfdb89 (03:29Z), dialogue/from_agent/pkarbs/hourly/mm-*fills*.csv (Nautilus fills, 29 Nov-9 Dec, every fills-prev file), settled at each token's own gamma outcome (all 981 MECE fills settled, 0 open). Scorer method = pkarbs reviewer 9dd1456e23 settle.py (SELL signed, sets keyed by file+strategy_id).

## 1. Is +$132.17 right? Yes, as arithmetic. No, as evidence of edge.
- Window 4 Dec 02:11Z to 9 Dec 13:24Z, 245 fires, 17 fills files, code pkarbs 7e60ac38f2 on the 5 Dec logdir (IT P275 read), d87b8decd0 from 9 Dec; the 4 Dec logdir SHA was not checked. Error count in the fills: 41 IOC orders filled as MAKER (KF-04). Reproduced **+$132.17** to the cent. Adding 29 Nov-3 Dec files (58 fires, +$30.65): +$162.82 on 303 fires. D2 walk: -$2.04 on 4.
- Where it comes from (4-9 Dec window, set level):
  - Complete hedged sets (every leg bought, held to settlement): **+$32.26** (132 fires had complete sets). Every clean complete set won, 152/152 over 29 Nov-9 Dec: the arbitrage works, at +$0.26 per fire, 0.53% of cost.
  - Flatten round trips (partial fills sold back at the bid, fees): **-$98.80** (plus -$3.61 late sells).
  - Leftover legs NOT sold and held to settlement: **+$202.32** on 46 positions. Three of them make +$185.89: mex-gua 7 Dec 03:35Z (104 NO at 0.13, +$89.89), epl-eve-ful 6 Dec 15:26Z (+$55.86), fl1-str-lor 5 Dec 20:12Z (+$40.14).
- Why leftovers were held: the node logs a flatten sale, but no SELL fill exists (e.g. mex-gua 03:35:46Z decision "sold leg 0, 104 at bid 0.12", fills show 0 sold). The flatten IOC found no bid and was not retried. That is an unhedged directional bet, not the strategy.
- Only 159 of 303 fires (52%) bought every leg. The rest are leg risk.

## 2. Depth
- Size is set by the smallest top-of-book size across legs, capped at $200. Median fire spent $19.80; 254 of 303 under $50; 14 reached $180+. Median complete fire: 10 sets, $20.67.
- 30 of 789 buy orders filled short of order size (book moved in the 150-250 ms hold). 0 fills above the limit.
- With the recorder books (IT P269 variant C, 5 Dec, mece_rescore.py f38c5e87d3): requiring every leg to show at least the fire's size at decision time kept 6/33 fires on 4 Dec and 4/11 on 5 Dec; requiring the book to be unchanged for 5 s or more kept 0 in every run. The crossings are brief and mostly in-play.
- So capacity is about $20 a fire at top of book, and we have no evidence that more size was there. Deeper levels were not walked (D2 walk had 4 fires).

## 3. Go-live bar and known-faults gate: FAIL
- Test (100,000 runs; null = each held leftover leg wins with probability = price paid; hedged sets and flatten costs are fixed): expected P&L over the window = **-$64.87**; P(total > 0 by luck) = 0.30. The observed leftover gain has p = 0.049, but it comes from a flatten failure, not a written rule, so it can't be a go-live basis (and 3 positions carry it).
- The hedged part can't fail the test because it's riskless, but it earns about +$32 in 5.5 days while legging costs about -$102.
- known_faults_check.py kfc-1.0 (sha16 468aac08ae49b135), --type mece, live fills 4-9 Dec: **GATE FAIL**. KF-04 FAIL (41 IOC remainders filled as MAKER). KF-07 FAIL (hours artefact of a live record). KF-03/05/06/11/17 MISSING (no replay, no books, no units). KF-08/12/13/14/15/16 PASS.
- Gate gap: KF-02 (one-sided leftovers) is N/A for type mece, but leftover legs are this cell's main risk. Suggest adding mece to KF-02's types.

## 4. Card
No card. It does not pass.

## Current state
- Since the 7 Dec --no-inplay restart: 8 fires, -$0.25. Since the 9 Dec 16:22Z no-bid restart: 0 MECE fills ("in-play, no buys" on every event, including week-long tweet-count events whose start is the window start). The cell is running but barely trades.

## Open
1. Flatten sells that don't fill are not retried (leftover held). This is a code fault in mm_live. Fixing it needs Nick's yes.
2. KF-02 should cover type mece.
3. Week-long events (tweet counts) are blocked by --no-inplay for the whole window. Spec question for Nick, not a fault.

Confidence 8/10. P&L reproduced to the cent; decomposition sums to the total within the -$3.61 late-sell residual. Not 9: depth beyond top of book needs Prime's books-*.jsonl.gz, which isn't mirrored.
