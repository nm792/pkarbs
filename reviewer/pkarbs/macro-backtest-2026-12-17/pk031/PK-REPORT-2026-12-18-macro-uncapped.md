# PK-031: macro + central-bank pickoff with no $ cap, sized to tape depth (18 Dec 2026)

**Checked against Nick's brief: on track.** Brief: "PK's best remaining lead is picking off stale prices at macro releases... assuming they are not complete bullshit too." Target $500/day automated. The $19.0/day in PK-025 and $5.7/day in PK-026 came from a $200 cap and US-only scope, so they never tested whether the layer can reach $100/day. This is that test.

## 0. Answer first
- **Reproduced as typed first:** US, $200 cap, slack depth, 105 valid events, 64 release days, 6 Jun 2025 to 10 Dec 2026: +$19.0 / +$16.3 / +$11.0 / +$1.0 per calendar day at L 2 / 5 / 15 / 60 s; $1,000 cap +$39.0 / +$34.3 / +$21.8 / +$1.9. Matches PK-025 (tapes re-pulled today, total within 0.2%). Cap $200 US+central banks combined = **$23.7/day** (CB valid 39 events $4.7).
- **Removing the cap, depth is the limit, and the answer depends on which depth you believe.** US + central banks, burst-valid events, per calendar day (553 days), L 2 s: **$115 (slack depth, PK-022 definition), $174 (full 30 s ladder), $124 (ladder, 2 s window), $60 (ladder, 2 s window, stale prices at or below 0.80 only).** All are floors or ceilings from public prints, in-sample, L unmeasured. So $100/day is reachable on some depth definitions and not on others; on none of them is it "measured".
- **Fragility is the main finding.** One event, Fed decision 29 Jul 2026, is $32,076 of the $96,425 (33%) in the 30 s ladder case. Without the top 5 events the 30 s ladder is $87/day, and the 2 s stale-only case is $40/day; without the top 10, $67 and $26.5.
- **Overlap macro vs central banks: essentially none.** Combined is a sum, not a double count (section 4).
- **Why $1,000 gives $39:** depth. Section 5.
- **Confidence 6/10** (see end).

## 1. What changed from PK-025 / PK-026 (quoted)
PK-025: "cap $200 per market: L 2 s +$10,498 on $42,747 stake (+$19.0 per calendar day) ... cap $1,000: L 2 s +$21,629 on $107,638 (+$39.1 per calendar day)". PK-026: "Official-clock rows only (108 events ... cap $200, L 2 s): +$3,143 on $9,486 stake, 33 events with fills = +$5.7 per calendar day ... cap $1,000 L 2 s +$6,723 = +$12.2."
Nick's rerun spec (relayed 18 Dec 14:33Z, "Send it"): 1. no fixed cap, size each trade to recorded depth at our price, $ per event and per calendar day; 2. every region with recorded markets, each on its own line; 3. overlap check, so the combined figure is real; 4. why a $1,000 cap gives only $39 and whether depth is the limit.

| Parameter | PK-025 / PK-026 | This report | Mark |
|---|---|---|---|
| Entry rule | first taker BUY of resolved-winning token at/after R+L, price <= 0.97, winner picked from the number public at R+L (gate 1) | same code path (macro_bt.entry, cb_bt) | as typed |
| Delay L | 2, 5, 15, 60 s | 2, 5, 15, 60 s | as typed |
| Period | 6 Jun 2025 to 10 Dec 2026, 553 calendar days | same | as typed |
| US event set | 105 burst-valid (167 scored) | same 105 (reproduced) | as typed |
| CB event set | official-clock 108 (excl. RBI 5, Bank of Korea 8), valid 39 | same | as typed |
| Cap per market | $200, then $1,000 | none, plus a cap ladder $200 to $10,000 | **changed (as ordered)** |
| Depth rule | taker shares at <= entry+0.02 within 30 s, priced at entry | A: same, cap removed. B: each print at its own price, cheapest first (own-token ask ladder) | **changed (as ordered)** |
| Regions | US; CB separately | US by type, CB by bank, overlap | added (as ordered) |
| Fee | feeSchedule rate x p(1-p), plus a 0.05 column | same | as typed |
Because the as-typed result reproduces first, the changed rows are reported on top of it, not instead of it.

