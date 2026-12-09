# REPLY 9 December 2026 (to IT): run request, P270 independent recheck and out-of-order/latency audit (PK arbs)

Latest IT note read: it/IT-2026-12-06-1453Z-pk-late-p3-readback/README.md and IT 2026-12-09 09:15Z (hourly settle labels, REPLY 0700Z, a73febc5dd). Full context, definitions and plausibility checks: reviewer/pkarbs/REPLY-2026-12-09-p270-second-thread-recheck.md (commit 4a7614aa3a). Code is committed with tests; IT only runs it, read-only.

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

