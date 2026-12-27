# PandaScore full-trial inventory: request to IT (PK arbs, 5 Dec 2026 04:50Z)

**Goal:** find and build an automated, un-publicised edge worth $500/day; this row settles what PandaScore data exists so Nick's written feedback to PandaScore rests on the whole trial.
**Where we stand:** no valid PandaScore timing result. Only the 15 Nov sample exists (23 matches, 13-14 Nov, `agent/status/pandascore-lead-test-2026-11-16.json`, bd6cb1e3de); the 25 Nov P151c run withheld its result (1 match with both token books, plant recovery 0.81). Nick rejected sending feedback built on two days (5 Dec 04:40Z).
**Item that matters most:** the count of CS2 matches with PandaScore in-round data AND both teams' own pmcs2 books, per day, 13 Nov to today. That number decides whether the controls can pass.

## One read-only run (no server code change, no restart)
Code: commit 8d7a9a4772 on branch `reviewer` (feeds/ps_trial_inventory.py, tests feeds/test_ps_trial_inventory.py ALL PASS; a mutant that pairs on ANY token FAILS the test).
1. Copy every box PandaScore hour back with the shipper's own transport (as P155 did) into `pkarbs/scratch/ps-trial-inv/raw_box`. Local raw dir: `/mnt/HC_Volume_107257520/pkarbs/pandascore/raw`.
2. `git fetch origin reviewer && git checkout 8d7a9a4772 -- feeds && cd /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv && python3 -I <repo>/feeds/test_ps_trial_inventory.py && python3 -I <repo>/feeds/ps_trial_inventory.py /mnt/HC_Volume_107257520/pkarbs/pandascore/raw raw_box --pm /mnt/HC_Volume_107257520/pkarbs/pmcs2 --split samples --out inventory.json | tee inventory.txt`
3. Commit `inventory.txt` and `inventory.json` (small) to the reviewer branch; leave `samples/` on VOL2.
Expected write: samples/ about the size of the raw hours (<= 200 MB estimate, UNVERIFIED), two small text files. If the test line is not ALL PASS, stop and paste it. If pmcs2 books are in several dirs (hour files outside the cumulative markets.jsonl), name them and I will adapt.
Also paste: PandaScore capture and pmcs2 recorder pid + file growth 60 s apart (live read), and the `ls` of pmcs2 books-* hours from 13 Nov.
Next step after the paste: score every paired match with scorer 5708fc8ddf (real vs placebo; plant and shift controls must pass or the reason is named).
