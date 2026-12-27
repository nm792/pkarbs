SPEC GATE HEADER  (spec id: PK-ODDIN-1  date: 16 Dec 2026  author: PK arbs thread, Claude Sonnet 5.5)
G1 No future info. Event = a change in Oddin's de-vigged home probability of at least 3 points versus that match's previous row; decision at the row's timestamp + L + the market's 1.0 s delay uses only books at or before that time. Planted check: feeds/test_oddin_vs_pm_score.py (this commit): no lead FAILS (d_mid 0.000c), planted +8c lead PASSES, PM moving 5 s BEFORE the odds row FAILS (d_mid -4.000c).
G2 Executable price. Own-token ask ladder walked to $200, exit at +15 s on own bids, taker fee 0.05*p*(1-p) per share both sides, $2,000/day cap, 12 levels. Scorer feeds/oddin_vs_pm_score.py on the unchanged P982 machinery (ps_p270_recheck.py 19f37628ee). Any last-trade or mid figure = SCREEN.
G3 Recorded-data count. Qualifying events from Oddin: 0 (no data yet). Minimum 100 kept events and 30 matches before any verdict; fewer = UNPROVEN. Count >= minimum? NO: this is a data request and a scorer, no verdict.
G4 Register and documents. Register read: PK-009, PK-012, PK-013. New OPEN lines PK-019 (Oddin odds feed), PK-020 (TheSports and PandaScore January updates). Supersedes: none.
Confidence 0-10: 6   Units and sample size on every figure: yes

# What we ask Sean (Oddin / Runestone) to send, and how we will size it (16 Dec 2026)

**Goal:** find and build an automated, un-publicised edge worth $500/day; here, decide whether Oddin's CS2 and Dota 2 odds feed lets a taker (not a market maker) beat the Polymarket price by more than the feed costs.
**Where we stand (measured):** nothing on Oddin exists yet. Closest evidence: PandaScore's CS2 kill feed does not beat the own-token book (P982, 9 Dec; d_mid +0.09c, 95% -0.02 to +0.20, 3,655 events, 45 matches, 21-25 Nov; executable -$18.86 per $200 trade; register PK-012). That is a different feed; an odds feed is a faster, priced-in signal and may do better or worse. Source for Oddin facts: Nick's call notes 16 Dec (UNVERIFIED, hearsay, not a document).
**Matters most:** the cost floor. USD 25,000 per month is about $833/day (30 days), and our size cap is $2,000/day deployed. Netting $833/day on a fully deployed $2,000 needs +41.7% per $ per day, every day. So even a real lead only pays if the cap is lifted or per-trade returns are very large; this is a sizing question first, a feed question second.

