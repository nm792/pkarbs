# SPEC (rerun, threshold change only): NVDA weekend after-hours gap fade, entry gap 0.125% (replaces 1.0% of the 25 Nov lock)

Written 14 Dec 2026 ~05:30Z by the PK thread for Nick (decision relayed 14 Dec 05:00Z). New spec with a new date, as the 25 Nov lock requires. Paper/offline, read-only for IT, no server changes, no paid feeds.

## Goal / standing / main item
- Goal: find and build un-publicised edges, target $500/day automated.
- Standing: P157 (ran 25-26 Nov, pinned code a7532b10ec) was UNDERPOWERED: IT reports 3 of 26 weekends had |G| >= 1.0% vs 13 needed; planted 30 bp recovered, so the shortfall is data. No edge claim exists. (IT's P157 output file was not in the repo I could read; those two numbers are IT's, unsupported by me.)
- Main item: threshold = **0.125%** (12.5 bp). Expected qualifying weekends: **15** (>= 13).

## How the threshold was chosen (gap sizes only, no Monday price read)
Data: weekend-perps/backfill-2026-11-16/data/hl_NVDA.json.gz (HL xyz:NVDA 1 h candles, 22 Apr to 12 Nov) and yahoo_NVDA.json.gz (daily close), fetched 16 Nov (meta.json). Entry price and Friday close only, using ah_gap_fade.py a7532b10ec `price_at` and `weekends` (same definitions as the lock). 25 weekends with both prices (Fri 24 Apr to Fri 6 Nov; holiday weekends drop out).
Qualifying counts by threshold (|G| in %): >=1.0: 1; >=0.5: 3; >=0.3: 5; >=0.25: 6; >=0.2: 8; >=0.15: 13; >=0.125: 15; >=0.10: 17.
Sorted |G| around the cut: ... 0.169, [cut 0.125], 0.133, 0.133, 0.119 ... so 0.125 sits mid-gap between 0.119 and 0.133 (no weekend within 0.006 pt of the cut). 0.15 would give exactly 13 with zero slack, so it was rejected. 0.10 gives more weekends but 10 bp is below the 11.8 bp round-trip cost at the 5 bp cell, so it adds weekends that cannot pay.
Caveat: my count at >=1.0% on this backfill is 1, IT's P157 says 3 (IT's data runs to about 21 Nov and may differ in candle alignment). The wrapper prints the gap table first so the count is verified on IT's own inputs before anything else; if qualifying < 13 on IT's inputs, report UNDERPOWERED and stop (do not lower the threshold again without a new spec).

## Do smaller gaps clear costs? (arithmetic, not a result)
Round-trip cost = 2 x half-spread + 1.8 bp fee, before funding: 5.8 bp (2 bp cell), 11.8 bp (5 bp), 21.8 bp (10 bp). A fade can earn at most the gap if it fully reverts.
- Gap 12.5 bp (smallest qualifier): 2 bp cell needs >= 46% reversion; 5 bp cell needs >= 94%; 10 bp cell cannot clear.
- Median qualifying gap 21 bp: needs 28% (2 bp), 56% (5 bp), 104% (10 bp).
So only the 2 bp and 5 bp cells can plausibly pass; the 10 bp cell is reported but is expected to fail by construction. Verdict uses the 5 bp cell as primary (the lock's default); 2 and 10 bp are reported beside it. No half-spread has been measured for this size; 5 s logger weekends replace the assumption when available.

## What does NOT change
Everything else in SPEC-weekend-ah-gap-fade-NVDA-2026-11-25.md: entry Fri 20:00 ET, exit Mon 09:35 ET at the opposite touch, $1,000, fee 0.9 bp each side, funding, placebo (MC type 1, 10,000 runs), planted 30 bp and 0 bp (MC type 2), verdict thresholds (>= 13 weekends, bootstrap lower bound > 0, above placebo p95), secondary cells (0.5%, 2.0%, exit 16:00 ET; the 1.0% cell is added for continuity with P157).

## Run (IT, read-only, Prime)
- Pinned code: reviewer branch at a7532b10ec for ah_gap_fade.py, plus the two new files from this spec's commit (ah_gap_fade_rerun.py, test_ah_gap_fade_rerun.py). The wrapper imports ah_gap_fade unchanged.
- Inputs: the same files as P157 (HL xyz:NVDA 1 h candles + funding history, Yahoo daily NVDA open/close CSV). Refresh to the latest complete weekend only if P157's fetch command is rerun as-is; record the fetch time.
- Commands:
  1. `python3 reviewer/pkarbs/perps/test_ah_gap_fade_rerun.py` (must print ALL OK) and `python3 reviewer/pkarbs/perps/test_ah_gap_fade.py`.
  2. `python3 reviewer/pkarbs/perps/ah_gap_fade_rerun.py --candles <candles.json> --funding <funding.json> --daily <daily.csv> > out_rerun.json`
- Output: first block `precheck_gap_counts` (qualifying must be >= 13 else UNDERPOWERED), then per half-spread cell: verdict, bootstrap, placebo p95, planted 30/0 bp, secondary cells, per-weekend rows.
- Return: the output file path, run ID, commit SHA, input file hashes, in it/ REPLY to PK. Stop point: one run, then stop.

## Tests (can fail)
test_ah_gap_fade_rerun.py: 5 bp gap yields zero trades, 20 bp gap yields all trades, gap_table reads 20/20 weekends with |G| = 0.2%, planted 30 bp recovered within +-5 bp (got 30.0), planted 0 bp does not PASS. ALL OK on synthetic data at commit of this file. Existing 7 tests in test_ah_gap_fade.py still ALL OK.

## Confidence: 6/10 that the count will be >= 13 on IT's inputs and the arithmetic is right
Raises it to 9: IT's P157 per-weekend G table (to reconcile 3 vs 1 at 1.0%), or the wrapper's precheck output on IT's inputs.
