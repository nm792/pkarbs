# Eligible release events on Polymarket, closed and resolved, end date 5 Jun 2025 or later (17 Dec 2026, PK-021 widening)
Source: Gamma /events closed=true over tags macro-indicators, kpis, economic-policy, fed, fed-rates, inflation, jobs, gdp, economy, earnings (1,655 events, 9,557 resolved markets), classified by slug and title keywords in classify.py (CRUDE; UNCHECKED by hand). Predict.fun: NOT counted (not reachable from here, P983 HTTP 403; needs IT).
```
type | events | markets | first | last | intraday endDate time
not_a_release 700 4997 2025-06-06 2028-01-01 142
corp_kpi_earnings 425 1534 2025-06-05 2027-02-01 291
fed_fomc 119 622 2025-06-05 2028-12-31 19
other_central_banks 108 423 2025-09-18 2027-04-01 1
us_cpi_prices 81 646 2025-06-11 2026-12-31 15
non_us_macro 69 345 2025-08-15 2027-01-01 10
us_jobs 58 377 2025-06-06 2026-12-16 12
us_pce_gdp 56 367 2025-07-30 2026-12-02 26
us_surveys_other 29 231 2025-12-31 2026-12-01 28
kpi_other 7 15 2026-04-14 2027-01-01 0
```
Columns: events with at least one resolved market, resolved markets, earliest and latest end date, events whose endDate carries a time of day (not 00:00 or 23:59 style).
How each type gets R (release time), fixed BEFORE looking at tapes: US CPI, jobs, PCE, GDP, claims, retail sales, PPI: official 08:30 New York; ISM, JOLTS, sentiment: 10:00 New York; FOMC statement 14:00 New York on the decision date; non-US: official local clock per series, needs a sourced calendar (not yet written); corporate KPI and earnings: release is usually after the close, time not in the market, only the endDate; those are scored only where the tape shows a trade burst (VALID-R test) and are labelled lower confidence. Types I cannot time yet: other central banks (1 of 108 events has a clock time), non-US macro (10 of 69), most Fed events (19 of 119), KPI (291 of 425 have a clock time, not verified as the release time). "not_a_release" (700 events) is politics, tariffs, price-level bets etc. and is excluded.
Eligible now with a fixed clock: about 224 US events (us_cpi_prices 81, us_jobs 58, us_pce_gdp 56, us_surveys_other 29) = 1,621 markets; the first 138 were scored in PK-021. Widening adds claims, retail, PPI and the rest of these, then Fed, then non-US and KPI as timing allows.
