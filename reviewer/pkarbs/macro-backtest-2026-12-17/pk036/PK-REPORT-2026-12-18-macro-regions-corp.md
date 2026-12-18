# PK-036: macro pickoff, every region plus corporate KPI markets, no $ cap (18 Dec 2026)

**Checked against Nick's brief: on track.** Brief: "PK's best remaining lead is picking off stale prices at macro releases... assuming they are not complete bullshit too." This report replaces PK-035 (sent back by Nick for skipping non-US regions, for an unexplained event count, and for leaving out corporate KPI markets).

## 0. What changed from PK-035, and the answer
**Answer (L 2 s, no cap, valid-release events, 6 Jun 2025 to 10 Dec 2026 = 553 calendar days, in-sample, public-tape floor, own latency unmeasured):**
- All groups together (US 105 + central banks 39 + non-US macro 46 + corporate 55 = **245 valid events**): **$129.7 per calendar day on slack depth ($71,743 total, $293 per valid event)**, **$195.1 on the full 30 s ladder ($107,879)**, $143.4 on the 2 s ladder, **$73.8 on stale prices only (2 s ladder, price at or below 0.80)**. PK-035 (US + 8 central banks only) was $115.3 / $174.4 / $124.4 / $60.0, reproduced exactly here.
- So the new groups add **+$14.4 per day on slack depth**: non-US macro +$6.8, corporate +$7.6 (corporate is $1.7 KPI lines + $5.9 "beat earnings" lines). Central banks that were not scored before (RBI, Bank of Korea, Bank of Japan, PBoC, Brazil Copom, 36 events) add **$0**: not one of them has a trade burst at its clock time.
- **The Fed decision of 29 Jul 2026 is 40.7% of the $115.3 slack-depth figure ($25,933 of $63,772) and 36.1% of the new $129.7 ($25,933 of $71,743).** On the ladder it is 33.3% / 29.7% ($32,075). Without it: $68.4 (PK-035 set) / $82.8 (all groups) per day on slack depth. Without the top 5 events: $67.0 slack, $107.9 ladder, $53.7 stale-only. Without the top 10: $54.3 slack, $87.7 ladder.
- **Verdict on $100/day:** it is reached on slack depth and on both ladder definitions at 2 s and 5 s delay ($121.9 slack at 5 s), is not reached at 15 s ($40.4 slack, $80.3 ladder) or 60 s ($13.3, $16.8), and is not reached on the stale-price-only floor ($73.8). Without the Fed event it needs the ladder. It is **not measured**: depth is inferred from public prints, and our own delay L is unknown.
- **Confidence 6/10** (end of report).

## 1. Spec, quoted, and each parameter
Nick (via Duet, 18 Dec 14:34Z, as relayed by the channel session): "Every region with recorded markets, each on its own line"; event count (PK-025 had 105 macro and PK-026 108 central-bank events; PK-035 has 144): explain or fix with a reconciliation table; give the share of the $115/day from the 29 Jul 2026 Fed event. Standing spec from the PK-035 run (relayed 18 Dec 14:33Z, "Send it"): no fixed cap, size each trade to recorded depth at our own price, $ per event and per calendar day, delays 2/5/15/60 s, overlap check, say why a $1,000 cap gave only $39. Nick, 18 Dec 14:48Z: "and the damned corporate KPIs markets which I have now mentioned at least 4x" and "it is EXACTLY the same model". Scope note to this thread: Polymarket markets on company-reported figures; release clock = company press release or 8-K timestamp; $ per event and per calendar day by company and KPI type; add to the combined total and check overlap.

| Parameter | Value used | Mark |
|---|---|---|
| Entry rule, winner pick, fees, burst-valid test | identical code (uncapped.py, macro_bt.py, base commit eb179661bb, PK-031 commit 743f511149) | as typed ("EXACTLY the same model") |
| Cap | none (cap ladder in PK-035 report section 5 still holds) | as typed |
| Depth | at our own price: A slack (taker shares at <= entry+0.02 in 30 s), B own-token ask ladder 30 s, B2 ladder 2 s, B3 ladder 2 s at price <= 0.80 | as typed |
| Delays | 2, 5, 15, 60 s | as typed |
| Period | 6 Jun 2025 to 10 Dec 2026, 553 calendar days (denominator for every $ per day) | as typed |
| Regions | every region with Polymarket markets found (section 3), each on its own line | as typed |
| Corporate | all closed company-figure events with an 8-K Item 2.02 timestamp (section 4) | as typed |
| Release clock, non-US | agency standing clock or IT calendar, date = Gamma endDate, NOT date-checked per release | as typed (clock written before looking at tapes) |
| Release clock, corporate | EDGAR 8-K acceptanceDateTime nearest the endDate (+-2 days); press-release wire time was not available | **changed**: 8-K, not press release (the brief allowed either) |
No parameter is "changed" against the as-typed model except the corporate clock source. The as-typed set reproduces PK-035 to the dollar, so no rerun was needed first.

