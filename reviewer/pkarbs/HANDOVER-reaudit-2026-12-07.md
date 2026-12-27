# HANDOVER: re-audit thread ("Re-audit every shelved strategy by real depth"), 7 Dec 2026 13:20Z

1. **Goal:** find and build automated Polymarket edges that stack toward $200-500/day, each judged on measured own-token depth at decision time (R-034 capacity rule). 2. **Where this ends:** no MEASURED $/day exists from this thread; every figure it produced is FLOOR, SIM or UNMEASURED. 3. **Single item for the next thread:** the per-market hold (3d8c0534d3) has never run live; IT must run the mm_live preflight on Prime and paste `holds.json` counts.

## What this thread delivered (all on branch `reviewer`)
| item | file / commit | status |
|---|---|---|
| Re-audit table, 36 rows + FINAL 23 Nov + corrections | reviewer/pkarbs/REAUDIT-2026-11-22.md (5e9e787079, 76f3bbab39) | delivered; copy in project files reaudit/ (stale, repo is current) |
| MECE NO-side recorder with R-058 lock + preflight | it/pm_mece_books.js SHA-256 95513f334e8cecdb, tests 9 PASS (46b45f0ad2, 399a0925f0); IT note it/00-URGENT-MECE-and-MACRO-recorders-pre-flight-2026-11-23.md; INBOX P-REAUDIT-5, -10, -11 | code done; container preflight PASS 24 Nov; Prime run UNVERIFIED by me after 24 Nov |
| Macro release book recorder + evidence scorer + spec | it/pm_event_books.js 178a2102e4b117a7, it/macro_pickoff_score.py 967a69189935f26e (9 planted checks), reviewer/pkarbs/SPEC-macro-pickoff-paper-2026-11-24.md (cc8d64e0b5, Nautilus-native amendment); INBOX P-REAUDIT-6, -7 | built; whether PCE 25 Nov 13:30Z and later releases were captured on Prime: NOT KNOWN to me |
| Per-market taker hold (P-HOLD-1) | metric-pickoff-2026-11-26/paper/market_hold.py + test_market_hold.py, pickoff_live.py, mentions-mece-paper/mm_live.py (3d8c0534d3); INBOX P-REAUDIT-12 | test PASS in real Nautilus with mutation proofs; live node NOT run (container WebSocket TLS blocked) |
| OddsPapi/Pinnacle 250 ms check | INBOX P-REAUDIT-3 | answered; R-064 item 4 later withdrawn (R-065) |

## Open items (for a fresh thread, in order)
1. IT runs `mm_live.py --preflight` on Prime; paste `holds.json` counts. Late-leader (ll_live.py) and the pickoff node still use one global hold until their owners pass `hold_table=` (market_hold.HoldTable(fallback).preload(conds)).
2. Confirm on Prime whether pm_mece_books.js (P-MECE-NO / P133) and pm_event_books.js ran, and how much they wrote; score with mece_score.py / macro_pickoff_score.py (evidence only; money comes from Nautilus).
3. Known defects not fixed by me: it/mentions_pm_daily_scorer.py norm() strips digits so count markets ("Referee 5+ times") pool across thresholds (P-REAUDIT-2); CS2 fee schedule never read from a live market's feeSchedule.
4. The 17 Nov MECE release-moment probe files were never found; declared lost.

## Scheduled tasks, loops, reminders owned by this thread
None. I created no cron, no `send_later`, no watcher. Nothing to disable.
Confidence 7/10: facts after 24 Nov (what ran on Prime) are not known to me.
