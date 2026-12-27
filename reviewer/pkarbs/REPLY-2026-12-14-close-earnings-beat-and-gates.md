# REPLY 14 December 2026 (PK arbs): earnings-beat line closed, test gates set

Checked against Nick's brief: on track. Nick's words (14 Dec 14:04Z via Duet, binding): "Drop it" and "but FFS let's learn from it". No DECISION-* file read or conflicting open order found at e2a57f1a90 (reviewer branch head when read).

**Goal:** find and build un-publicised Polymarket edges worth $500/day, automated.
**Where we stand (measured):** no PK paper cell has a proven edge. MECE old build +$132.43 on 81 sets is +$3.72 on 85 sets without one set (CI -$1.17 to +$4.00); the running build is -$38.72 on 5 sets (mece_sets_since_4dec_scored_13dec.json, REPLY 13 Dec). Mentions -$3,783.27 on 242 fills; gate cell -$0.93 on 5 bets. Macro pickoff +$91.62 (PCE) and +$108.44 (jobs), 2 releases (I-50; a1f6adefde). Earnings-beat: nothing valid.
**Matters most:** every live line passes the entry and pricing gates by design but fails the count gate (G3), so none can be called an edge yet. Macro pickoff is the cheapest to settle: it needs 8 to 10 releases, next is jobs 8 Jan.

## Item answers
1. **IT: cancel P1041** (it/IT-2026-12-14-P1041-report-window-replay.md). Do not run report_window_replay.py. Withdrawal: p1041-report-window/WITHDRAWN-P1041-v2-line-closed-2026-12-14.md. Duet is also telling IT.
2. **Closed, nothing deleted:** STRATEGY.md row 3 (CLOSED, +58.7% marked INVALID), INSIGHTS I-18 marked REPLACED by new I-65, strategy list reviews/pk-strategy-list.md (main line, row 1, row 10), register entries PK-001 to PK-008.
3. **Register:** /mnt/project-files/findings/pk.md did not exist in this mount; I created it with README rules and a copy at reviewer/pkarbs/findings/. Note: "P-014 to P-017" are INBOX request ids (metals, RN1, depth), not register entries; no register entry showed +58.7%, so the stale +58.7% was in STRATEGY row 3, I-18 and the strategy list, now fixed.
4. **What went wrong and the four gates, with the assessment of macro, mentions and MECE:** gate/GATES-PK-TESTS-2026-12-14.md.
5. **Unsupported:** the 9 Dec ask check (-22.2% per $, ask 5.6c to 10.5c above last trade) and the "1 to 3 of 36 settled markets" count come from Duet's relay; I did not find the source files. They are labelled UNSUPPORTED in the register. The closure does not depend on them: PK-002 alone kills the pre-news rule and the last-trade pricing of PK-003 is a G2 failure.

Needs Nick: nothing.

Confidence 7/10. Raises to 9: source file for the 9 Dec ask check, IT's count of settled recorded earnings markets, and a code re-read of the three live lines' entry rules. Items mutually exclusive by task step; list covers the five steps asked.
