# REPLY 16 December 2026: P1041 reopened as UNTESTED; what "early half" and "later half" mean (PK arbs)

**Goal:** find and build an automated, un-publicised edge worth $500/day; P1041 asks whether buying cheap YES on earnings-beat markets just after the report beats the ask on real order books. It has never been run on real books.
**Where we stand (measured):** nothing on P1041 has run. Only prints exist: report window D 11-13Z later half +22% to +29% per $ on about 88 to 102 trades (half of 176 to 205; by construction), at the LAST PRINT (rework-20261205/README.md, eb2.py, closed.json 25 Nov pull of 1,610 markets, trade tapes 5 Dec). Register PK-015 (reopened), PK-016 (halves); STRATEGY row 3, INSIGHTS I-68 updated in the same commit. No edge is claimed.
**Matters most:** only one earnings-beat market reports in the next 4 weeks (Micron, 17 Dec 22:00Z nominal). A fair test is a recording problem measured in months, not weeks: see section 2.

## 1. What "later half" means (answer to Nick's question)
- The test takes every market where the last print before a fixed clock time was under 50c (and over 3c and under 97c), sorts those trades by that clock time, which is the report date D, and cuts at the middle trade: first half = early, second half = later. It is a split by date at the median trade, not by market count of the whole file and not by outcome (eb2.py lines 28-29).
- For the evening-before entry (D-1 20Z): 263 trades, 131 early and 132 later, split date 6 May 2026 (README section 2). The whole file runs 29 Sep 2025 to 2 Dec 2026 by market end date (closed.json: 832 markets end before 6 May 2026, 778 on or after). So "early" is about Sep 2025 to 5 May 2026 and "later" is 6 May to the 25 Nov 2026 pull, for the 263 trades.
- Figures by entry cut (README table 1; % per $ at the LAST PRINT, equal $ per trade, after the market's own fee; n = trades under 50c, so each half is n/2 by construction, the half sizes are not printed):

| Entry cut (UTC) | n trades | all | early half | later half | each half about |
|---|---|---|---|---|---|
| D-1 00Z | 213 | +30.5% | +47.7% | +13.4% | 106 and 107 |
| D-1 12Z | 235 | +15.8% | +35.6% | -3.9% | 117 and 118 |
| D-1 20Z | 263 | +15.2% (MC p 0.088) | +37.6% (p 0.012) | -7.0% (p 0.64) | 131 and 132 (printed) |
| D 00Z | 266 | +13.3% | +26.6% | +0.1% | 133 and 133 |
| D 08Z | 273 | +29.7% | +49.2% | +10.4% | 136 and 137 |
| D 11Z | 250 | +51.1% (p 0.0003) | +78.9% | +23.2% (p 0.11) | 125 and 125 |
| D 12-13Z | 176 to 205 | +53% to +55% | +79% to +87% | +22% to +29% | 88 to 102 |

- Split dates for the other cuts are NOT printed (eb2.py prints them only for D-1 20Z and D 11Z; the output was not saved): UNSUPPORTED. Per-cut market counts at the ask: none exist.
- **At the YES ask:** the only figure is PK-004, -22.2% per $ at the 11:00Z report-day cut, 9 Dec, "ask proxy", "105 markets in the later half at the evening-before entry". **I cannot source it, and it contradicts itself:** the 11:00Z cut is the D 11Z row (later half about 125 trades), while 105 "at the evening-before entry" does not match the D-1 20Z later half (132). The method of the "ask proxy" is not in any file I can read. UNSUPPORTED; do not quote it as a result. What can be said without it: the prints are prices people traded at, an ask can sit above the last print, so the print-based +22% to +29% is a SCREEN, not an executable figure (gate G2).

## 2. What recording gives the four gates a fair test
- **Gate 3 arithmetic (estimates, not measurements):** at the print-based qualifying rate of 11% to 13% of markets (176 to 205 of 1,610), 100 trades needs about 790 to 920 markets and 30 trades about 235 to 275. At the recorded sample's 3% to 8% (1 to 3 of 36, UNSUPPORTED count) 100 trades needs 1,200 to 3,600 markets. Supply (closed markets per month, closed.json): Dec 2025 53, Jan 54, Feb 170, Mar 72, Apr 120, May 155, Jun 44, Jul 139, Aug 158, Sep 44, Oct 137, Nov 135.
- So 30 trades is reachable over the Q4 season (mid-Jan to mid-Mar, about 300 markets), 100 is about six months of markets at 11-13%. Nick should decide the bar: 100 trades (the spec) or 30 (the gate default for a per-event unit, with the verdict labelled UNPROVEN-low-n). Not a decision I make; the order below records either way.
- **Next 4 weeks (Gamma tag earnings, closed=false, 16 Dec; p1041-report-window/earnings-open-markets-2026-12-16.json):** one market reports: Micron, endDate 17 Dec 22:00Z (nominal), tokens in the file. Listed but later: AMD 1 Feb, NVDA 23 Feb, CoreWeave 26 Feb 2027. Open but past and unsettled: General Mills (15 Dec 21:00Z), Grab (17 Nov), TBPH (9 Nov): check whether any recorder holds them. Most Q4-season markets are not listed yet; last year's season starts mid-January.
- **What the books must hold (per report):** both tokens, full ladder (at least top 10 levels), one row per book change or at most 1 s apart, R-30 min to R+60 min, secondsDelay stored. The existing P121 recorder is 1 row per minute and cannot resolve a +5 s entry (spec limits). Added to the IT order as items 7-10: it/00-RUN-ORDER-PK-release-recording-2026-12-16.md.
- **Gates for the replay when it runs:** G1 entry at R+300 s from endDate, no outcome argument (20 planted checks); G2 own YES ask, fee, depth to $200; G3 count above; G4 PK-015 and PK-016 written, PK-006 marked partly replaced.

## Next step and owner
IT: answer asks 7-10 of the order (what is recording now, Micron window on 17 Dec, discovery from 12 Jan, counted recovery of the 36). Nick: pick the bar (100 or 30 trades). PK: score only when the count reaches the bar; nothing runs before.
Confidence 7/10. Not verified: PK-004's source and method, the 11-13% qualifying rate as a rate on recorded books, split dates for the cuts other than D-1 20Z, Micron's real release time. To reach 9: PK-004's file, and a counted number from the P121 books.