## 2. Results, valid-R events (burst test: >=5 prints in 60 s after R and 3x the prior 120 s; 105 US + 39 CB = 144 events)
$ per calendar day (US + central banks = sum), total $ on stake, $ per event, events with fills. Fee-rate version; the 0.05 version is about 2 to 3% lower.

| Depth rule | L 2 s | L 5 s | L 15 s | L 60 s |
|---|---|---|---|---|
| A: slack depth, cap off | US 57.4 + CB 57.9 = **115.3** ($63,772 on $352,703; $443/event, 128/144 with fills) | US 51.3 + CB 58.6 = **109.9** ($60,761 on $331,632; $422/event, 111/144 with fills) | US 28.3 + CB 2.8 = **31.1** ($17,217 on $101,735; $120/event, 65/144 with fills) | US 4.1 + CB 8.4 = **12.5** ($6,914 on $17,653; $48/event, 26/144 with fills) |
| B: ladder, 30 s, p<=0.97 | US 91.1 + CB 83.2 = **174.4** ($96,425 on $554,396; $670/event, 128/144 with fills) | US 82.8 + CB 82.8 = **165.5** ($91,539 on $520,549; $636/event, 111/144 with fills) | US 50.0 + CB 18.7 = **68.7** ($37,998 on $234,632; $264/event, 65/144 with fills) | US 4.5 + CB 9.5 = **14.0** ($7,742 on $25,203; $54/event, 26/144 with fills) |
| B2: ladder, 2 s, p<=0.97 | US 72.0 + CB 52.4 = **124.4** ($68,779 on $318,009; $478/event, 128/144 with fills) | US 63.7 + CB 63.1 = **126.7** ($70,086 on $320,607; $487/event, 111/144 with fills) | US 37.9 + CB 8.7 = **46.6** ($25,797 on $127,641; $179/event, 65/144 with fills) | US 1.8 + CB 8.3 = **10.1** ($5,587 on $13,255; $39/event, 26/144 with fills) |
| B3: ladder, 2 s, p<=0.80 (stale only) | US 48.8 + CB 11.2 = **60.0** ($33,189 on $54,526; $230/event, 87/144 with fills) | US 45.9 + CB 11.4 = **57.3** ($31,698 on $50,944; $220/event, 75/144 with fills) | US 24.1 + CB 2.2 = **26.2** ($14,514 on $18,423; $101/event, 45/144 with fills) | US 0.4 + CB 8.2 = **8.6** ($4,779 on $678; $33/event, 10/144 with fills) |
| Baseline PK-025/026: cap $200, slack | US 19.0 + CB 4.7 = **23.7** ($13,096 on $49,294; $91/event, 128/144 with fills) | US 16.3 + CB 4.7 = **20.9** ($11,582 on $41,540; $80/event, 111/144 with fills) | US 11.0 + CB 2.4 = **13.4** ($7,411 on $22,430; $51/event, 65/144 with fills) | US 1.0 + CB 8.3 = **9.3** ($5,122 on $4,047; $36/event, 26/144 with fills) |

Definitions. Baseline = cap $200, slack depth (PK-025 + PK-026 valid). A = slack depth, cap off (taker shares within 30 s of entry at <= entry+0.02, priced at entry). B = every taker BUY of the winner within 30 s of entry at <= 0.97, each at its own print price. B2 = same but only the first 2 s after entry. B3 = B2 and only prices <= 0.80 (a stale quote, not a repriced one). All ALL-event versions are higher: combined all 275 events L 2 s: B $198/day, B2 $144/day (output file uncapped_result.json, keys COMB_all).
Two caveats on what these depths are. Prints are other takers' fills, not our fills: B counts everything the tape sold in the window, so it assumes we would have been first and taken it all (a ceiling on competition, a floor only if the ask really refilled). A and B3 are the cautious ends. Price impact of our own order is not modelled.

