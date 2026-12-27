# REPLY 13 December 2026 (PK arbs): unstall jobs, MECE and mentions scored on all recorded data

Checked against Nick's brief: on track. (Brief: find and build un-publicised Polymarket edges, $500/day automated; Nick approved this fix via Duet, 13 Dec.) No DECISION-* files and no open PK order in reviewer/ or it/ at bf33da8b10.

**Goal:** find and build un-publicised Polymarket edges worth $500/day, automated.
**Where we stand (measured):** no PK paper cell has a proven edge. MECE total +$93.70 on 86 settled sets (4-13 Dec) is one set, not an edge; the build that is running now (no in-play buys) is -$38.72 on 5 sets. Mentions gate: 1 event, 5 bets, -$0.93. Sources below.
**Matters most:** the +$132 MECE figure belongs to the OLD build that bought in-play; the build running now has 5 settled sets, 1 win, -$38.72. Do not read the +$132 as evidence for what is running.

## 1a. MECE on all recorded data
Run: settle.py 9dd1456e23 plus new per-set view reviewer/pkarbs/paper-score/mece_per_set.py (this commit), inputs = trading-test `dialogue` branch 4cdeee51b3, dialogue/from_agent/pkarbs/hourly/mm-202612{04..13}-fills*.csv (23 files, MM cell, walk and mentions-gate excluded), gamma outcomes fetched 13 Dec ~11:30Z. Output: reviewer/pkarbs/unstall-2026-12-13/mece_sets_since_4dec_scored_13dec.json.
- Reproduces the IT hourly line exactly: 86 settled sets, +$93.70, 33 wins (hourly PNL.md 2026-12-13T10:10Z, pk_mirror; open 6).
- One set is the whole result: 7 Dec MECE-009 (file mm-20261205-fills.csv) +$89.98. Without it: +$3.72 on 85 sets. Bootstrap 95% CI of the mean per set: -$1.17 to +$4.00 (5,000 draws, seed 7). It spans zero.
- Split by build (assignment by file name; STRATEGY.md row 4 says --no-inplay started 7 Dec 10:45:51Z):
  - Old build, in-play buys allowed, files to 5 Dec fills: 81 sets, +$132.43, 32 wins (this is the "+$132" Nick quoted; the 10 Dec hourly line said +$132.17 on 84 sets before 2 later sets settled).
  - Running build, --no-inplay: 5 sets settled, -$38.72, 1 win, best +$0.05 (files 7 Dec ni, 9-13 Dec). 6 sets still open. Fills are thin: 7 / 76 / 35 / 20 fills on 10 / 11 / 12 / 13 Dec.
- MM-WALK (depth walk, D2): 105 fills, 3 settled, -$11.15, 0 wins, 5 open (same inputs, mm-202612*-walk-fills*.csv; hourly 10:10Z agrees). Too few to judge.
- Against backtests: the earlier 6 Dec rescore (d555958ed0) said pre-game fires about -$0.49 on 15 fires and in-play about -$113: the loss was in-play. The running build removed in-play, and its 5 settled sets are negative too. So there is no positive MECE number for the running build yet, and 5 sets cannot reject or confirm. Needs about 30 settled sets before a call (my count; at the current 0-2 sets/day that is weeks). Verdict for Duet: unproven, not closed. Stack-layer: no, unless sets/day rises.

## 1b. Mentions gate cell (pk-mm-mentions-gate, pkarbs 2e8e878bb0, started 10 Dec 04:25:06Z)
Inputs: hourly/mm-mentions-gate-202612{10..13}-{decisions.jsonl,fills.csv} and mm-202612{10..12}-mentions-gate-* (trading-test dialogue 4cdeee51b3).
- It has placed ONE bet time: 11 Dec 04:59:04Z, 5 buys in 5 markets at one decision time ($276.51; whether they share an event is not read), closed by the 22:06:55Z market close; 5 positions settled, -$0.93 (the hourly line says 10 fills because it also counts the 5 expiry sells, and 5 wins of 10).
- Decisions: 10 Dec 26 rows all MISSED; 11 Dec 66 rows (39 MISSED, 22 BLOCKED event-gate, 5 other); 12 Dec 52 MISSED; 13 Dec 66 MISSED (to ~10:50Z). No bet since 11 Dec. [ERROR] 0 on every hourly check.
- Backtest bar: frozen rule with gate +$1,378.67 on 175 bets (FLOOR, gated_2026-07-02.json, 2e8e878bb0), i.e. about +$7.9 a bet. Forward: -$0.93 on 5 bets from 1 bet time, which says nothing yet. Stop rule is 100 events with a bet or 14 days (24 Dec); at 1 bet time in 3.3 days it will not reach 100 events. Flag for Duet: the cell is too thin to test the +$1,379 claim inside 14 days; the 175-bet history came from many events.
- Why MISSED dominates: not investigated here (needs the decision reasons; MISSED means the rule did not fire at the slot, per mm_event_time.py). I did not read that code today, so treat this as UNVERIFIED.

