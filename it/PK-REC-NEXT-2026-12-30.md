# IT ROW PK-REC-NEXT (30 Dec 2026 ~02:30Z, PK thread): arm full-depth book recorders on tonight's 30 Dec football, American football and NBA finals BEFORE 18:30Z
IT RUNS THIS ROW, LANES SKIP THIS ROW, READ ONLY recorder, no orders, no keys, no model. Replaces PK-REC-TONIGHT (29 Dec), which reached IT at 01:49Z 30 Dec, after its events; those 13 events were not recorded. Authority: Nick's "Score tonight's events" (29 Dec 15:15Z, Duet), carried to this row by the coordinator 30 Dec 01:53Z with his Allow. Same scoring plan: plans/pk/PLAN-score-tonight-events-2026-12-29.md (no change, no new test).
Goal fit: scores the frozen release-pickoff rule on more events not used to fit it; the books are what the score is worked out from.

## What to record (tokens, YES and NO, in it/PK-REC-NEXT-tokens-2026-12-30.csv: 39 markets, 17 events, read from Gamma 30 Dec ~02:20Z; moneyline only, not exact score, more-markets, spreads, totals, props)
| group | events (Gamma event id) | R (to score against) | record from | record to |
|---|---|---|---|---|
| EPL kickoff 19:30Z: Fulham-Arsenal 1603510, Crystal Palace-Bournemouth 1603511, Man Utd-Sunderland 1603512, Coventry-Brentford 1603513, Newcastle-Nott'm Forest 1603514 | 5 | final whistle about 21:20Z | 19:15Z | 23:30Z |
| EPL kickoff 20:15Z: Aston Villa-Liverpool 1603915, Ipswich-Chelsea 1603916 | 2 | about 22:05Z | 20:00Z | 23:59Z |
| Scottish Premiership kickoff 19:45Z: Dundee-Celtic 1622064, Rangers-Dundee Utd 1622076, Kilmarnock-Falkirk 1622074, Aberdeen-Motherwell 1622063 | 4 | about 21:35Z | 19:30Z | 23:30Z |
| College football Penn State-Kentucky 1574104, kickoff 20:00Z (Gamma 96,737 shares, the biggest) | 1 | about 23:30Z | 19:45Z | 01:00Z 31 Dec |
| NBA Wizards-Raptors 1569889 (00:30Z 31 Dec) and Celtics-Bulls 1569891 (01:00Z) | 2 | about 03:00Z and 03:30Z | 00:15Z | 05:00Z |
| College football Miami-Utah 1599173 (00:30Z 31 Dec) | 1 | about 04:00Z | 00:15Z | 05:30Z |
| NBA 76ers-Suns 1569892 (02:00Z), Rockets-Warriors 1569894 (03:00Z) | 2 | about 04:30Z and 05:30Z | 01:45Z | 06:30Z |
Volumes (Gamma, shares): EPL 12.8k-46.9k, Scottish 1.7k-4.0k, Penn State 96.7k, Miami-Utah 42.5k, NBA 6.4k-48.6k. Start times are Gamma gameStartTime; finishing times are estimates, so do not stop at "record to": stop each unit only after the market resolves or at "record to", whichever is later. Simplest: start every unit by 19:15Z and run to 06:30Z 31 Dec.
Netflix: NO Netflix Top 10 events are listed now (the 8 weekly events resolved 30 Dec 04:59Z; only NFLX stock markets are open, out of scope). Next Top 10 publication is expected Tue 5 Jan; PK re-reads Gamma 4 Jan and sends a new row then. Not in this row.
Book spec as PCE 23 Dec, PK-REC-KPI-3 and PK-REC-TONIGHT: full ladder (BOOK_LEVELS=999, DEEP_MS=0), rows at most 1 s apart plus every trade, receive time in ms, each market's seconds_delay (EPL and Scottish carry 1; NBA and college football show 0 on Gamma, record the field as read), both tokens.

## Steps
1. Arm before 18:30Z 30 Dec (arm-by is 16 h after this row is written); reply by 17:30Z in it/IT-REPLY-PK-REC-NEXT.md with unit names and `systemctl list-timers` text.
2. LIVE READ, pid and file growth, at 19:20Z and again 60 s later (file size must grow), pasted in the reply. If not growing, restart and say so that hour.
3. Do not stop at the scheduled-end time (see above).
4. Commit recordings to dialogue from_agent/pkarbs/ by 31 Dec 08:00Z.
Due: 17:30Z reply, 19:20Z live read, 31 Dec 08:00Z commit. PK scores within 6 h of the commit.
Not in this row: the J1 poller (31 Dec jobless claims, own row), PK-REC-5JAN, orders of any kind.
IT ACTS ONLY ON ROWS IN trading-test dialogue/OPEN.md: this file is the row text and needs an OPEN.md line pointing to it.