Uncertainty, combined valid, L 2 s, B: day-clustered bootstrap (87 release days, 500 draws): 5th to 95th percentile $97 to $282 per calendar day, median $166. L 5 s: $88 to $272. L 15 s: $43 to $98. L 60 s: $3 to $34. The clustering covers sampling, not the assumptions above.
Decay (not tested here, see PK-032): PK found later-half events 39% below first-half in the t1t2 run.

## 3. Every region with recorded markets (valid-R, L 2 s; B = 30 s ladder no cap, B3 = 2 s stale <= 0.80)
| Region | Valid events (fills) | B $ total, $/day | B3 $ total, $/day |
|---|---|---|---|
| US CPI / prices / eggs / PPI | 41 (41) | $23,674, $42.8 | $9,904, $17.9 |
| US jobs / unemployment / claims | 28 (28) | $16,061, $29.0 | $10,990, $19.9 |
| US PCE / GDP / durables | 12 (11) | $4,832, $8.7 | $3,474, $6.3 |
| US ISM / JOLTS / sentiment / other | 24 (24) | $5,839, $10.6 | $2,637, $4.8 |
| Fed (FOMC decision and "how many dissent") | 14 (13) | $41,154, $74.4 | $2,876, $5.2 |
| RBNZ | 2 (1) | $3,701, $6.7 | $3,121, $5.6 |
| Banxico | 6 (4) | $515, $0.9 | $188, $0.3 |
| Bank of Canada | 6 (2) | $461, $0.8 | $0 |
| RBA | 3 (3) | $170, $0.3 | $0 |
| Bank of England | 4 (1) | $19, $0.0 | $0 |
| ECB | 3 (0) | $0 | $0 |
| SNB | 1 (0) | $0 | $0 |
Sum of rows = US $50,406 + CB $46,019 = $96,425 (B). Of the CB total $41,154 is the Fed, and $32,076 of that is the 29 Jul 2026 decision. Fed events with a fill, all (not only valid) = 19 of 48. Other central banks together add $4,866 over 25 valid events.
NOT SCORED, no official clock sourced: non-US macro (67 closed events carry a standing agency clock not checked per date, 35 have none yet; not run here), company KPI and earnings (1,941 closed events, EDGAR time pending), RBI and Bank of Korea (nominal clock, 13 events), Bank of Japan, PBoC. Predict.fun: counted in PK-029, shows no stale depth at releases (thin). Nothing else with recorded markets is omitted that I can see from the event map.

## 4. Overlap, macro vs central banks (L 2 s)
- Same market (condition id) in both sets: 0. Same event slug: 0. CB events within one hour of a US release with fills in both: 0.
- Same calendar day with fills in both: 1 day (30 Jul 2025, FOMC plus a US release): US $50, CB $44 on that day.
- US fill days 76, CB fill days 23. So the combined figure is a sum with no double count. Capital and attention are not shared except on one day.
- What is NOT checked: that our own latency would let one system act on both (they do not coincide, so yes in principle).

