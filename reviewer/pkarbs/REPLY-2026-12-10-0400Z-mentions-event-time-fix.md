# REPLY 10 Dec 2026 ~04:00Z: mentions event-time fix, re-score, gated backtest (PK, from the "Fix mentions event timing" thread)

**Goal:** find and build un-publicised edges, automated, target $500/day.
**Where mentions stands (measured):** the fix is built and tested (code 2e8e878bb0). Of the paper loss, **-$3,912.69 of -$4,126.51 came from buys made at or after the true event start**. The frozen first-hour rule, run as a backtest with the gate, is **+$1,378.67 over 161 days (floor, print-based)**, so it survives. It is a stack layer worth about $7-9/day, not stand-alone.
**Single item that matters most:** the paper node never tested the frozen rule. It started after the listings, so its listing slots were missed. Every fill came from T-based slots (T-24h, T-6h, "during") anchored on the market end date, and those are the slots that bought after the event had started. The backtest and the paper node were testing different rules.

## 1. Real event times (rules text, not Gamma startTime)
Parsed from each market's Gamma `description` (US Eastern converted with zoneinfo): code `reviewer/pkarbs/mentions-mece-paper/mm_event_time.py`, tests `test_mm_event_time.py` (2e8e878bb0). Gamma `startTime` is a listing time (it says 18:00Z for the keynote the rules put at 2:00 PM ET = 19:00Z), so it is not used.
| Event (Gamma event id) | Rules-text time | UTC start |
|---|---|---|
| Jensen GTC DC keynote (1450805) | 1 Dec 2:00 PM ET | 1 Dec 19:00Z |
| Jensen Senate hearing (1475352) | 3 Dec 10:00 AM ET | 3 Dec 15:00Z |
| Salesforce earnings call (1437585) | 2 Dec 5:00 PM ET | 2 Dec 22:00Z |
| Trump Christmas Tree Lighting (1496783) | 3 Dec, no clock time | 3 Dec 05:00Z (00:00 ET, conservative; time NOT known) |
| Trump "in November" (1274341), a period market | 1 Nov 12:00 AM ET to 30 Nov 11:59 PM ET | 1 Nov 04:00Z to 1 Dec 04:59Z |
No parsable date = no buy (fails closed). 177 of 497 markets since 2 Jul have a date but no clock time; they use 00:00 ET, which can block a legitimate pre-event buy.
Not found: official schedule or video timestamps for the tree lighting (needs a source, not guessed). Webb PR 203 word times (8 events) were not used: they give when words were said, which matters only for the later nowcast idea, not for the start gate.

## 2. Gate in code (default OFF, not deployed)
`mm_strategy.MentionsStrategy`: new config `event_gate`, `decide()` logs BLOCKED when now is not before the start; `mm_live.py --event-gate`; `it/mentions_pm_ws_paper.py` universe now carries the rules text (`desc`). On the Jensen keynote the gate drops 61 of 89 decision slots (89 -> 28). Tests: mm_event_time 13 checks PASS, test_mm_timeleft 9 PASS, test_mm_core 13 PASS, ws_paper 34 of 34 PASS. Nautilus is not installed in this container, so test_mm_nautilus / strategy-level tests were NOT run here.

## 3. Re-score of the paper fills (before vs after real event start)
Run: `reviewer/pkarbs/mentions-event-time-2026-12-10/rescore_event_time.py` -> `rescore_out.json`, commit 2e8e878bb0. Inputs: `fills_raw.json` (MENTIONS-* order rows with filled_qty > 0, from trading-test branch `dialogue`, `dialogue/from_agent/pkarbs/hourly/mm-2026*-fills.csv`, every git version 30 Nov-3 Dec, deduped by client_order_id), `gamma_markets.json` (read 10 Dec). P&L = (payout - avg_px) x filled_qty - commission, hold to resolution.
| Bucket | Fills | Cost | P&L | Wins |
|---|---|---|---|---|
| All | 256 | $4,831.50 | **-$4,126.51** | 3 |
| At or after true event start (gate blocks) | 248 | $4,021.11 | **-$3,912.69** | 1 |
| Before event start (gate allows) | 8 | $810.39 | -$213.82 | 2 |
By event: Jensen keynote 116 fills, 113 after start, **-$2,774.86** (all 113 were 2-8 h after the 19:00Z start, i.e. the keynote was over and the words were known). Salesforce 9 fills, all after the 22:00Z start, -$451.53. Trump "in November" 123 fills -$748.63 (reproduces I-54 exactly; a period market, already inside its window, so it is blocked by the start rule and was separately the time-left problem). Tree lighting 3 fills +$62.33 (time unknown, scored as blocked). Senate hearing 5 fills, all before the 15:00Z start (3 Dec 04:59Z, T-24h slot), -$19.24, 2 wins.
**So the timing flaw explains about 95% of the loss ($3,912.69 of $4,126.51); the Jensen keynote alone is 67%.** The 8 allowed fills lost $213.82 on only 2 decision times, which is too small to say anything about the rule.
**Does not reconcile:** STRATEGY.md says -$3,783.27 on 242 fills; I get -$4,126.51 on 256 order rows (difference -$343.24, 14 rows). Cause not established (could be the hourly copies including a run the earlier reconcile dropped, or a commission treatment). Unsupported until the Prime fills files are compared row by row. The Trump-November subset matches I-54 to the cent, and the 3 tree-lighting fills match the +$62.33 in STRATEGY.md.