## 1. Exactly what we need in the logs
- **Odds file (one row per odds update, all updates, not only large ones):** match_id (Oddin's) and a PandaScore or HLTV match id if they have it; game (cs2 or dota2); home and away team names exactly as published; **timestamp the update was sent by Oddin, UTC, millisecond precision (or better), and the timestamp it was delivered to the client if different**; decimal odds home and away for the match-winner market, and for map-winner markets (map number); the Oddin feed's own latency to the client in ms if known; market status (open, suspended) rows too, because a suspension is a signal.
- **Polymarket side: NOT asked of Sean (Nick 16 Dec 11:11-11:13Z).** We pull Polymarket book depth ourselves; see section 4. Sean sends Oddin's own odds log only.
- **Matches (historical):** at least 30 matches and 100 odds-driven events per game title; more is better. Mixed tiers (not only finals), and **all matches in the period, not a selected set**; say how the example matches were chosen. A period of at least 14 consecutive days, with dates, and the list of Oddin-covered and not-covered PM matches in the same period (so the 55% coverage is measured).
- **Not needed:** raw data feed, player-level fields, credentials. Nothing to sign.
- **Cannot work with:** a sample of the best moments only, books at 1-minute resolution, a mid or last-trade price instead of ladders, a timestamp without a stated clock.

## 2. How we size it when the logs arrive (no scoring before data)
Scorer: feeds/oddin_vs_pm_score.py (tests pass). Per game title and for both together:
1. d_mid (own-token mid change over 15 s) against 20 event-free placebo draws per match; bar fixed now: d_mid >= 0.3c, 95% lower bound above 0, above the placebo range, executable net per share above 0.
2. Executable result: $ per trade and per match, net of fee both sides, at the real ladder, with fill share; subsets: spread <= 1c, full fill, events by type.
3. Months: $ per match x matches per month (input N, stated with its source; never assumed), against the floor: break-even net per match = 25,000 / N. Also the cap view: $ per day at $2,000/day cap versus $833/day.
4. Price: max(USD 25,000, 20% of revenue) per month: for our revenue R the cost is max(25,000, 0.2 R); net = R - cost. We need R above $25,000 per month before any net, and R about $58,000 for $33,000 net.
5. Gates: G1 to G4 above; independent audit of every pass before it is relayed; no lock without a sourced cost table.

## 3. Coverage (what fraction of PM CS2 and Dota matches this can reach)
- Oddin covers about 55% of CS2 and Dota 2 matches (Nick's call notes; UNVERIFIED). The other 45% is with Grid, so it is not reachable here.
- From our own captures (P268 inventory, 13 Nov to 4 Dec, 21 days): PandaScore listed 357 CS2 and 144 Dota matches; 77 of the 357 CS2 matches had a Polymarket market found by team names; 46 had own-token books (the CS2 book recorder ran 21-25 Nov only). So our captures cannot give the share of PM matches Oddin covers, nor the PM match count per month. Order of magnitude only: 45 paired CS2 matches in 4 days (21-25 Nov) is about 11 a day; if that held, about 340 a month and about 185 at 55% coverage. UNSUPPORTED extrapolation (one window, recorder coverage unknown). At 185 matches a month the floor needs +$135 net per match, executable; P982's CS2 kill signal made -$18.86 per $200 trade. Dota has no paired books.
- A Gamma scan of Polymarket CS2 and Dota match markets per month, with Oddin's covered-match list from Sean, would settle N. Owner: PK (scan), Sean (list).

## 4. Open lines (register)
PK-019 Oddin odds feed for Polymarket (CS2, Dota 2, about 55% of matches; USD 25K per month or 20% of revenue, whichever is higher; richer USD 100K feed not for sale yet): OPEN, UNPROVEN, waiting on Sean's logs. PK-020 January 2027 product updates from TheSports and PandaScore: OPEN, nothing to evaluate until released; PandaScore's open points are the message counter and event id, and cancelled-match practice (STRATEGY row 9).
Confidence 6/10. Not verified: every Oddin fact (hearsay), the PM match count per month, whether Sean's timestamps share a clock with PM books. To reach 9: Sean's logs, a Gamma match count, and the clock statement.

## 4. Request list for Oddin (historical) and where the Polymarket depth comes from (16 Dec, Nick 11:13Z: historical matches; we pull book depth ourselves)
**Ask Sean for the odds log (fields in section 1) for these periods, chosen where we hold or can get Polymarket books:**
- A. **CS2, 21 Nov 09:00Z to 25 Nov 09:00Z 2026**, every match in that window (our own-token books exist for 46 PandaScore-paired matches: P268 inventory, it/IT-2026-12-09-1445Z-P982-p270-recheck/inventory_parity.json; PK-012). Tournaments in our capture then: PGL Major stages 1-3 (tier s), CCT Europe, NODWIN Clutch, Stake Ranked, ESL Challenger League (it/.../ps_tour_map.json, 357 matches 13 Nov-4 Dec, 168 tournaments unresolved on HTTP 429). The match-by-match PandaScore ids and names for the 46 are on Prime (UNVERIFIED here); we will intersect after Sean names his covered list.
- B. **Dota 2, same window**: no paired books in our capture (144 Dota matches listed, none scored), so Dota depends on the archives below.
- C. **Any CS2 or Dota 2 match from 20 Mar 2026 onward, only if Oddpool books are confirmed (below)**, all matches over 14+ consecutive days, with Oddin's covered and not-covered list.
- Ask for map-winner and match-winner markets, suspensions, ms timestamps with the clock named.

**Past Polymarket book depth (nothing bought, nothing sent to IT):**
| Source | Range | Depth, step | Cost | Status |
|---|---|---|---|---|
| Our pmcs2 recorder, Prime /mnt/HC_Volume_107257520/pkarbs/pmcs2 | 21 Nov 09Z-25 Nov 09Z (books hours 95; 19-21 Nov and after 25 Nov missing/stopped) | own-token book, full ladder in old recorder (P982 used it); change-driven rows, not fixed 1 s | already paid; disk | measured in P982; IT to confirm files still on disk |
| Polymarket /v2/prices-history (docs.polymarket.com Data API overview) | 1 min raw for at least 7 days; 5 min at least 60 days; 30 min at least 90 days; 3 h from Jul 2026; 12 h all history | PRICE only, no ladder | free | docs read 16 Dec; cannot give depth |
| Polymarket /book | now only | full ladder | free | not history |
| Oddpool free tier | historical book snapshots listed from 20 Mar 2026 | levels and step UNKNOWN | free tier listed; paid unknown | search-result claim; docs host blocked here; IT to test (order ask 11 in 00-RUN-ORDER-PK-release-recording-2026-12-16.md) |
| PolyOrderBooks free tier | 7 days, crypto-focused | unknown | free | not useful for past esports |
| HF dataset trentmkelly/polymarket_historical_data | about 5 min stream | not ladders | free | UNVERIFIED |
Conclusion: Polymarket itself keeps no historical ladders, so top-10-level depth at 1 s exists only where someone recorded live. For past matches that is our 21-25 Nov CS2 window (levels stored: old recorder all, slim recorder 3) and, unverified, Oddpool. Everything else needs recording from now on. A draft IT recording order is kept in /home/user, NOT sent: see /mnt/project-files/oddin/DRAFT-NOT-SENT-IT-recording-order-pm-cs2-dota-2026-12-16.md.
