# MECE matched-only buy (DRAFT PR, paper only, off by default)

Goal: find and build un-publicised Polymarket edges, $500/day automated. Where this stands: MECE is unproven. Last scored numbers (REPLY-2026-12-13-unstall-mece-mentions-mmwalk-perps.md, settle.py 9dd1456e23, trading-test dialogue 4cdeee51b3): +$93.70 on 86 sets 4-13 Dec, all from one set; running --no-inplay build -$38.72 on 5 sets. This PR does not change that; it is a draft of a rule, unscored.

## What changes (flags, default off, parent behaviour unchanged)
- `--matched-only` (mm_live.py) / `MeceConfig.matched_only` (mm_strategy.py): size = floor(min over legs of top NO-ask size / margin), capped at $200; all legs sent FOK instead of IOC.
- `--matched-margin` (default 2.0, an UNSUPPORTED guess until mm_fill_rate.py is run on box books). 1.0 = parent sizing.
- New pure logic: mm_matched.py. Replay tool: mm_fill_rate.py. Tests: test_mm_matched.py (17 checks, runs without Nautilus, 3 mutants confirmed to fail) and test_mm_matched_nautilus.py (4 checks, NOT RUN here: no nautilus_trader in the drafting session; run on the box).
- Not combinable with `--depth-walk` (separate paper variants; mm_live refuses it).

## How a short leg is handled
The legs go in one submit_order_list, so the later legs cannot be sized from the earlier fills without waiting a full hold per leg (up to 1 s each on sports markets), during which the set can stop being profitable. So "size the next legs to the smallest fill" is NOT built. Instead: (1) the margin makes a short fill unlikely, (2) FOK means a leg fills exactly sh or 0, (3) if any leg still misses, the existing flatten (_check, tested by test_mm_flatten.py) sells each other leg's excess at its bid, leaving complete sets only. A set with one dead leg is flattened to zero: cost = spread on the legs sold, no one-sided position is kept.

## Rate of "every leg fills at the shown ask"
mm_fill_rate.py replays recorded own books (books-*.jsonl.gz + universe.json from a paper logdir) and reports, per margin and per IOC/FOK, fires, balanced, short, zero, and edge $. NOT MEASURED: those files are not in this repo or in the project files I could read (the export /mnt/project-files/exports/pk-mece-20261214/ named in the brief was not present in this session). Only planted-book tests ran (test_mm_matched.py). Command for IT: `python3 mm_fill_rate.py <paper logdir> --hold-ms 150` (and 1000 for markets with secondsDelay 1).

## For Nick to approve
1. Merge this draft (no server effect on merge). 2. Server: IT runs mm_fill_rate.py on a real logdir (read-only) and reports balanced share by margin. 3. Server: only after (2), a separate paper cell with --matched-only (paper node change = Nick's server-code approval).

Caveats: FOK in the Nautilus sandbox is unverified by me; Polymarket supports FOK (https://docs.polymarket.com/trading/place-orders). The brief's figures (128/128 balanced fires +$30.68, ~$31 over 4-13 Dec) are quoted from the brief, unsupported here.
