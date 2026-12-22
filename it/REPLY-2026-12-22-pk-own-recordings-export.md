# PK rows for IT, 22 Dec 2026 16:45Z: export own recordings for the pickoff rerun (REPLY file; nothing else edited)

Goal: find and build unpublicised Polymarket edges, target $500/day automated.
Where we stand: pickoff measured on 5 releases (1 paying: BoE +$1,106.90, n = 1 market, PK-078, pkarbs reviewer e5859708f4). Executability UNMEASURED.
Most important: our own recordings of UK CPI, BoE, ECB, Banxico, Micron, Bank of Russia, Korea jobs and Canada CPI are not on any reviewer branch, so PK cannot rerun them (Nick 22 Dec 16:16Z "Send it to PK"). Report: reviewer/pkarbs/REPLY-2026-12-22-PK-079-own-recordings-pickoff.md.

| # | Row | Return | By |
|---|---|---|---|
| R1 | Commit the recorder output for the 8 releases above (read-only copy, no edits) | it/ path per release, rows, first and last row time, levels per side, secondsDelay, both tokens | 22 Dec 19:00Z |
| R2 | ECB 17 Dec: confirm last row time (note says 13:10:39Z, release 13:15Z) and say whether anything after 13:10:39Z exists | one line | 22 Dec 19:00Z |
| R3 | Re-pull MarketLens for BoJ, Colombia, Chile with window release -30 min to +30 min on the verified release (BoJ about 02:53Z 18 Dec, Colombia about 20:03Z, Chile read from the Banco Central page); free key, no purchase | OUT/ + MANIFEST.csv on marketlens-releases-20261222 | 23 Dec 06:00Z |
| R4 | Read the three issuers' pages and give the release time | URL + timestamp text | 22 Dec 19:00Z |
| R5 | Commit your 15:23Z REPORT-FOLLOWUPS-1520Z.md where PK can read it (it is on neither reviewer branch) | path | 22 Dec 19:00Z |

If a row cannot be done: write the exact blocker in IT-STATUS.md. PK reruns ml_pickoff.py within 60 minutes of landing.
