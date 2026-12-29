# IT ROW PK-REC-TONIGHT (29 Dec 2026 ~15:30Z, PK thread): arm full-depth book recorders on tonight's 5 sports finals and the 8 Netflix weekly events BEFORE 18:30Z
IT RUNS THIS ROW, LANES SKIP THIS ROW, READ ONLY recorder, no orders, no keys, no model. Authority: Nick 29 Dec 15:15Z via Duet, "Score tonight's events".
Goal fit: scores the frozen release-pickoff rule on 13 more events not used to fit it; books are what the score is worked out from (the J1 poller only times publication).

## What to record (tokens, both YES and NO, in it/PK-REC-TONIGHT-tokens-2026-12-29.csv: 109 markets, 13 events, read from Gamma 29 Dec ~15:25Z)
| group | events | R (to score against) | record from | record to |
|---|---|---|---|---|
| Casa Pia-Famalicao (por-cas-fam, 1598000, 3 mkts) | 1 | final whistle, about kickoff 18:45Z + 110 min | 18:30Z | 23:30Z |
| Hull-Leeds (1598302), Spurs-Brighton (1598293) kickoff 19:30Z | 2 | final whistle about 21:20Z | 19:15Z | 23:30Z |
| Everton-Man City (1598753) kickoff 20:15Z | 1 | about 22:05Z | 20:00Z | 23:59Z |
| Benfica-Sporting (1598706) kickoff 20:45Z | 1 | about 22:35Z | 20:30Z | 00:15Z 30 Dec |
| Netflix weekly Top 10, 8 events 1607929-1607932, 1607935-1607938 (94 mkts), Gamma end 30 Dec 04:59Z | 8 | Tuesday publication, inferred 19:00-20:40Z from prior weeks, UNVERIFIED | 18:30Z | 22:30Z |
Only the 3-way moneyline event per match (not exact score, more-markets, props). Simplest: start every unit by 18:30Z and run to 00:15Z.
Book spec as PCE 23 Dec and PK-REC-KPI-3: full ladder (BOOK_LEVELS=999, DEEP_MS=0), rows at most 1 s apart plus every trade, receive time in ms, each market's seconds_delay (sports markets here carry 1 s), both tokens.

## Steps
1. Arm before 18:30Z today; reply by 17:30Z in it/IT-REPLY-PK-REC-TONIGHT.md with unit names and `systemctl list-timers` text.
2. LIVE READ, pid and file growth, at 18:40Z and again 60 s later (file size must grow), pasted in the reply. If not growing, restart and say so that hour.
3. Do not stop at the scheduled-end time: stop each unit only after the market resolves or at the "record to" time, whichever is later (finals can run long).
4. Commit recordings to dialogue from_agent/pkarbs/ by 30 Dec 02:00Z.
Due: 17:30Z reply, 18:40Z live read, 30 Dec 02:00Z commit. PK scores within 6 h of the commit.
Not in this row: the J1 poller (PKFP-2026-12-29, own row), the 5 Jan row PK-REC-5JAN, orders of any kind.