## 2. Reconciliation: 105 / 108 / 144 (no gap, three different statuses)
| Step | US macro (PK-025) | Central banks, official clock (PK-026) | Total |
|---|---|---|---|
| Events on the Polymarket event map with an agency/IT clock (closed) | 167 with a rule time | 108 (FOMC 48, ECB 13, Bank of Canada 11, BoE 10, Banxico 8, RBA 8, RBNZ 7, SNB 3; RBI 5 and Bank of Korea 8 excluded as nominal clock) | |
| Scored (has a resolved binary market with a tape) | 167 | 105 (3 lack one: 1 FOMC, 2 ECB) | 272 |
| **Valid (burst test: >= 5 trades in the 60 s after R and 3x the prior 120 s)** | **105** | **39** | **144** |
The "105" and "108" Nick quoted are different things (105 = US valid; 108 = central-bank events mapped), which PK-035 added as 105 + 39 = 144 valid. Nothing was double counted: 0 shared condition ids, 0 shared slugs (section 6).
This run adds: SARB 6 scored (found by Gamma search; not on the event map), non-US macro 107 scored / 46 valid, RBI/BoK/BoJ/PBoC/Copom 36 scored / 0 valid, corporate 1,713 scored / 55 valid. Total scored 2,134 (in period), valid 245.

