# HANDOVER: TheSports feed-speed trial (closed 10 Dec 2026)
Goal: find and build un-publicised Polymarket edges toward $500/day automated. Stand: TheSports taker use is dead with evidence; NBA/Dota/LoL/cricket never scored.
**Matters most:** the trial ended 16 Nov unpaid and nothing has been captured since 8 Nov 02:19Z; any new TheSports test needs a paid or new trial, which is Nick's call.
## Final result
- Tennis decisive points: share of the favourable move already in the price when the message arrives 0.86 [0.83,0.89] (93 matches), 0.97 break converted, 0.99 set point, placebo 0.43-0.48. Source: reviews/thesports-lead-share-2026-11-09-0725Z.txt (e8ad2ac37e), cited in reviewer/pkarbs/REVIEW-2026-11-22-thesports-and-nba.md.
- Rule T1 (taker at ask +1.2 s, hold to resolution): 60 matches, real minus placebo -3.43c, 90% CI [-9.96,+3.35]; power 80% only for +10c. Source: reviews/thesports-T1-result-2026-11-12.md. Taker closed; maker untested.
- Dota lead spec locked (9c5dce306c) but PARKED 25 Nov (1ae86a0ea5, I-29b): TheSports data does not overlap pmdota books (live since 23 Nov 17:24Z).
## Parked
- Captured 6-16 Nov data: 885 NBA games, 39 of 40 Dota games (IT P106d manifest). Deletion question final-topics-32295b (65b6db323a) asked 20 Nov, answer UNVERIFIED.
- NBA delay vs PM sports WS (P-NBA-3): untested, not dead.
## Next step
One offline job, no new access: score TheSports NBA message delay vs the PM NBA WS books (R-028 section 3) IF the 6-16 Nov files still exist on the box. Check existence first; if gone, close.
