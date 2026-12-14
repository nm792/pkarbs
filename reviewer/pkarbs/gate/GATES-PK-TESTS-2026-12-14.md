# PK test gates and the earnings-beat lessons (14 Dec 2026)

Authority: Nick, 14 Dec 14:04Z via Duet: "Drop it" and "but FFS let's learn from it". Gates are STANDING for every PK test before it reaches Nick or IT. Register: findings/pk.md (PK-001 to PK-009). Amended 14 Dec (spec-entry rule, section 5; Nick via Duet: yes, all projects).

## 1. What went wrong (earnings-beat line, 25 Nov to 14 Dec)
a. **Entry used the outcome (25 Nov).** The screen entered 30 min before J, where J is the first trade after which the price stays at or above 97c or at or below 3c. The entry was defined from the result: +58.7% per $ on 278 trades is INVALID (PK-001; rework-20261205/README.md section 1).
b. **Last-trade prices stood in for the ask (5 Dec).** The outcome-free entry gave +15.2% per $ on 263 trades (p 0.088), later half -7.0% (p 0.64). The +22% to +29% report-window figure (176 to 205 trades) was priced at the last trade, a price nobody could buy at (PK-002, PK-003).
c. **A superseding check never reached the documents (9 Dec to 14 Dec).** The ask-priced check (later half negative at every entry time, -22.2% per $ in the report window, ask 5.6c to 10.5c above last trade; carried from Duet, source file not located here, PK-004) was not written into STRATEGY.md row 3, INSIGHTS I-18, or the 14 Dec summary. Row 3 and I-18 still showed +58.7% as the headline, and the strategy list put the report window under row 1 as supporting evidence.
d. **A replay was filed with IT without counting the data (13 to 14 Dec).** P1041 asked for an IT run although only 1 to 3 of 36 settled recorded markets qualify (PK-005, count from Duet, not re-derived). The spec itself said "<100 prints UNPROVEN".

## 2. The four gates (every PK test, in this order)
**G1. No entry rule may use anything known after entry.** Write the entry rule as a function of data timestamped at or before the entry time only. Planted check: shuffle outcomes; a rule that still wins has a leak. Any "J", "first trade after which", "last qualifying minute before event end" style definition fails.
**G2. Score at the executable price from the first test.** Own-token ask (not last trade, not mid), taker fee from the market's feeSchedule, depth walked at the decision size ($200 per trade, $2,000/day cap), the market's own delay. A last-trade-priced figure may be shown only labelled "SCREEN, not executable" and never as a lead.
**G3. Count first.** Before asking IT for any replay or capture, count the recorded markets that meet the rule, from the files. Write the count and the minimum (default 100 qualifying trades, 30 for a per-event unit) into the ask. If the count is below the minimum, do not file; say "cannot decide, needs N more" instead.
**G4. Check the register and update every document on supersession.** Before any test read findings/pk.md. When a result is replaced, in the SAME commit: mark the old register entry REPLACED, and update STRATEGY.md, INSIGHTS.md, the strategy list (reviews/pk-strategy-list.md), any open IT row, and any summary quoting it. No entry means unfinished.
Plus (existing): every figure carries unit and sample size; cite run, file, commit, inputs or label UNSUPPORTED.

## 3. Done today
Closed in STRATEGY.md row 3, INSIGHTS I-18 (new row I-65 added, I-18 marked replaced), strategy list rows 1 and 10, register PK-001 to PK-008, P1041 spec withdrawn (p1041-report-window/WITHDRAWN-P1041-v2-line-closed-2026-12-14.md). IT cancels P1041 (Duet is telling IT; cancellation also stated in REPLY-2026-12-14-close-earnings-beat-and-gates.md). Nothing was deleted.

## 4. Live lines against the gates (evidence as of 14 Dec; pass / fail / unknown)
Figures: unit and sample size stated; "$" = paper dollars, "set" = one MECE basket, "fill" = one paper fill.

