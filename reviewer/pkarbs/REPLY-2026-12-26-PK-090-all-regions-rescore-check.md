# PK-090: macro and KPI pickoff, all regions: re-check for new recordings (26 Dec 2026)

**Goal:** find and build un-publicised edges, target $500/day automated.
**Where we stand:** PK-088/PK-089 (pkarbs reviewer 2f163ce18c, spec.json, out_ts.json sha256 526afd3e78567604): +$1,553.43 / +$1,578.00 / +$1,018.21 paper at +100 / 500 / 1,000 ms, 8 scored releases, 78 markets, 19 paying, 25 Nov to 23 Dec 2026. Unchanged by this check.
**Most important item:** no new release has been recorded since 23 Dec, so there is nothing to add to spec.json and no rerun; KPI has 1 scored release and Predict.fun has 0 release books, which is a recording gap, not a $ figure.

Coverage: US 3 valid/scored | international 4 scored of 8 recorded | KPI 1 (EPS-beat 1) | recorded books: US 3, intl 8, KPI 1, Predict.fun 0; rest public tape | 25 Nov to 23 Dec 2026

## Nick's spec (as typed, relay of the 17 Dec 10:00Z ask)
"macro and corporate-KPI pickoff across all regions, central banks, KPI markets and Predict.fun, at executable depth"
- scope all regions + central banks + KPI + Predict.fun: as typed (Predict.fun has no books: gap)
- executable depth, recorded shares only, own YES/NO books, $200 taker spend, asks < 0.95, fee 0.05 x p x (1-p), top 3 levels: as typed (PK-088 model, unchanged)
- delays 100/500/1,000 ms: inputs, not measurements (own print-to-book latency n = 0)

## Why compute was not spent (gate f)
Macro stale prices die in ~10 s and need a recorded book at the release instant. I checked trading-test `dialogue` (head 884a134, 26 Dec 08:17Z): from_agent/pkarbs holds only PK-MACRO-RELEASES-20261222 (10 folders) and PK-MACRO-PCE-GDP-20261223 (2 folders), both already in spec.json. Nothing newer. A rerun would reproduce PK-088 to the cent (already independently recounted in PK-089), so it was not run.

## Gaps (dates, not $0)
- Canada GDP 23 Dec: rows end 13:00Z, print later. Canada CPI 15 Dec: 0 rows. Korea unemployment, ECB 17 Dec: rows end before release. US CPI 10 Dec: no file.
- KPI: 36 open events / 165 markets (PK-087); only Micron 17 Dec recorded, $0 paying, release time a placeholder.
- Predict.fun: 0 release books (P983 preflight fix pending).
- Print-to-us latency at a release: n = 0.

## Next dated recordings to score (add to spec.json, rerun one total)
| release | UTC | needs |
|---|---|---|
| US JOLTS | Tue 5 Jan 2027 15:00Z | IT recorder from agency clock; latency probe slot PK-085 |
| US jobs | Fri 8 Jan 2027 13:30Z | same |
| TSMC 4Q26 results | Thu 14 Jan 2027 06:00Z | KPI books (company-confirmed, PK-087) |
| Anglo American Q4 production | Thu 4 Feb 2027 07:00Z | KPI books (De Beers markets) |
Tesla deliveries (~2 Jan) unconfirmed. Rescore within 2 h of each recording landing on `dialogue`.
