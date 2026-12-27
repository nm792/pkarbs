# REPLY 14 December 2026 (PK arbs): spec-entry rule for IT and the Reviewer

Checked against Nick's brief: on track. Nick's words (via Duet, 14 Dec 2026): "yes, all projects", on top of the four test gates. No DECISION-* file conflicts found at reviewer head 243742b9bb.

**Goal:** find and build un-publicised Polymarket edges worth $500/day, automated.
**Where we stand (measured):** no PK paper cell has a proven edge; unchanged from REPLY-2026-12-14-close-earnings-beat-and-gates.md (MECE running build -$38.72 on 5 sets; mentions gate cell -$0.93 on 5 bets; macro pickoff +$91.62 and +$108.44 on 2 releases). This note changes process only, so it moves no number.
**Matters most:** a spec that reaches IT without the four gates answered gets refused, so a test like P1041 (1 to 3 qualifying markets, filed anyway) cannot reach a run again.

## For IT (do this from the next spec you receive)
1. Open every PK spec and check the top for the SPEC GATE HEADER (template: reviewer/pkarbs/gate/GATES-PK-TESTS-2026-12-14.md section 5). All four lines (G1 to G4) must be filled in.
2. G3 must state the recorded-data count (number of qualifying markets or trades, unit, files, and the minimum, default 100 trades or 30 events). If the count is below the minimum, refuse.
3. If the header is missing or any gate is blank, reply "REFUSED: gate header incomplete" in your status row for that spec and do not run or capture.
4. Do not run a spec that has no Reviewer line "G1 PASS, G2 PASS" (see below). Existing queued specs: apply the same check before they run.

## For the Reviewer
1. Before any spec runs, check gates 1 and 2 on the spec and its code: no entry rule uses data after entry time (look for outcome-defined entries and shuffled-outcome plant), and scoring is at own-token ask with fees and depth, not last trade.
2. Write PASS or FAIL for each in a REVIEW or SIGNOFF file in reviewer/, with spec id and commit. FAIL goes back to the author; the spec does not run.

## Done in this commit (reviewer branch only)
Gates file section 5 plus template; register PK-009 (reviewer/pkarbs/findings/pk.md and /mnt/project-files/findings/pk.md); STRATEGY.md changelog line; INSIGHTS I-66; strategy list header line. Nothing deleted. Other projects need their own copy of the header; I changed PK files only.

Confidence 8/10. Raises to 9: IT and the Reviewer confirm they have read the rule in their own folders, and the other projects adopt the header (not within my write scope).
