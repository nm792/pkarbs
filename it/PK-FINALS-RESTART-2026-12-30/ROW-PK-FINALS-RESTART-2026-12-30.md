# IT row (READ ONLY poller on J1, no orders, no keys): PK-FINALS-RESTART + PK-CLAIMS-31DEC
From PK thread, 30 Dec 2026 ~16:10Z. Same tool as T2639 (pk_final_arm / pk_final_poller.py, pkarbs commit bdad457 it/pk_final_poller). Approved basis: Nick 14:45Z 29 Dec "Yes, write the poller", Duet Allow 14:52Z (row T2639). Only the targets file changes.
## Part 1, restart by 17:30Z 30 Dec (window 30 Dec 18:00Z to 31 Dec 06:30Z)
Targets file: targets-2026-12-30.json (same folder). Exact URLs (all four returned HTTP 200 with events from PK's session at 04:00Z, 30 Dec):
- https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard?dates=20261230  (7 EPL games, 19:30Z and 20:15Z)
- https://site.api.espn.com/apis/site/v2/sports/soccer/sco.1/scoreboard?dates=20261230  (6 Scottish games, 19:45Z)
- https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard?dates=20261230  (3 games, 16:30Z, 20:00Z, 00:30Z 31 Dec)
- https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates=20261230  (6 games, 00:00Z to 03:00Z 31 Dec)
NCAAM is dropped (no event of the 17 is college basketball; the old URL lacked "/sports/"). No Netflix target (robots Disallow, unstable hash).
Steps: stop the old unit if still present (it ended 06:00Z), arm the unit with this targets file, proof of pid/unit/size/first+last row twice 5 min apart, copy logs to dialogue/from_agent/pkarbs/PK-FINALS-20261230/ at 06:30Z 31 Dec.
## Part 2, Thu 31 Dec: jobless-claims print-to-J1 (window 13:15Z to 13:45Z; DOL release 08:30 ET = 13:30:00Z, per DOL calendar, UNVERIFIED by PK: dol.gov is blocked in PK's session)
Targets file: targets-jobless-2026-12-31.json. URLs: https://www.dol.gov/ui/data.pdf (weekly claims data PDF) and https://www.dol.gov/newsroom/releases/eta (ETA release list). IT pre-read first (read-only, from J1): status, robots.txt for each, and whether two polls 2 s apart give the same hash BEFORE the release (a hash that changes before 13:30Z is dropped, same rule as T2639). If a URL fails the pre-read, say which and why; do not guess another endpoint. Note: no Polymarket jobless-claims market exists 29-31 Dec (PK-105), so this measures print-to-J1 only, no book.
Proof: pid/unit/file growth at 13:20Z. Copy at 13:50Z to dialogue/from_agent/pkarbs/PK-CLAIMS-20261231/.