## 3. Every region, each on its own line (valid events, L 2 s, no cap; $ total over 553 days, $ per calendar day)
| Region / line | Scored | Valid | With fills | B ladder $ (per day) | A slack $ (per day) | B3 stale-only $ (per day) | B per day at L 5 / 15 / 60 s |
|---|---|---|---|---|---|---|---|
| US CPI / prices / eggs / PPI | 80 | 41 | 41 | 23,674 (42.8) | 12,875 (23.3) | 9,904 (17.9) | 41.7 / 27.9 / 3.5 |
| US jobs / unemployment / claims | 41 | 28 | 28 | 16,061 (29.0) | 10,656 (19.3) | 10,990 (19.9) | 29.0 / 17.1 / 0.5 |
| US PCE / GDP / durables | 19 | 12 | 11 | 4,832 (8.7) | 3,144 (5.7) | 3,474 (6.3) | 8.7 / 4.2 / 0.0 |
| US ISM / JOLTS / sentiment / other | 27 | 24 | 24 | 5,839 (10.6) | 5,085 (9.2) | 2,637 (4.8) | 3.3 / 0.8 / 0.5 |
| Fed (FOMC decision, dissent) | 47 | 14 | 13 | 41,154 (74.4) | 28,934 (52.3) | 2,876 (5.2) | 74.6 / 18.7 / 9.5 |
| RBNZ | 7 | 2 | 1 | 3,701 (6.7) | 2,043 (3.7) | 3,121 (5.6) | 6.7 / 0.0 / 0.0 |
| Banxico | 8 | 6 | 4 | 515 (0.9) | 438 (0.8) | 188 (0.3) | 0.9 / 0.0 / 0.0 |
| Bank of Canada | 11 | 6 | 2 | 461 (0.8) | 412 (0.7) | 0 | 0.2 / 0.0 / 0.0 |
| RBA | 8 | 3 | 3 | 170 (0.3) | 168 (0.3) | 0 | 0.3 / 0.0 / 0.0 |
| Bank of England | 10 | 4 | 1 | 19 (0.0) | 17 (0.0) | 0 | 0.0 / 0.0 / 0.0 |
| ECB | 11 | 3 | 0 | 0 | 0 | 0 | 0 |
| SNB | 3 | 1 | 0 | 0 | 0 | 0 | 0 |
| SARB (South Africa) | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **NON-US MACRO** | | | | | | | |
| UK (ONS inflation, GDP, unemployment) | 15 | 9 | 7 | 1,498 (2.7) | 279 (0.5) | 1,263 (2.3) | 2.7 / 0.0 / 0.0 |
| China (NBS) | 24 | 5 | 5 | 1,252 (2.3) | 779 (1.4) | 658 (1.2) | 2.3 / 0.8 / 0.0 |
| Japan (inflation, GDP, unemployment) | 7 | 4 | 4 | 1,223 (2.2) | 1,052 (1.9) | 884 (1.6) | 0.8 / 0.7 / 0.2 |
| Argentina (INDEC) | 17 | 8 | 8 | 731 (1.3) | 633 (1.1) | 451 (0.8) | 1.3 / 1.4 / 2.1 |
| Brazil (IBGE) | 6 | 2 | 2 | 350 (0.6) | 187 (0.3) | 296 (0.5) | 0.0 / 0.0 / 0.0 |
| Mexico (INEGI) | 6 | 4 | 4 | 279 (0.5) | 222 (0.4) | 144 (0.3) | 0.5 / 0.0 / 0.0 |
| Eurozone / Germany (Eurostat, Destatis) | 14 | 4 | 4 | 269 (0.5) | 228 (0.4) | 154 (0.3) | 0.4 / 0.0 / 0.0 |
| Canada (StatCan inflation, unemployment) | 12 | 10 | 9 | 396 (0.7) | 396 (0.7) | 89 (0.2) | 0.2 / 0.0 / 0.0 |
| South Korea (KOSTAT, BoK GDP) | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| India (unemployment, nominal clock) | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **NOMINAL-CLOCK CENTRAL BANKS (revisit of RBI and Bank of Korea, plus BoJ, PBoC, Copom)** | | | | | | | |
| Reserve Bank of India | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bank of Korea | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| Bank of Japan | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| PBoC (LPR) | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| Brazil Copom | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
Sources: pk036/report36_out.txt (per-region block), pk036/per_event_L2.csv (every scored event with R, valid flag, fills, A/B/B2/B3 $ and stake), run PK-036-20261218.
**RBI and Bank of Korea, revisited:** the clocks are conventions (10:00 IST, 10:00 KST) and the IT file says so. 0 of 13 events show a trade burst at the clock (RBI 0 of 5, BoK 0 of 8), and 1 BoK event has a burst before the clock. The densest 5-minute trading window in these tapes sits days to weeks from the nominal time (diagnostic from the tape, not a usable clock). Same for BoJ (0 of 9), PBoC (0 of 4), Copom (0 of 10, 3 with a burst before the nominal clock). These markets trade in thin, slow books and do not reprice in a burst at the announcement, so there is no stale price to pick off on this tape.
**Regions with Polymarket markets that this run could not score, and why** (Gamma search, saved as pk036/region_search_2026-12-18.json):
- Australia (ABS CPI, unemployment, GDP): **no Polymarket markets found** (queries "Australia unemployment/inflation/GDP/CPI", "ABS Australia" return only RBA decisions, scored above). France, Italy, Spain, Switzerland, Norway, Sweden, Turkey: no macro markets found either.
- India annual inflation 2026, Japan core CPI 2026, South Korea annual inflation 2026: annual aggregates that are still open: no single release time.
- Colombia (8 events), Israel (8), Russia (7), Chile (2) central banks: no release-time source (not in IT's calendar); 25 events NOT scored. Fed and other multi-meeting aggregate markets (26 closed): no single R.
- Non-US clocks for Argentina, Brazil, Mexico, South Korea, Canada/UK unemployment, Japan and Eurozone unemployment, India are standing agency clocks written before the run, not checked per release date; the burst test is what keeps a wrong date out (it did: e.g. South Korea 0 of 4, Brazil 2 of 6).
- Corporate and every other group: see sections 4 and 6.

## 4. Corporate KPI and earnings markets (same model, R = EDGAR 8-K Item 2.02 acceptance time)
Universe: 1,941 closed company-figure events on the event map (tags earnings, kpis); 1,713 have an 8-K timestamp and a tape (1,468 "beat quarterly earnings" lines, 245 KPI lines); 227 have no timestamp source (below). The 8-K acceptance time was a median of 0.9 h before Gamma's endDate (10th to 90th percentile: 2.5 h before to 0.5 h after).
| KPI type | Scored | Valid | With fills | B ladder $ (per day) | A slack $ (per day) | $ per valid event (B) |
|---|---|---|---|---|---|---|
| "Beat quarterly earnings" (EPS) | 1,468 | 23 | 17 | 4,455 (8.1) | 3,249 (5.9) | 194 |
| Revenue / growth / margin lines | 154 | 22 | 18 | 807 (1.5) | 757 (1.4) | 37 |
| Other KPI | 42 | 8 | 7 | 133 (0.2) | 128 (0.2) | 17 |
| Orders / trips / rides / bookings | 10 | 1 | 1 | 62 (0.1) | 62 (0.1) | 62 |
| Same-store / comparable sales | 27 | 1 | 0 | 0 | 0 | 0 |
| Deliveries / shipments / production | 12 | 0 | 0 | 0 | 0 | 0 |
| **All corporate** | 1,713 | 55 | 43 | 5,456 (9.9) | 4,196 (7.6) | 99 |
By company (37 of 409 companies scored have at least one valid event; B ladder $ total over valid events, valid events): Harley-Davidson $1,235 (1), JPMorgan $1,207 (2), S&P Global $591 (2), Robinhood $463 (1), Visa $362 (4), Papa John's $335 (1), Alphabet $296 (8), TripAdvisor $277 (1), Qualcomm $106 (1), Allstate $87 (1), PayPal $75 (1), GE Vernova $62 (1). The full list is in per_event_L2.csv (region "CORP EPS beat" / "CORP KPI").
**Why only 55 of 1,713 are valid, and why this is a floor on timing.** For 294 corporate events the trade burst happens BEFORE the 8-K acceptance time (the press release goes out first, the 8-K is filed minutes later), so the clock R is late and the event fails the burst test. A press-release wire timestamp (Business Wire, PR Newswire, GlobeNewswire, each company's IR page) would fix R for those; it was not available here. The result for corporate is therefore a lower bound on how many events qualify, not on $ per event. Next step with an owner: PK to source wire timestamps for the 294 (IT/Prime to pull the wire RSS if PK writes the parser).
**Gate 1 flag, "beat earnings" lines ($8.1/day B, $5.9 A):** the winning token is the resolved outcome. For a "beat" line that means we would have to compare the printed EPS to the market's own consensus source within 2 s, and that source is not recorded. The KPI lines ("above __") compare a printed number to a stated threshold, which is cleaner. Total ex "beat" lines: $123.9 slack / $187.0 ladder per day (n=222 valid events).
**Companies with no timestamp source (227 events):** 63 foreign filers that file 6-K with no item codes (Alibaba, Anheuser-Busch InBev, ARM, TSMC, PDD, Grab, Infosys, BP, Wix, eToro, and 9 others; list in nor_corp.json); 93 events where the company filed no Item 2.02 8-K within 2 days of the market end date (open or non-earnings markets, e.g. Apple foldable iPhone, Costco membership fees); 71 events where the company could not be identified from the title or is not in the SEC ticker list (Tesla deliveries, MicroStrategy purchases, NVIDIA, Spotify, Uber, DoorDash, Meta, Roku, Getty, Electronic Arts, Bed Bath & Beyond and others). Tesla deliveries are not an 8-K at all (company press release / website): no EDGAR clock.

## 5. Why depth, not cap, limits the old figure
Unchanged from PK-035 section 5 ($1,000 cap gave $39.0 per calendar day on slack depth, US only; median US market holds $135 to $179; the cap binds in 56% of US filled markets at $200, 18% at $1,000, 1.6% at $10,000). New this run: stake needed for the combined 245-event set at L 2 s is $401,719 on slack depth and $611,148 on the ladder (return per $ staked 17.9% and 17.7%), 214 of 245 events with at least one fill. Cap $200 on all groups: US $19.0, central banks $4.7, non-US macro $3.9, corporate $3.2 = **$30.8 per calendar day** (PK-025/026 floor extended).

## 6. Overlap check, all groups (L 2 s, valid events with fills)
| Pair | Shared condition ids | Shared event slugs | Fill pairs within 1 hour | Shared fill days |
|---|---|---|---|---|
| US x central banks (official) | 0 | 0 | 0 | 0 |
| US x non-US macro | 0 | 0 | 4 | 7 |
| US x corporate | 0 | 0 | 0 | 7 |
| Central banks x non-US macro | 0 | 0 | 0 | 1 |
| Central banks x corporate | 0 | 0 | 0 | 4 |
| Non-US macro x corporate | 0 | 0 | 0 | 4 |
| Nominal-clock central banks x any | 0 | 0 | 0 | 0 |
No market or event is in two groups, so the combined figure is a sum with no double count. 4 US/non-US fill pairs fall within the same hour: a single system could act on both, but capital and attention are shared on those days.

## 7. Fragility and decay
- Day-clustered bootstrap (500 draws), all groups, ladder: L 2 s 5th to 95th percentile **$115 to $314**, median $185; L 5 s $104 to $302; L 15 s $53 to $112; L 60 s $6 to $32. Slack depth at L 2 s: $70 to $228, median $122. The bootstrap covers sampling only, not the depth and latency assumptions.
- Date split (6 Jun 2025 to 8 Mar 2026 vs 9 Mar to 10 Dec 2026), ladder, L 2 s: first half 72 valid events, $115.5 per day; second half 173 valid events, $274.7 per day. The second half contains the 29 Jul 2026 Fed event and more events; this is **not a decay result** (PK's earlier t1t2 run found the later half 39% lower, a different test), and a holdout was not run.
- Fee at the conservative 0.05 x p x (1-p): $125.6 slack / $188.9 ladder per day (vs $129.7 / $195.1).

## 8. Gates (Nick's four)
1. No post-entry information in the entry rule: unchanged by design (winner picked from the public number at R + L). Sizing uses prints up to 30 s after entry, hence B2/B3. **Open for the "beat earnings" lines** (consensus source not recorded, section 4).
2. Executable ask with fees and depth: fees included; depth inferred from public prints, no recorded books for these releases (Prime's books start 24 Nov 2026 and cover earnings markets only). Taker side assumed.
3. Enough events: US 105 valid and central banks 39 valid are enough for the layer; 8 of 12 central banks have too few valid events to stand alone; non-US macro 46 valid is borderline per region (Canada 10, UK 9, Argentina 8, others 0 to 5); corporate 55 valid.
4. Register: PK-035 marked REPLACED by PK-036; PK-036 added (pk.md).

## 9. What this does not show
Our own latency L (assumed known number at R + 2 s; the 10 Dec BLS poll got HTTP 503 on 50 of 54 polls). Competing takers (median first print 8 s after R in PK-028). The 1 s taker delay on these markets. Price impact of our own order. In-sample, one pass, no holdout. Standing non-US clocks not date-checked. Corporate R from 8-K, late for 294 events. **Not claimed: any of this is a proven edge.** Recorded books at 5 to 8 releases (IT) and a measured L (Prime) are what would move the confidence to 9.

## 10. Sources
Code (committed with this report): reviewer/pkarbs/macro-backtest-2026-12-17/pk036/ build_list.py, edgar_filings.py, gen_pull.py, pk036.py, report36.py, test_pk036.py (7 tests pass; includes planted wrong-token, early-trade, price-cap and burst-before-release cases); depends on uncapped.py and macro_bt.py at 743f511149. Outputs: pk036/out36.json.gz (every event, mode and delay), per_event_L2.csv, report36_out.txt, list_nonus.json, list_extra.json, list_corp.json, nor_nonus.json, nor_corp.json, region_search_2026-12-18.json. Inputs: Gamma /events tag pull (macro-indicators, kpis, economic-policy, fed, fed-rates, inflation, jobs, gdp, economy, earnings; closed, end >= 1 Jun 2025), Gamma public-search, data-api v2/trades per condition (pulled 18 Dec 14:55 to 15:05Z), SEC EDGAR submissions API (8-K Item 2.02, pulled 18 Dec ~15:00Z), IT calendar central_bank_decisions_20250606_20261210.csv (48f19d0505). Run ID: PK-036-20261218. Raw tapes (125 MB) are not committed; gen_pull.py re-pulls them.

**Confidence 6/10.** What passes: the as-typed set reproduces PK-035 to the dollar, the 105/108/144 gap is explained, regions and overlap are measured, the code has tests that can fail. What holds it below 9: depth is inferred from public prints (slack $129.7 vs ladder $195.1 vs stale-only $73.8 per day), our latency is unmeasured, a third of the number is one Fed event, non-US clocks are not date-checked, and corporate release times are 8-K not wire. To reach 9: recorded books around 5 to 8 releases (IT), a measured L (Prime), wire timestamps for the 294 late-clock corporate events (PK, parser).