## 4. Backtest with the fix, and depth
Run: `it/mentions_pm_gated_backtest.py` (+ test, 4 checks PASS) -> `gated_2026-07-02.json`, commit 2e8e878bb0; freeze 2026-07-02, asof 10 Dec 03:3xZ, 497 events, $200 per bet, $2,000/day cap, frozen rule (first-hour first qualifying print, 10c edge), fills = own-token BUY prints before the event start.
| Variant | Bets | Net | $/day | Cost | Bets at $200 cap |
|---|---|---|---|---|---|
| Ungated, all 161 d | 182 | $1,387.83 | $8.61 | $2,114.26 | 0 |
| **Gated, all 161 d** | 175 | **$1,378.67** | **$8.56** | $1,962.34 | 0 |
| Ungated, later half | 85 | $544.39 | $6.76 | $982.89 | 0 |
| **Gated, later half** | 85 | **$544.39** | **$6.76** | $982.89 | 0 |
The gate removes only 7 bets (all date-only events, listed 8.8-12.7 h after the 00:00 ET start; worst-case blocks), costing $9.16. The frozen rule enters in the first hour after listing, which is almost always days before the event (median 52.9 h among gated bets; 134 of 175 gated bets listed at least 24 h ahead). By lead: under 6 h, 23 bets -$67.29; 6-24 h, 18 bets +$157.86; 24 h or more, 134 bets +$1,288.17.
(These $/day differ from the +$5 and +$11 quoted earlier because the window and as-of date differ; I cite only this run.)
**Depth at $200 (R-034): NOT measured offline.** The backtest is print-based, a FLOOR: average bet $11.21, none reached $200. Recorded own-token books for the period are on the server only. Existing measurements: Reviewer's ladder read 22 Nov 14:53Z (`reviewer/pkarbs/mentions-depth/README.md`): best own ask level $5-150, all levels $1K-6K per token. Paper fills against real Nautilus books: median fill $8.18, one fill reached $198, and 5 of the 8 pre-start fills were $89-170 (Senate hearing at T-24h). No scaled $/day is given for lack of measured depth.

## 5. Verdict
- **Stand-alone:** about $8.56/day all history, $6.76/day later half (floor). Far from $500. No.
- **Stack layer:** yes, small positive (gated net +$1,378.67 on 175 bets, 103 wins), pending forward proof.
- **What settles it:** run the node with `--event-gate` on events it sees at LISTING (so the listing+0..60 min slots are not missed), with own-token books recorded, until 100 events with a bet (PREREG decision point), then score with the Section 3 script. Decision on deploy is Nick's (server code). Redeploy needs: pull 2e8e878bb0 on Prime, add `--event-gate` to the pk-mm-paper unit and the daily restart script, drop `--no-mentions`. Not done.
- **Also open:** reconcile the 14-row gap in Section 3; find a source for the tree-lighting start time; Trump period markets are blocked by the start rule (the time-left fair `aaf868a1d1` is the separate, untested route for those).

**Confidence: 7/10.** Section 3 and 4 numbers come from the cited runs. Not at 9 because the 242 vs 256 fills gap is unreconciled, depth at $200 is unmeasured, and the tree-lighting start is unknown. To reach 9: Prime fills files to compare row by row, and recorded books for listing-hour windows.
