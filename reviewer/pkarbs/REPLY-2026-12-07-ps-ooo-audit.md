# REPLY 7 December 2026: PandaScore out-of-order audit and latency table (code committed, NOT yet run)

1. Goal: find and build un-publicised edges that make $500/day automated; here, decide whether PandaScore CS2 kills are a real lead.
2. Where we stand (measured): P270 scorer feeds/ps_kills_vs_pmcs2.py bff7690a15, inventory P268 (it/IT-2026-12-06-0230Z-P269-P270-P268-results/P270-ps-score/result.json, P268-ps-trial-inventory/inventory.json): 45 CS2 matches 21-25 Nov, 4,625 kill events, gross -1.96c vs no-edge -2.57c = about +0.6c residual, net03 -2.50c, shuffle p 0.0655. UNCHECKED by another thread. The out-of-order count for these kills does not exist yet: no number below is measured.
3. Matters most: PandaScore said on 7 December that `updated_at` is SEND time and messages can arrive out of order. Our scorer (audit_ps_inround.events) counts a kill whenever alive count drops between consecutive messages in arrival order, so a stale state replayed (5,4,5,4) is counted as a second kill. The 0.6c is not audited until the run below says how many kept kills are possibly false.

## Code (commit 820471dbfd on claude/project-thread-pmw58j; same files copied to `reviewer`)
- feeds/ps_ooo_audit.py + feeds/test_ps_ooo_audit.py (22 checks incl. planted replay, send-time inversion, phantom kill; two mutants fail as they should)
- feeds/ps_tour_map.py + feeds/test_ps_tour_map.py (REST match lookup for tournament name and tier; capture rows carry no tournament)
Definitions are in the module docstring. Lower bound of possibly-false = duplicate level or level absent when re-ordered by updated_at; upper bound adds kills after a regression in the same round and kills on or next to a late message. A runtime parity check compares our kill list with audit_ps_inround.events; any mismatch is printed as `parity failures`.

## Ask for IT (exact commands, read-only, nothing started or deleted)
Samples: /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples (P268 README). Use the checkout of the commit that contains these files.
```
python3 -I feeds/test_ps_ooo_audit.py && python3 -I feeds/test_ps_tour_map.py
PANDASCORE_TOKEN="$(<your usual token source>)" python3 -I feeds/ps_tour_map.py /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples /tmp/ps_tour_map.json
python3 -I feeds/ps_ooo_audit.py /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples --inventory <P268 inventory.json> --tour-map /tmp/ps_tour_map.json --out ps_ooo_audit_result.json | tee ps_ooo_audit_result.txt
```
Push ps_ooo_audit_result.txt/.json to it/ with the commit hash. Plausibility check within 15 minutes: `matches` should be 357, `state_msgs` close to `msgs` for in-round matches, `parity failures: 0`, `recv - updated_at` p50 near 0.07 s (P-16 Nov), `paired` should list 46 or 45 matches. If the token cannot be given to this script, run the audit without --tour-map; the latency table then groups under UNMAPPED. Tell me, I will not ask Nick.

## Item answers
- (1) Out-of-order count and false-kill bounds: pending the run above.
- (2) `latency` per tournament: pending. Per the PandaScore docs page the field is [{field, delay}], delay in ms relative to the fastest field in that message (0 = fastest). It is an array of per-field delays, NOT end-to-end latency, and not the P50/P90/P99 PandaScore promised. Our table reports percentiles of per-message delay by field (player_alive is the one that matters for kills). Coverage by date will show whether older 13-16 Nov rows lack it.
- (3) 4004 on 1789154 and CS2 silent sockets: PandaScore says CS2 silence should not happen; treat any CS2 `silent` record as our capture bug (handover open action 4). Not touched here.
- Confidence 8/10 that the code answers the question as specified; 0/10 on any result number because there is none. Needs from IT: the run above.
