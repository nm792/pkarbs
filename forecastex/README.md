# ForecastEx vs Polymarket scorer
- `fx_vs_pm.py` pure scoring (locked-arb gap per contract, fees, $200 cap). Tests: `python3 -m pytest forecastex/tests` (7 pass; includes planted edge and no-edge cases).
- `score_core_cpi.py fixtures/<fx>.json <pm slug> [--ge] [--pm-rate r]` pulls live PM buckets (CLOB book; falls back to Gamma bestAsk with size UNKNOWN when CLOB returns 403 from the host).
- FX quotes come from the IBKR connector (interactive only, no scheduled poll) saved as fixtures.
- Run 2026-12-09 ~12:25Z: fixtures/run_2026-12-09_gt.txt (">X" semantics, all gaps negative, best -0.055 net) and _ge.txt (">=X", fake +0.385 gaps = proof that reading is wrong, i.e. a failing check that works).
- Assumptions UNVERIFIED: strike means ">X"; FX fee $0.01/side; PM econ fee rate (0 used; --pm-rate to override).
- 10 Dec CPI release capture (13:20, 13:27, 13:32Z): ForecastEx core-CPI books had NO bid or ask on any of 12 contracts at all three times; last trade 12:21Z. Polymarket repriced at the print (2.5% bucket ask 0.758, 2.7% 0.663). Nothing to pick off on ForecastEx: quoters withdrew before the release. Fixture: fixtures/cpic_nov26_2026-12-10T1320-1332Z_empty.json.