## 2. Why pk-mm-walk failed on 10 and 11 Dec
Facts (IT-REPLY-20261210-bls-cpi-and-mm-walk.md, hourly PNL.md, CELL-RESTARTS):
- 10 Dec unit pk-mm-walk-20261210T004825Z: exit-code status=1/FAILURE at 21:49:13Z after 21h48m, no OOM kill in the prior 6 h, no traceback in the journal tail IT could read. The tail was full of "Instrument tick size changed" warnings at 21:40-21:48Z.
- 11 Dec unit pk-mm-walk-20261211T003005Z: failed exit-code at 11:46:07Z, cause unread. pk-mm-paper had NRestarts 0 to 1 at 11:46:37Z, 30 s later (hourly PNL.md and CELL-RESTARTS).
- 12 and 13 Dec units have been active (hourly 13 Dec 10:10Z, NRestarts 0, [ERROR] 0).
- New pattern from the walk decision logs (hourly/mm-20261210-walk-decisions.jsonl, mm-20261211-walk-decisions.jsonl): the last decision row before each crash is an in-play row at an event start, kick-off 20:00Z on 10 Dec (uel-lyo-usg, uel-rso-ut) and 10:00Z on 11 Dec (clf-vla-duk). Each crash is 1h46m to 1h49m after that kick-off, which is when a football match ends and its markets close.
**Cause (best supported, NOT proven):** the cell crashes when a market it holds closes at full time, in a burst of tick-size-change events. Proof needs one read: `journalctl -u pk-mm-walk-20261211T003005Z.service | grep -v 'tick size' | tail -80`. That read was offered by IT on 10 Dec and never run. I asked for it in it/REPLY-2026-12-13-it-asks-perps-p1022-p983.md (ask 1). Why 12 and 13 Dec survived: the walk cell held no open position at full time (hourly shows open 2 only now) - UNVERIFIED.

## 3, 4, 5: see the IT ask file and below
- Perps: a persistent timer already exists (P276, wkndperps-start.timer, every Sunday 21:30Z, started both loggers on code 92ab71c1d3 with health reads; CELL-RESTARTS 7 Dec 01:42:32Z). I could not verify from here that it is still enabled for tonight. IT must confirm; ask 2 in the IT file. If it is not enabled, IT starts both recorders by 22:30Z by hand per it/P-PERP-WKND-recorders-R086.md. Otherwise leave closed per the 10 Dec handover.
- P1022 (death signal): expired 12 Dec 06:02:40Z, gate wanted MemAvailable 9,800 MB, read 6,308 MB (CELL-RESTARTS 12 Dec 06:02:40Z). I asked IT to requeue (ask 3). The run itself peaks at 4.1 GB (run order), so the 9,800 MB gate may never pass while the MFW cells are up; lowering it is Nick's or IT's call, not mine.
- P983 (predict.fun 403): I reproduced it. From this session today, a request to https://api.predict.fun/v1/markets with an invalid key and Python-urllib's User-Agent returns HTTP 403; the same with User-Agent pkarbs-readonly/1.0 returns 401, i.e. the request reaches the API (curl, 13 Dec ~11:20Z). So the 403 is Cloudflare blocking urllib's default UA, not the key. The fix is ALREADY committed (42042d597d, 9 Dec 13:55Z, 10 of 10 tests pass, rerun today). IT-STATUS still says "waiting: PK arbs code fix" because the 403 result is from 13:02Z, before the fix. Proposed diff for Nick's server stage (not applied anywhere): reviewer/pkarbs/unstall-2026-12-13/PROPOSED-DIFF-P983-predictfun-user-agent.diff. Step needed: IT re-runs preflight on 42042d597d or later. With a valid key that should pass /markets; the orderbooks path /v1/markets/orderbooks is unverified.

## Nick's needs
Nothing new. Server steps (rerun P983 preflight, requeue P1022, mm-walk journal read) are IT rows already approved or read-only.

Confidence 7/10 on the whole. Raises it to 9: the mm-walk journal read (cause), IT's answer on the timer, 30+ settled sets on the running build. Items are mutually exclusive by task step; the list covers the five steps asked, not other open jobs.
