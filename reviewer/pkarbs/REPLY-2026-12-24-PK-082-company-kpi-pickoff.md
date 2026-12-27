# REPLY 2026-12-24 PK-082: company-KPI releases on the pickoff model (same model as PK-080)

> Correction 25 Dec 2026 (PK-087, PK-082-N1): the forward list in section 1 below ("ZERO open KPI ... events" to 5 Jan, first KPI = AMD 3 Feb) rested on Gamma endDate and is replaced. Tesla Q4 deliveries (9 markets) is expected about 2 Jan 2027 and TSMC 4Q26 results (6 markets) is 14 Jan 2027. See reviewer/pkarbs/REPLY-2026-12-25-PK-087-open-kpi-markets.md.

Coverage: US 0 valid/0 scored | international 4 scored (PK-080, unchanged) | KPI 1 scored (EPS-beat 1, Micron, $0, restated from PK-080, not rerun) | recorded books: US 0 (PCE 23 Dec recorded, not scored), intl 6 releases with rows, KPI 1 (Micron EPS-beat) | KPI releases listed 1-17 Dec: 15 events / 76 markets, 0 recorded; KPI releases 23 Dec to 5 Jan with a Polymarket market: 0 | period 15-18 Dec 2026 (scored), 1-17 Dec (KPI list), 23 Dec to 5 Jan (forward list)

Checked against Nick's brief: on track on scope (KPI is now a named line, same model as macro), but the KPI result is a recording gap, not a score. Sent back nothing; one cause found below.

Goal: find and build un-publicised edges on Polymarket, target $500/day automated.
Standing: pickoff on our own books is +$841.50 at 100/500 ms over 5 releases (PK-080: 4 intl macro + 1 KPI, 20 markets, 4 paying, all four paying markets intl macro); the KPI share of that is $0 on n = 1 release. Executability UNMEASURED (probe never ran). No KPI $ exists, because KPI books were not recorded.
The one item that matters most: IT's recorder takes a KPI release time from Gamma endDate, and for KPI markets endDate is a placeholder. none of the 15 KPI-tag releases from 1 to 17 Dec was recorded, and the two biggest were armed 6 days late (General Mills and Micron windows were 23 Dec; they resolved 17 Dec 14:03Z and 23:05-23:15Z). The same placeholder risk applies to every KPI window now armed (AMD 3 Feb, NVIDIA 25 Feb, CoreWeave, De Beers, SpaceX). Fix: real dates from company IR/8-K notices, before arming.