## 5. Why $1,000 gives $39: depth (US valid, L 2 s; $ per calendar day)
| Cap per market | US slack A | US ladder B | CB ladder B | Combined B | Share of US filled markets where depth exceeds cap | US $ of depth left above cap |
|---|---|---|---|---|---|---|
| $200 | 19.0 | 29.1 | 10.4 | 39.5 | 56% (172 of 306) | $216,304 |
| $500 | 30.0 | 45.2 | 13.9 | 59.1 | 34% | $176,513 |
| $1,000 | **39.0** | 58.3 | 16.8 | 75.1 | 18% (55) | $138,882 |
| $2,000 | 45.2 | 67.9 | 20.0 | 88.0 | 10% | $100,431 |
| $5,000 | 52.9 | 80.4 | 24.2 | 104.6 | 3% | $43,811 |
| $10,000 | 57.4 | 88.2 | 28.7 | 116.9 | 1.6% | $8,928 |
| none | 57.4 | 91.1 | 83.2 | 174.4 | - | 0 |
- At $1,000 the cap still binds in 18% of US markets (55 of 306); US depth per market in ladder B (L 2 s): median $179, 75th percentile $578, 90th $1,448, max $14,216 (405 filled markets, all events). So yes, depth is the limit, and it is uneven: the median market only holds about $135 (A) to $179 (B), which is why $200 caps that. $39 is the slack-depth number at $1,000; it climbs to $57 uncapped and to $91 on the full ladder.
- CB uncapped jumps from $29 (at $10,000) to $83: that last step is one market (max depth $205,268), the 29 Jul 2026 Fed decision. Treat the CB uncapped figure as one event.
- Stake needed uncapped: median valid event $1,010, 90th percentile $8,791, max $215,235 (11 of 128 events above $10,000).

## 6. Gates
1. No post-entry info in the entry rule: holds by design (winner picked from the number public at R+L; PK-022 note). Size uses prints up to 30 s after entry (depth), not the decision to enter. **But** the ladder uses prints from after the entry time, so the sizing depends on later liquidity: this is why B2 and B3 are shown.
2. Executable ask with fees and depth: fee included (feeSchedule, plus 0.05 column). Depth from prints, not books: **no recorded books exist for these 2025 to 2026 releases, so every depth is public-print inferred (UNVERIFIED taker side, whole-second stamps).** The Prime P121 books start 24 Nov 2026 and were built for earnings markets (PK-027); they do not cover these releases.
3. Enough events: 105 US (64 release days) is enough for the macro layer; central banks: 39 valid, Fed 14 valid with one event at 33% of B. NOT enough for any single bank other than the Fed.
4. Register: PK-031 added; PK-025 and PK-026 stay valid as the $200-cap floor, marked EXTENDED by PK-031, not replaced.

## 7. What this does not show
Our own latency L (we assumed we know the printed number at R+2 s; the 10 Dec BLS poll was HTTP 503 on 50 of 54 polls). Competing takers at R+2 s (median first print is 8 s after R in PK-028, so the window exists on the tape, but fast takers took the cheap shares then). The 1 s taker delay on these markets (unknown). Fee schedule change over time. In-sample, one pass, no holdout (first half vs second half was not rerun). The 60 s CB results are an anomaly (11 fills, one event).
Next step with an owner: IT (Prime) to record order books around the next 5 to 8 US releases and the 6 Jan to Feb central-bank dates so depth at R+2 s is read from the book, not inferred; not started here (told not to write to IT). PK owns the scorer; commit this one.

## 8. Sources
Code: reviewer/pkarbs/macro-backtest-2026-12-17/uncapped.py, test_uncapped.py (5 pass), extra_tables.py, pull_events_tags.py, plus macro_bt.py, cb_bt.py (commit eb179661bb). Outputs: pk031/uncapped_result.json, uncapped_per_event.json, extra_tables.txt, headline_table.md (this commit). Inputs: Gamma tags macro-indicators, kpis, economic-policy, fed, fed-rates, inflation, jobs, gdp, economy, earnings (closed, end >= 1 Jun 2025); data-api v2/trades per condition, pulled 18 Dec 14:38 to 14:43Z; central-bank tapes from event-map-polymarket.csv official clocks (IT calendar 48f19d0505). Run date 18 Dec 2026 14:4xZ. Run ID: PK-031-20261218.

**Confidence 6/10.** Facts that pass: the as-typed numbers reproduce, the overlap and concentration are measured, and the code has planted tests. What holds it below 9: depth is inferred from public prints (the 30 s ladder ceiling and the 2 s stale-only floor are 3 times apart: $174 vs $60 per day), our latency L is unmeasured, taker side is assumed, and one Fed event drives a third of the upside. To reach 9: recorded books at 5 to 8 releases (IT) and a measured L from our own feed (Prime).
