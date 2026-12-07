# HANDOVER: signal-pipeline thread (7 Dec 2026, R-096)
Goal: find and build un-publicised edges, bar $200/day per strategy on the CI lower bound. Measured standing: NO measured-depth $/day figure exists for any late-resolving family; everything from this thread is a FLOOR or UNPROVEN.
The single item that matters: per-market taker hold (P-HOLD-1) is built and tested but NOT applied to ll_live.py; Reviewer must apply it, then IT restarts nodes.

## State
- Late-resolving scan (R-036 item 1): delivered as FLOOR (print-capped). Code pipeline/late_pull.py, late_leader.py, refresh_events.py. Docs pipeline/R036/. Prime rerun of late_pull+late_leader (IT row 23 Nov) status unknown; OPEN-ITEMS row 6 stays OPEN until 20 decision-time book events per top-10 family.
- Resolving-books recorder (P127/P134): built, preflight, lock, health, one-sided book handling, 16 tests. Pinned sha256 053e6c5640a5ffb8 (resolving_books.py), repo commit 131c2c6200. Running on Prime: UNVERIFIED (no IT read seen).
- wti-15m Nautilus spec v2: pipeline/R036/NAUTILUS-SPEC-wti15m-2026-11-24.md (b0a1391014). Daily stock cells nvda/tsla/whitehouse/rklb UNPROVEN.
- /v2/trades condition assertion (R-080): 403eaaac R-080, 62 tests pass.
## Open items
1. P-HOLD-1 hold patch: commit d3ba84d6a2 on claude/project-thread-o5rbz8. pipeline/forward/hold_rule.py (itode 150 ms, sd x 1000 ms, else 0; raises on failed read or both flags), pipeline/tests/test_hold_rule.py (5 pass, mutant checked), patch steps in pipeline/forward/HOLD-PATCH-ll_live.md. ll_live.py (Reviewer file) NOT edited. Needs: Reviewer applies, one node per hold (--only-hold 150 for wti and 28 itode series; 0 for btc/eth/xrp/bnb/hype/spx dailies), IT restarts. whitehouse-daily-tweets itode unread.
2. Tweet/post-count Nautilus spec, promised 25 Nov (INBOX P-R086-1): not delivered by this thread.
3. Reconcile Reviewer I-59 (P3 survivors COIN/MSFT/silver daily, ~$55/day SIM) with scan data: not done, not requested.
## Next step
Reviewer applies HOLD-PATCH; IT posts resolving-books preflight+health read and the Prime rerun CSV; then a new owner writes the final late-resolving table from late_leader_families.csv.
Confidence 8/10: SHAs and states are from this thread's record; Prime state unverified.
