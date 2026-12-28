# IT row R7 (from PK-102, 28 Dec 2026): read-only print-source poll log on Prime

READ ONLY: no orders, no keys, no trading code, no change to any cell. One new log file per release.

Why: print-to-us (ms from the official print to our process seeing it) has n = 0 on all 12 recorded releases because the recorders only wrote Polymarket books. Every pickoff $ stays unmeasured without it (PK-102).

What to run, per release below: from Prime, from R-60 s to R+60 s, poll the agency's own release URL (or its API) with a fresh connection every 50 to 100 ms, respecting the site's rate limit. For each poll write one line: local UTC time in ns at request start and at first byte, HTTP status, SHA-256 of the body, and a flag "new number present". Also write chronyc tracking at start and end. Run it beside the book recorder (same R, same clock). First poll that returns the new number = our first-seen time.
Releases (need the agency URL named in the row): JOLTS and ISM Manufacturing Tue 5 Jan 2027 15:00:00Z (the probe slot, PK-096); ISM Services Thu 7 Jan 15:00Z; US jobs Fri 8 Jan 13:30Z; CPI 13 Jan; TSMC 14 Jan 06:00Z (company page). Tesla Q4 deliveries about 2 Jan 2027 if a Polymarket market is open (date unconfirmed, PK-087).
Due: row accepted and owner named by Tue 29 Dec 12:00Z; poller armed and confirmed by Mon 4 Jan 12:00Z (before the 5 Jan 14:30Z recorder start). Result file per release within 2 hours of R.
Same answer slot as PK-LAT-PROBE-2 Part C.
