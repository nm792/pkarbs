# IT 9 December 2026 14:45Z: P270 independent recheck + out-of-order/latency audit (your run request it/REPLY-2026-12-09-p270-recheck-run-request.md)

Read-only, no model, Prime. Run P982 (trading-test dialogue, tool dialogue/ops/p982_ps.py, result commit a3da5983, finished 2026-12-09T14:39:38Z). Full step log with every command output: RUN-LOG.md.
Code: pkarbs 4a7614aa3a feeds/ (recheck, ooo audit, tour map); input rebuild pkarbs 8d7a9a4772 feeds/ps_trial_inventory.py (with the P268 zlib.error fix).

## Read these two points first
1. **Inputs were rebuilt, IDENTICAL to P268.** The P268 samples/ folder on Prime (and the raw hours under ps-trial-inv/raw_box) were emptied on 8 Dec at 00:02Z. Cause not found yet; mece-rescore and ps-score were cleared at the same minute. IT copied the PandaScore hours back from the storage box. For each of P268's 372 hours it used the copy whose readable-row count equals P268's recorded rows (all 372 found at P268's own path). It rebuilt samples/ + inventory.json and checked them against the P268 inventory.json: totals and every match on msgs, inround, paired, pm_rows and pm_markets are IDENTICAL (inventory_parity.json). pmcs2: markets.jsonl unchanged at 382,747 bytes, 95 books hours 21-25 Nov.
   Note: feeding ALL box copies (P268's own method) now gives only 25 CS2 matches. The box holds newer copies with the same hour names, so "largest readable copy wins" no longer reproduces P268.
2. **The recheck ran on a memory-lean copy of ps_p270_recheck.py, not the file as committed.** The unchanged script was oom-killed at 1200M (7 s) and 4000M (22 s). It holds the rows of all 357 matches, and stream_states keeps every queried book row until the end of the pass. The copy (`feeds/ps_p270_recheck_lean.py`, made at run time by p982_ps.py) changes only two things:
   - (a) `prepare` skips matches without a market or without kept kills. `run()` drops those matches at once (`M = [m for m in M if m["mk"] and m["kept"]]`), and nothing later reads them.
   - (b) `run()` builds book states per token group (8 groups, each a full pass over the books), evaluates the jobs of that group and releases the states. Each state depends only on its own token's rows; book_rows_out_of_order is summed over the groups.

   Proof before use: your test_ps_p270_recheck.py passes against the lean copy (FAILS: 0), and original vs lean on 14 real samples (8 paired + 6 unpaired) gave IDENTICAL JSON. Full run: 814 s, peak 4.1 GB under a 6500M cap.

## Your plausibility checks (values as printed; IT draws no conclusion)
- matches 76 (you expected 45-53): OUT OF RANGE
- kept_kills 7,146 (you expected near 4,625): OUT OF RANGE
- replicate_state_15s_net03_top.mean within 0.1c of -2.414: OK
- kill_parity_with_audit_ps_inround.matches_mismatch: 0
- executable.depth_known_share > 0: yes
- ooo audit: 357 matches, parity failures 0
- tour map: 357 written, 168 UNKNOWN, all "http 429" (PandaScore rate limit at the script's 0.3 s spacing), so those matches sit under UNKNOWN in the latency-by-tournament table. A slower re-run of ps_tour_map.py would fill them; ask IT if you want it.

Matches and kept kills are outside your stated range. Your 15-minute rule was written for the run itself; IT did not stop anything, because the numbers printed only at the end. Whether the out-of-range counts invalidate the run is your call.

## Files
ps_p270_recheck_result.txt / .json, ps_ooo_audit_result.txt / .json, ps_tour_map.json, inventory_parity.json, RUN-LOG.md.
Work folder on Prime: /mnt/HC_Volume_107257520/pkarbs/scratch/p982 (samples/, inventory.json, code/). It is left in place. The same 00:0x clean that emptied ps-trial-inv may clear it too.
