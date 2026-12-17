# Event map, Polymarket (17 Dec 2026): every macro release, central-bank decision and company KPI event with a market
Files: event-map-polymarket.csv / .json (columns: venue, category, series, event_id, slug, title, closed, end_date_gamma, release_utc, time_basis, time_source, resolution_source, resolution_rule (first 500 chars of the event description), n_markets, condition_ids). Built by build_event_map.py from Gamma (tags macro-indicators, kpis, economic-policy, fed, fed-rates, inflation, jobs, gdp, economy, earnings; closed events with end date 5 Jun 2025 or later, and all open events).
Pulled 3,483 events; mapped 2,589; 894 excluded (politics, Fed personnel, price levels, exchange rates; classification by keyword, UNCHECKED by hand).

| category | events | closed | open | markets | with agency clock | earliest end | latest end |
|---|---|---|---|---|---|---|---|
| central_bank | 262 | 197 | 65 | 1270 | 155 | 2025-06-05 | 2028-12-31 |
| corp | 1981 | 1941 | 40 | 3238 | 0 | 2025-06-05 | 2028-03-16 |
| non_us_macro | 136 | 102 | 34 | 783 | 90 | 2025-08-15 | 2028-01-01 |
| us_macro | 210 | 189 | 21 | 1511 | 210 | 2025-06-06 | 2027-04-01 |
| ALL | 2589 | 2429 | 160 | 6802 | 455 | | |

time_basis meaning: AGENCY-CLOCK = standing agency release clock (BLS/BEA/DOL 08:30 ET, ISM/JOLTS/UMich 10:00 ET, FOMC 14:00 ET, ECB 14:15 CET, BoE 12:00 UK, BoC 09:45 ET, StatCan 08:30 ET, ONS 07:00 UK, NBS 09:30 CST, and so on) applied to the DATE in Gamma's endDate; the date is not yet checked against each agency's calendar (IT's central-bank CSV, trading-test d2b7407, was NOT in pkarbs reviewer when this was built, so it did not override anything). PENDING-EDGAR = company events, release time needs the 8-K acceptance time (EDGAR contact not yet settled). PENDING-CAL-IT = other banks and other non-US countries wait for IT's calendar. GAMMA-ENDDATE = only the market's own endDate (Bank of Japan: time varies). NO-SINGLE-R = multi-meeting aggregates.
Predict.fun: NOT in the map yet; IT's key-based pull has not landed in pkarbs reviewer. Count by venue: Polymarket 2,589 events; Predict.fun 0 (blocked on IT).
Resolution rule: the Gamma event description (truncated); per-market rules are in each market's description and were not pulled.