| Line | G1 no future info | G2 executable ask, fees, depth | G3 enough recorded markets | G4 register and documents |
|---|---|---|---|---|
| **Macro release pickoff** (STRATEGY row 7) | **PASS by design.** Orders fire on the released number; no post-entry data in the entry (rule in row 7; pickoff_core.py 40 checks, c412453c1e). Not re-audited today | **PASS with a limit.** Nautilus on own-token books, PolymarketFeeModel, 250 ms hold; top 3 levels only, deeper size unseen (I-50, capture_replay.py b3ab5798) | **FAIL.** 2 releases with fills: PCE 25 Nov +$91.62 on $130.80 staked (I-50); jobs 4 Dec +$108.44 on $600.79, 9 of 9 won (a1f6adefde, from strategy list). Stock close -$1.42 on 1 fill (I-52), Swiss vote $0 (I-53). Spec wants 8-10 releases. CPI 10 Dec result NOT FOUND (UNVERIFIED) | **UNKNOWN to FAIL before today:** strategy list row 1 cited the earnings window (+22% to +29%, last-trade) as support; corrected today. No register entry existed for PCE/jobs; PK-008 points here |
| **Mentions** (row 2, frozen 10c rule) | **PASS by design.** q uses only history closed before the event (STRATEGY row 2). Not re-audited | **PASS for the paper node** (own ask, fee 0.01, Nautilus), but **the result fails: -$3,783.27 on 242 fills, 1 won** (30 Nov-3 Dec, reconciled 4 Dec). The backtest +$1,378.67 on 175 bets is a FLOOR, print-based (gated_2026-07-02.json, 2e8e878bb0), G2 not met for that figure | **FAIL.** Gate cell pk-mm-mentions-gate: 5 bets from 1 bet time, -$0.93 (REPLY 13 Dec, dialogue 4cdeee51b3). Stop rule is 100 events or 14 days (24 Dec); it will not reach 100 | **PASS in part:** 3 Dec figure restated to -$3,783.27 after reconciliation (STRATEGY row 2). No register entry before today |
| **MECE buy-all-NO** (row 4) | **PASS by design.** Condition is the sum of own NO asks at one instant; hold to resolution | **PASS in part.** Own asks, fees, hold 150 ms, net 29 ms, depth-walk variant. **But the running code carries a Prime-only no-bid patch (worktree d87b8decd0-nb, content hash 2b38f6c8f6efa229) that is not a commit: code fidelity UNKNOWN** | **FAIL.** Old build (in-play allowed): +$132.43 on 81 sets, but one set is +$89.98; without it +$3.72 on 85 sets, bootstrap 95% CI -$1.17 to +$4.00 (mece_sets_since_4dec_scored_13dec.json, 13 Dec). Running build (--no-inplay): -$38.72 on 5 sets, 1 win. About 30 settled sets needed (reviewer count) | **PASS in part:** the -$178 figure was a broken hourly scorer (bc11d8ae84, KF-12) and the +$245.18 was a SELL-as-buy bug (I-61, 9dd1456e23). Risk: the old-build +$132 is still quoted beside the running build; flagged 13 Dec |

**Reading:** no live line has a proven edge. All three pass G1 and mostly G2 by design; all three fail G3 (not enough settled events yet). G4 was the weak gate; the register now exists. The macro pickoff is the only line where one more release changes the picture cheaply (jobs 8 Jan).

Confidence 7/10 for this file. Raised to 9 by: the source file for PK-004 (the 9 Dec ask check), a re-read of the macro and mentions entry code (I read the strategy rows and results, not the code today), and IT's count of settled recorded earnings markets (PK-005). Items mutually exclusive by line and gate; the list covers the three lines named, not late-WTI/P3 or perps.

## 5. Spec-entry rule (added 14 Dec 2026; Nick via Duet, "yes, all projects")
**Rule.** Every spec for IT opens with the four gates answered, in the header below. **IT refuses any spec whose header is missing or has an unanswered gate** (IT replies "REFUSED: gate header incomplete" in its status row; no run, no capture). Gate 3 must state the recorded-data count (number of qualifying markets or trades, from named files) against the minimum.
**Reviewer check.** Before any spec runs, the Reviewer checks gates 1 and 2 (no look-ahead; executable price with fees and depth) on the spec and its code, and writes PASS or FAIL in a REVIEW or SIGNOFF file in reviewer/. A spec without that Reviewer line does not run.
**Scope.** All projects. This file is PK's copy; the other projects adopt the same header in their own gate files.

### Spec header template (paste at the top of every spec; all four lines required)
```
SPEC GATE HEADER  (spec id: ______  date: ______  author: ______)
G1 No future info. Entry rule is a function of data timestamped <= entry time only. Rule in one line: ______
   Planted check (shuffled outcomes must not win): file ______ commit ______  Result: ______
G2 Executable price. Own-token ask, taker fee (feeSchedule), depth walked at $200/trade, $2,000/day cap, market delay ______ s.
   Scorer file ______ commit ______.  Any last-trade figure labelled "SCREEN, not executable".
G3 Recorded-data count. Qualifying markets/trades: ____ (unit: ______) from files ______, counted by ______ (commit ______).
   Minimum: ____ (default 100 trades or 30 events).  Count >= minimum? YES / NO (if NO, do not file).
G4 Register and documents. Register entries read: PK-___ ... Supersedes: ______ (or "none").
   Documents to update in the same commit: ______
Confidence 0-10: __   Units and sample size on every figure: yes
```
Reviewer line (added by Reviewer, not the author): `G1 PASS/FAIL, G2 PASS/FAIL, checked at commit ______ on ______`.
