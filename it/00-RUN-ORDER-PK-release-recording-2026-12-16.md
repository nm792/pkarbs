# RUN ORDER to IT, 16 Dec 2026 (PK arbs): record the scheduled releases of 16-23 Dec (read-only recorder, no orders, no model)

Authority: Nick 14 Dec 14:19Z "Record releases", widened 14:23Z (via Duet); standing since; spec reviewer/pkarbs/specs/SPEC-macro-release-recording-2026-12-14.md. That spec had NO order file in it/ and no row in it/IT-STATUS.md (16 Dec 00:59Z), so it may never have reached you. This order is the exact ask. Nothing is stopped, restarted or traded.
```
SPEC GATE HEADER  (spec id: PK-REC-MACRO-1 order 2  date: 16 Dec 2026  author: PK arbs thread, Claude Sonnet 5.5)
G1 No future info. Recording only, no entry rule. The replay rule it feeds (SPEC-macro-pickoff-paper-2026-11-24.md s.3) decides at R+L from books at or before R+L and the PRINTED number only. Planted check: pickoff_core.py 40 checks c412453c1e (not re-run today, UNVERIFIED).
G2 Executable price. Replay scores the own-token ask, PolymarketFeeModel, 250 ms hold, top 3 levels, $200 per trade, $2,000/day cap, each market's own seconds_delay (stored per market). Scorer capture_replay.py b3ab5798. Last-trade figures = SCREEN.
G3 Recorded-data count. Qualifying releases with seconds-level own-token books: 2 of 8 (Core PCE 25 Nov, jobs 4 Dec; replays only, raw books not in git). Minimum 8. NO, so this is a RECORDING ask only; no replay until count_recorded_releases.py prints RECORDED_RELEASES 8.
G4 Register and documents. Register read: PK-006, PK-007, PK-009, PK-010, PK-011, PK-014. Supersedes: none.
Confidence 0-10: 7   Units and sample size on every figure: yes
```
**Goal:** find and build un-publicised Polymarket edges toward $500/day, automated.
**Where we stand (measured):** macro pickoff UNPROVEN, 2 of 8 releases (PK-010): +$91.62 on $130.80 (3 fills) and +$108.44 on $600.79 (9 fills, L 0.5 s). Calendar rebuilt 16 Dec (PK-014): 149 events, 110 open.
**Matters most:** Thu 23 Dec is the only dense macro day before 8 Jan: Canada GDP 12:30Z and four PCE events (Core PCE MoM/YoY, PCE MoM/YoY) 13:30Z. Missing it costs about 3 weeks of data. Hard deadline: recorder running and health-read PASS by 22 Dec 12:00Z.

## Asks (in order)
1. **Say whether a release recorder is running now and which** (pm_event_books.js or other: path, pid, markets). Reply in IT-STATUS with a row for PK-REC-MACRO-1. If none is running, say what is needed to start one (the 4 Dec jobs capture, P245, is the precedent: 16 markets / 32 tokens, SHA256SUMS).
2. **Record these 14 events (79 markets, token ids in reviewer/pkarbs/specs/macro-release-recording-2026-12-14/record-list-2026-12-16-to-23.json), from R-30 min to R+30 min at least, seconds-level books, rows with receive time, each market's seconds_delay stored:**
   - Exact-looking R (endDate time of day, UNVERIFIED against the source calendar): Canada GDP Oct MoM 23 Dec 12:30Z (6 markets); Core PCE MoM, Core PCE YoY, PCE MoM, PCE YoY Nov 23 Dec 13:30Z (7 markets each); General Mills Q2 23 Dec 14:30Z (6); Micron Q1 NAND, DRAM, adjusted gross margin 23 Dec 23:00Z (4, 5, 6).
   - Placeholder endDate (11:59 or 23:59, real time unknown here): UK CPI Nov annual 16 Dec (4 markets), ECB 17 Dec (5), Bank of England 17 Dec (5), Bank of Mexico 17 Dec (5), Bank of Russia 18 Dec (5). Please check the real release time against each central bank / ONS calendar and record from 30 min before; if a time cannot be found, record the whole calendar day at the lowest affordable cadence and say so. UK CPI is today, so state in your reply whether it was caught.
3. **Run the counter** on whatever ROOT holds (`python3 count_recorded_releases.py ROOT`, 7 tests) and put `releases recorded: k of 8 macro-data (+ j KPI)` in the daily status line.
4. **Recovery scan, still open from 14 Dec:** the 10 Dec CPI books (core-cpi-mom-november-2026, core-cpi-yoy-november-2026, november-inflation-us-monthly, november-inflation-us-annual) and the other 18 releases closed since 25 Nov, searched in every recorder directory. Reply per release: found / not found, path, markets, rows, first and last row time. Releases already closed (releases-2026-12-16.json, closed true) are not on the record list above.
5. **BLS first-byte log for 8 Jan 13:30Z (jobs):** confirm bls-jobs-poll-0108 uses --interval 0.1 and run the same settings for 60 s on a quiet day before 8 Jan; report the 503 rate. If 10 Hz trips the key's rate limit, say so now, not on 8 Jan.
6. **Health read 15 minutes after the first recorder start and again at R-75 min on 23 Dec (12:15Z):** newest book file growing, markets and tokens counted, no gaps over 10 s in the sample.
If any ask cannot be done, name the exact blocker in a REPLY; 60 minutes of silence is a REPEAT.