## Nick's words
Nick 24 Dec 02:31Z: "why are the company KPIs still not part of this? I have mentioned this now at least 10x". Standing 18 Dec: KPI markets run on EXACTLY the same model as macro (PK-080 model: stale ask at R-1 ms, own-token asks, fee 0.05 x p x (1-p), $200 order, asks below 0.95, +100/+500/+1,000 ms). All parameters as typed in PK-080; nothing changed here. Latency is UNMEASURED, so 100/500 ms are assumptions.
Why a test can give a usable answer: it cannot for the 14 missed KPI releases (no recorded book), so I ran no scorer on them. Scoring them on public prints would be a $ from public prints (UNMEASURED by Nick's 19 Dec rule). Gap reported and stopped, per rule.

## 1. Company-KPI releases with a Polymarket market, 23 Dec 07:04Z (recorder list live) to 5 Jan
Source: Gamma tag `kpis` (id 104548), events closed=false and closed=true, read 24 Dec ~02:50Z; also tags earnings, earnings-calls, finance, stocks, big-tech open lists.
Result: ZERO open KPI or earnings events end between 23 Dec and 31 Jan other than the year-end ones (Tesla Cybercab, 1 Jan, not a release). The recorder list (PK-REC-MACRO-20261223-coverage.md, 115 events/65 windows, 30 KPI) agrees: its first KPI is AMD Q4 data-center revenue, endDate 3 Feb 2027 23:00Z (5 markets, Gamma volume 4,673).
So: company, metric, R, market, recorded, depth for 23 Dec to 5 Jan = none exist. The first KPI after 5 Jan, from Gamma endDate (R UNVERIFIED, may be earlier): AMD 3 Feb; De Beers Q4 5 Feb (2 events, 12 markets); SpaceX Q4 18 Feb (2, 12); NVIDIA Q4 25 Feb (2, 10); CoreWeave Q4 26 Feb (6); CoreWeave RPO 3 Mar (5); Anthropic Q4 26 Feb (6). All 8 windows are in the recorder list (kind X, depth 999). Dates rest on endDate, which is wrong for KPI (below).

## 2. KPI releases already past (1-17 Dec): recorded? (units: n = markets; Gamma volume, unit unverified, 20 Nov note says shares)
| release | market closed (UTC, proxy for R) | markets | Gamma volume | recorded by us |
|---|---|---|---|---|
| Okta Q3 cRPO growth | 1 Dec 23:02 | 5 | 5,748 | no |
| Marvell Q3 data-center revenue | 1 Dec 23:06 | 5 | 8,091 | no |
| Salesforce Q3 cRPO growth cc | 2 Dec 23:03 | 6 | 16,005 | no |
| Snowflake Q3 product revenue | 2 Dec 23:06 | 5 | 3,096 | no |
| Kroger Q3 ID sales ex fuel | 3 Dec 13:47 | 4 | 29,396 | no |
| AutoZone Q1 domestic same-store | 8 Dec 13:57 | 5 | 31,482 | no |
| Synopsys Q4 design automation | 8 Dec 23:06 | 4 | 2,893 | no |
| Broadcom Q4 AI revenue | 9 Dec 23:24 | 5 | 3,998 | no |
| Costco Q1 membership fees | 10 Dec 23:52 | 6 | 26,411 | no |
| Oracle Q2 RPO | 14 Dec 23:11 | 5 | 8,373 | no |
| General Mills Q2 organic sales | 17 Dec 14:03 | 6 | 48,149 | no (window armed 23 Dec 14:30Z, wrong) |
| Cintas Q2 organic revenue | 17 Dec 15:38 | 5 | 18,262 | no |
| Micron Q1 adjusted gross margin | 17 Dec 23:05 | 6 | 31,943 | no (window armed 23 Dec 23:00Z, wrong) |
| Micron Q1 DRAM revenue | 17 Dec 23:15 | 5 | 7,623 | no |
| Micron Q1 NAND revenue | 17 Dec 23:15 | 4 | 7,803 | no |
Total 15 events, 76 markets, 0 recorded. (Not listed: PANW, CrowdStrike, Zscaler resolved 18-23 Nov before their date, so closedTime is not a release proxy for them.)
Recorded KPI-type: only Micron EPS-beat "mu-quarterly-earnings-nongaap-eps-12-17-2026-39pt37" (1 market, tag earnings, not kpis), folder 20261217T2200Z-E-mu-quarterly-earnings..., R unverified.

## 3. Score of recorded KPI releases (same model as PK-080), restated not rerun
Micron EPS beat, n = 1 release, 1 market, 0 paying: $0 at +100, +500 and +1,000 ms; Yes ask never below 0.95 (0.95 to 0.999) in 42 rows; scan of every R at 1 s steps from 19:00:01Z to 22:03Z: max $0. Source: reviewer/pkarbs/pk080-own-recordings/out_ts.json and out_recv.json, pkarbs 59d2f2f8c5, data trading-test a22a89dbea, fee 0.05 as typed. Depth floor: top 3 levels only.
Gate that fails: 3 (enough releases): KPI n = 1, 0 paying. Also R unverified. The earlier MarketLens read (PK-078, Oracle ask 15 shares, Micron ask side empty, n = 2) agrees: no depth to test. This is "no depth / no sample", not "KPI fails".

## 4. Next releases for a probe slot, through 5 Jan (probe needs Nick's yes; no order placed)
Times from IT's recorder list, kind in brackets (X = Gamma endDate time, E = estimate; all R UNVERIFIED):
| # | release | R (UTC) | kind | markets | recorded? |
|---|---|---|---|---|---|
| 1 | Japan unemployment (Nov) | 24 Dec 12:00 (window 23 Dec 18:00 to 25 Dec 06:00) | W | 4 | window armed |
| 2 | PBoC rate change by 31 Dec | 31 Dec 15:59 | X | 3 | armed |
| 3 | Fed rate before 2027 (year-end ladder) | 31 Dec 17:59 | X | 19 | armed |
| 4 | ISM manufacturing PMI Dec | 5 Jan 06:00 | X | 10 | armed |
| 5 | JOLTS Nov | 5 Jan 08:00 | X | 8 | armed |
Macro only: no company KPI release in the window. Nearest KPI probe candidates: AMD 3 Feb, NVIDIA 25 Feb (dates to be verified by IT). Best US pick for a first probe: ISM 5 Jan 06:00Z (10 markets, thickest list). The old 23 Dec PCE probe was never run (IT: no owner, no LIVE_OK).

## 5. IT row (filed this turn)
it/PK-REC-KPI-2-2026-12-24.md on pkarbs `reviewer`: (a) take KPI release times from company IR/8-K notices, not Gamma endDate; (b) re-arm AMD, De Beers, SpaceX, NVIDIA, CoreWeave, Anthropic windows once verified, widen to the whole announcement day if the hour is unknown; (c) record the 15 KPI-tag events' ledger gap as closed (no rerun possible). Default if no reply: nothing is quoted for KPI.

## Gates
1. No look-ahead: none run on new data. 2. Executable ask with fee: as PK-080. 3. Enough releases: FAILS (KPI n = 1). 4. Register: PK-082 added.

Confidence 8/10 that the facts are right and the lists complete. Lost: Gamma `kpis` tag may miss KPI-style events tagged only `earnings`; Gamma volume unit unverified; R for every KPI is a proxy. To reach 9: IT reads company IR calendars for the 8 forward KPI dates and the Prime folder list of KPI recordings.
Inputs: Gamma API read 24 Dec ~02:50Z (/tmp/kpi_events.json, 230 events), trading-test dialogue PK-REC-MACRO-20261223-coverage.md and -20261216-coverage.md, pkarbs reviewer 884327e013.
