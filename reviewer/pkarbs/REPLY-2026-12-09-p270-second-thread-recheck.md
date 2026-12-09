# REPLY 9 December 2026: second-thread audit of P270 (CS2 kill signal vs Polymarket) and IT run request (PK arbs, thread "Check CS2 kill signal beats Polymarket")

1. **Goal:** find and build an automated, un-publicised edge worth $500/day; here, decide whether PandaScore CS2 kills beat the Polymarket price after the 1 s taker delay and fees, and whether a further PandaScore trial is worth asking for.
2. **Where we stand (measured, not mine):** P270, scorer feeds/ps_kills_vs_pmcs2.py bff7690a15, result it/IT-2026-12-06-0230Z-P269-P270-P268-results/P270-ps-score/result.json (commit 69fb6b40cb), inputs 45 CS2 matches 21-25 Nov, 4,625 kill events: gross -1.96c vs no-edge -2.57c (residual +0.61c), net03 -2.50c (row), -2.41c (state), net05 -2.87c, shuffle p 0.0655, 0 of 45 matches positive after fees, median ask size 121 shares. I have NOT re-run it: the books and samples are on VOL2, not reachable from the cloud. Everything below is code reading plus new committed code; no new result number exists yet.
3. **Matters most:** even if the +0.61c is real information, it is a quarter of the cost of crossing the book (spread 2.57c + fee 0.5-0.9c, entry only; a sale also pays the taker fee, which P270 does not charge). A taker rule on these kills has no route to profit at any $/day. The only open question is whether the 0.61c is information at all, because the metric can manufacture a positive residual with zero information.

## Audit findings (read from code, with line-level reasons)
A. **Spread-decay artefact (new, untested by P270).** gross = bid_exit - ask_entry = d_mid - (spread_entry + spread_exit)/2 exactly. P270 compares gross to -spread_entry, so residual = d_mid + (spread_entry - spread_exit)/2. If makers widen quotes right after a kill and restore them within 15 s, the residual is positive with d_mid = 0. P270 controls (placebo, shift +300 s, swap) have no event-time widening, so none of them can detect it. Planted test in feeds/test_ps_p270_recheck.py: half-spread 2c at entry, 1c at exit, zero price move: P270-style residual reads +1.0c, d_mid reads 0 (the production scorer shows the same +1.0c on that fixture). Whether the real 0.61c is this is UNKNOWN until the run below.
B. Fee on entry only (docstring line 5 of the scorer): exit sale is a taker order, so costs are understated; direction of error makes the result worse, not better.
C. Depth: scorer reads only asks[0].size (median 121 shares, about $60 at p near 0.5), never walks levels, so $200/trade fill and VWAP are not measured. Recheck walks the ladder.
D. 1,096 of 4,625 events (24%) skipped by 'row' (no book row within 5 s of recv+1.5 s); the skip is not random (quiet books). 'state' skips 861.
E. Kills are not split by whether the kill ends the round (round-end price jumps are a different, easier signal); not split by spread or depth.
F. Entry uses the first row AT/AFTER T ('row', primary): it can read a quote after the market already reacted (pessimistic). 'state' (last row at/before T) is the executable view: -2.41c.
G. Out-of-order (PandaScore 7 Dec): scorer counts any alive drop in arrival order; bounds exist in ps_ooo_audit (not yet run).
What I could not break: delay handling (recv + 1.0 + L 0.5), fee formula, token-own-book pricing, cluster-by-match inference, plant gate fix bff7690a15 (tests pass here, 0 failures).

## Code (commit in this branch; tests pass here)
- feeds/ps_p270_recheck.py + feeds/test_ps_p270_recheck.py (16 checks; planted lead, planted spread decay, depth walk, both-side fees, replication vs the scorer 'state' variant on a fixture to 0.01c, planted duplicate kill; two mutants make it fail).
- feeds/ps_ooo_audit.py: audit_match now also returns per-kept-kill flags (`_flags`), excluded from the JSON; its 22 checks still pass.
Independent: re-implements kill detection, market mapping, book lookup, costs; imports nothing from ps_kills_vs_pmcs2. Only --ooo imports ps_ooo_audit/audit_ps_inround for flags and parity.

## Ask for IT (read-only; nothing started, stopped or deleted). Same inputs as P270.
```
python3 -I feeds/test_ps_p270_recheck.py && python3 -I feeds/test_ps_ooo_audit.py && python3 -I feeds/test_ps_tour_map.py
# 1 independent recheck (reads pmcs2 books 21-25 Nov, about 16 min in P270; use the same systemd-run memory cap as P270)
python3 -I feeds/ps_p270_recheck.py /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples /mnt/HC_Volume_107257520/pkarbs/pmcs2 --L 0.5 --delay 1.0 --usd 200 --nplacebo 20 --ooo --out ps_p270_recheck_result.json | tee ps_p270_recheck_result.txt
# 2 out-of-order + latency per tournament over the 357 samples
PANDASCORE_TOKEN="$(<usual token source>)" python3 -I feeds/ps_tour_map.py /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples /tmp/ps_tour_map.json
python3 -I feeds/ps_ooo_audit.py /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples --inventory <P268 inventory.json> --tour-map /tmp/ps_tour_map.json --out ps_ooo_audit_result.json | tee ps_ooo_audit_result.txt
```
Push the four result files to it/ with the commit hash. Plausibility within 15 minutes (kill if not): recheck prints `matches` 45-53, `kept_kills` near 4,625, `replicate_state_15s_net03_top.mean` within 0.1c of -2.414 (else one implementation is wrong: stop and tell me), `kill_parity_with_audit_ps_inround.matches_mismatch` 0, `executable.depth_known_share` > 0 (if 0 the recorder stored top-of-book only and the $200 walk is not measurable: say so), `parity failures: 0` and 357 matches in the ooo audit.
Decision rules fixed now, before the run: the 0.61c counts as information only if `decomposition.d_mid_c` 95% interval excludes the placebo d_mid range AND `residual_split.info_d_mid_c` >= 0.3c; any positive `executable.net_c_per_share_all` or subset with trades >= 200 and 95% interval above 0 is a stack-layer candidate; otherwise the CS2 kill feed is closed as a taker signal.

## Verdict so far (no run yet)
Edge survives: UNKNOWN (code review says the +0.61c is unproven and at most a quarter of the costs). Stand-alone $/day: no supportable positive figure; P270 net03 is -2.50c per share, so $/day at $200/trade is negative. Stack layer: not yet; it would have to be a maker-side filter, which Nick excluded. Trial worth asking PandaScore for: no, unless the run shows d_mid >= 0.3c and a subset with net > 0 at $200 depth.
Confidence 7/10 on the audit findings (read from code and planted fixtures, no real data); 0/10 on any new result number because none exists. To reach 9: the IT run above.
