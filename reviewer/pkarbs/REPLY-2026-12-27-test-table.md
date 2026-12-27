# REPLY 2026-12-27 (09:40Z): table of every PK test against Nick's asks

Checked against Nick's brief: on track, with one repair item (below) that matters more than any row.

**Goal (one sentence):** find and build un-publicised edges that reach $500 a day automated (Nick's brief; PK's best remaining lead is the macro-release stale-price pickoff).
**Where we stand (measured):** paper +$1,553.43 total at +100 ms, +$1,578.00 at +500 ms, +$1,018.21 at +1,000 ms on 8 scored releases, 78 markets, 19 paying, 25 Nov to 23 Dec 2026 (register PK-088/PK-089, pkarbs reviewer 2f163ce18c, reviewer/pkarbs/pk088-all-own-recordings/). No strategy has a measured $ per day. Our own print-to-book time at a release is n = 0.
**Single item that matters most:** commit 204aaec3 (PK-093, 27 Dec 08:50Z, author "Claude") cut the pkarbs `reviewer` branch tree from 50,059 entries (86eed5cc, 26 Dec) to 11. The scorers, results and replies behind PK-080 to PK-091 are gone from the branch tip. Nothing is lost (86eed5cc and every earlier commit are intact), but the rule "data and code committed before a test runs" fails at the tip until it is restored. Restore commit: see section 4.

Coverage: n/a (a table, no test run) | figures above restated from PK-088/PK-089, not rerun | 25 Nov to 23 Dec 2026.

## 1. Nick's spec, as typed (27 Dec 09:00Z, via Duet), each parameter marked
"by 10:00Z, post a table of every test you're running or have planned. For each one, give the ask of Nick's it serves (his words and date, from your ledger), the data it uses and where that data lives in git, and whether it follows the 24 Dec method. Stop any test that serves no ask of his and say so in the table. Any data a test needs must be committed before the test runs. Where you need something from IT, write the IT row with a due time and keep going on the rest; don't report it as a blocker."
- Scope: every test running or planned: as typed (18 rows, section 3A to 3C; closed lines in 3D)
- Per row: ask (words, date), data and git location, 24 Dec method yes/no: as typed
- Stop tests with no ask: as typed (rows 9, 12 below)
- Data committed before the run: as typed (rows 3, 14 gated on a commit)
- IT rows with due times, no blocker report: as typed (section 5)
Where the ledger holds Nick's ask only as a paraphrase, the cell says "ledger wording". Ledger = /mnt/project-files/ledger/pk-arbs.md (seeded 22 Dec; it has no entries after 22 Dec, so asks of 25 and 27 Dec come from the register and the scheduled-task text, and say so).

## 2. What "the 24 Dec method" is (and what I could not find)
I found no message of Nick's dated 24 Dec that names a method. The method in the register dated 24 Dec is PK-083 (own recorded books, "PK-080 model as typed"), and I use it as the test:
1. Recording committed to trading-test first (5652dfc0b2b0, 24 Dec 08:34Z), scorer committed after (c723d6f2, 09:42Z).
2. Our own recorded books only, YES and NO tokens separate, top 3 levels, asks below 0.95.
3. $200 taker dollar spend, fee 0.05 x p x (1-p), delays +100/+500/+1,000 ms stated as inputs, paper.
4. Coverage line first, spec quoted as typed, no $ per day, executability stated (our print-to-book time n = 0).
5. Code with tests and a REPLY file on the `reviewer` branch.
"Follows 24 Dec method" below means points 1 to 5. If Nick means something else by it, say so and I rescore the rows marked yes.

## 3. The table
Ask words are Nick's, with date. "Git" gives repo, branch, path, commit.

### A. Release pickoff family (main line)
| # | Test | State | Nick's ask it serves | Data and where in git | 24 Dec method? |
|---|---|---|---|---|---|
| 1 | Pickoff scorer on all own-recorded releases (PK-088, PK-089) | DONE, standing | 14 Dec 14:13Z: "PK's best remaining lead is picking off stale prices at macro releases... assuming they are not complete bullshit too." 22 Dec 16:16Z (ledger wording): rerun on our own recordings. 25 Dec 13:28Z: no "fills unmeasured" beside a P&L | Recordings: trading-test `dialogue-work`, dialogue/from_agent/pkarbs/PK-MACRO-RELEASES-20261222 (a22a89dbea) and PK-MACRO-PCE-GDP-20261223 (5652dfc0b2b0). Code: pkarbs `reviewer` 2f163ce18c, reviewer/pkarbs/pk088-all-own-recordings/ (own_pickoff.py, depth_capped.py). **Tip of `reviewer` no longer holds it: section 4** | Yes (it is the method) |
| 2 | Score each next recorded release: Tesla Q4 deliveries about Fri 2 Jan (date unconfirmed), JOLTS and ISM Tue 5 Jan 15:00Z, jobs Fri 8 Jan 13:30Z, CPI Tue 13 Jan, TSMC Thu 14 Jan 06:00Z, Anglo Wed 4 Feb 07:00Z | PLANNED, no data yet | Same asks as row 1, plus 19 Dec 04:04Z: international macro and KPI contracts in scope on the same model as US | None exists yet. IT commits each recording to trading-test before I score; I score within 24 h of landing (PK-094 rule). Dates from register PK-087, PK-090, PK-091 (not re-verified against BLS or BEA calendars) | Yes |
| 3 | Score 23 Dec Canada GDP and PCE full depth from a MarketLens pull (PK-094) | PLANNED, gated on IT | 19 Dec 04:04Z (intl in scope); 14 Dec 14:13Z. Nick 22 Dec 02:54Z declined the $39 archive ("Not now"): this uses the free key only (last 7 days) | NOT in git yet: no result file on either `reviewer` branch (checked 27 Dec 09:00Z). Window closes about Wed 30 Dec 13:30Z. Pull lands in trading-test `dialogue-work`, dialogue/from_agent/pkarbs/PK-MARKETLENS-20261223/ (IT row R1). Scoring does not start before the commit | Same model, different book source (full depth, not own top 3). Will report both and say so |
| 4 | Latency probe, 5 Jan 15:00Z JOLTS, 5 YES at 0.002, $0.01 at risk, post-only (PK-085) | PROPOSED, **not approved** | 19 Dec 06:05Z: "$ without executabiltiy is just more time wasting". Nick's 19 Dec yes covered 23 Dec only; that run did not happen (PK-081, PK-084). A new slot needs his yes | Spec, script, tests: pkarbs `reviewer` a7f99e55ee, it/latency_probe/ (**also removed from the tip: section 4**). Output file IT commits to trading-test before I report | Measurement, not a backtest. Follows PK-084 method (n stated, no $) |
| 5 | Latency replay on Prime (PK-LAT-REPLAY-1): our compute and signing time from the 23 Dec PCE recording | PLANNED, gated on IT | 19 Dec 06:05Z (executability) | Script and tests: pkarbs `reviewer` 2d0ba72ffc, it/latency_replay/. Recording: row 1 data. Container baseline median 7.4 us (n = 16), not Prime | Yes (PK-084) |
| 6 | Company-KPI pickoff (Tesla, TSMC, Anglo and others from PK-087's 36 events, 165 markets) | PLANNED, same job as row 2 | 19 Dec 04:04Z (KPI in scope) | PK-087 list: pkarbs `reviewer` 1293f905, project-files reports/PK-087-open-kpi-markets-2026-12-25.csv. Recordings do not exist (1 KPI release recorded, Micron $0, n = 1) | Yes |

### B. Live paper cells and older scored lines
| # | Test | State | Nick's ask it serves | Data and where in git | 24 Dec method? |
|---|---|---|---|---|---|
| 7 | Mentions forward test (10c) | Stopped 17 Dec, nothing running; close-out entry not written | 3 Dec: frozen rule off (register, strategy list row 8) | trading-test `reviewer`, it/results (no mentions folder at the tip); STRATEGY.md via PK-057 | No (paper cell, hold to resolution) |
| 8 | MECE buy-all-NO paper cells | Stopped 17 Dec by Nick | 3 Dec 15:24Z: "TRY TO FIX MECE" (memory); stopped 17 Dec | trading-test `reviewer`, it/results/PK-MM, PK-MM-NI, PK-MM-WALK; totals UNSUPPORTED (PK-054, PK-077) | No |
| 9 | **Late-resolving leader cells PK-LATE-J1, J1P, P3, P3-D1 (WTI, daily)** | Not in the 27 Dec 08:17Z cell-health list (17 units, none of them PK); last fills file 24 Dec; liveness UNVERIFIED | **None found in the ledger.** Origin is Reviewer order R-036 (22 Nov), not Nick's words | trading-test `reviewer`, it/results/PK-LATE-J1/ (to 2026-12-24), PK-LATE-J1P, PK-LATE-P3, PK-LATE-P3-D1. Settled P&L blank in the export | No |
| 10 | Weekend perps, SPY Up/Down catch-up, daily Up/Down nowcast, chess, mirror pairs, tweet brackets, forecast edges, cricket/rugby/AFL books | Nothing running or planned | None open: closed by Nick or parked (strategy list section C, 26 Dec) | Results in project-files; not re-opened | No |
| 11 | Earnings-beat line and P1041 replay | CLOSED | 14 Dec 14:04Z: "Drop it ... but FFS let's learn from it" | PK-006, PK-017 (pkarbs `reviewer` 2f163ce18c tree) | No new test planned |
| 12 | **PandaScore death-counter signal and cancelled-match swap fix** | Review-ready since 17 Dec, never scored; **cannot run: no input files** (PK-013, PK-037) | Ledger row 8 (owner thread, no Nick words); 10 Dec note in memory ("unbuilt") | None exists. PandaScore owes the event counter | No |
| 13 | Fast-data taker re-read (PandaScore, TheSports, LSports January notes; Oddin logs if received) | Proposed for Mon 18 Jan 2027, awaits Nick | Memory: "LSports DECLINED, REVISIT JANUARY 2027"; 14 Dec 05:16Z ask for $100-a-day strategies | No data held; Oddin terms hearsay (PK-019) | No |

### C. Scheduled jobs and recorders
| # | Job | State | Nick's ask it serves | Data and git | 24 Dec method? |
|---|---|---|---|---|---|
| 14 | Arena-rule markets: PK-092 report and the 30 Dec 14:00Z re-read (Eastern time) | Report DONE; re-read scheduled | 27 Dec: arena re-read on 30 Dec in US Eastern (scheduled-task text; his exact words are not in the ledger) | Baseline report is in project files and in the backup, not on `reviewer`. This commit adds it at reviewer/pkarbs/arena-rules/REPORT-2026-12-27-arena-rule-markets.md, so the 30 Dec read compares against committed data | No (a rules-text and leaderboard read, no book replay). Prices come from own asks at run time |
| 15 | Daily backup 00:15Z to trading-test | Scheduled, first run done (8c8802a90a, branch claude/project-thread-7ml7nn) | 27 Dec: "where is the daily repo update for each project so we have a backup of the strategy?" | backup/pk/ on that branch | n/a |
| 16 | JOLTS probe result check, 5 Jan 16:00Z | Scheduled | Row 4. If Nick has not said yes by 4 Jan 15:00Z it reports "not run" | none until row 4 runs | n/a |
| 17 | Macro and KPI release recorder (pkmacro) on Prime | UNVERIFIED (not in cell-health, which lists mfw and temp units only). 23 Dec Canada GDP stopped at 13:00Z, before the print | 14 Dec 14:13Z; 19 Dec 04:04Z | IT's recorder code is not on the `reviewer` tip (it/PK-REC-*). Recordings ship to trading-test `dialogue-work` | n/a (supplies row 1 data) |
| 18 | Register and strategy-list upkeep (PK-086, PK-091, PK-093) | Done 26 and 27 Dec | 14 Dec 05:22Z: "what other strategies can potentially be $100 per day profit each? we have lost track of so many of these"; 27 Dec 08:46Z "build the findings registers" | /mnt/project-files/findings/pk.md; repo copy reviewer/pkarbs/findings/pk.md | n/a |

### D. Closed lines, nothing runs
Gas (dropped 22 Nov); NBA maker (closed 24 Nov); weekly perp "hit" (closed 23 Nov); PandaScore CS2 kills (FAILED, PK-012); delay grid (stopped, PK-058); every $ per day from public prints (UNMEASURED by Nick 19 Dec 04:10Z). No compute is spent on these.

**Stopped in this table for no ask of Nick's:** row 9 (late-resolving cells: IT keeps them stopped, no restart; the only work is one read-only export of settled P&L so PK-057 and PK-077 can close) and row 12 (death-counter and swap fix: no data, so no run). Row 13 stays unstarted until Nick confirms.

**Gap against Nick's 20 Nov 00:58Z rule** ("every capture must have a scheduled scorer producing an interim number at least daily"): the release recorder has no scheduled scorer. Its output is event-driven, so the substitute is the 24 h rule in row 2. If Nick wants a daily job, say so.

## 4. Repair: the `reviewer` branch tip lost its files
Facts: 86eed5cc (26 Dec 08:19Z) tree = 50,059 entries. 204aaec3 (27 Dec 08:50Z, "PK register: Section 1 settled views ... PK-093") tree = 11 entries, with 0 additions and 0 deletions reported in its stats, so the tree was cut by how it was built, not by a visible delete. 73878350 (IT status, 08:54Z) inherited it. The same trap is in backup/pk/pk-backup-state.md ("a --no-checkout clone makes the commit delete everything"). Cause of 204aaec3 is not confirmed.
Fix (additive, fast-forward): one new commit on `reviewer` whose tree is 86eed5cc's tree plus the tip's three files (findings/pk.md, findings/README.md, it/IT-STATUS.md), this REPLY, the IT rows, and the arena report. Nothing of anyone else's is edited or deleted. Check after the push: tree entries at the new tip are at least 50,059 and reviewer/pkarbs/pk088-all-own-recordings/own_pickoff.py is present.

## 5. IT rows (due times in UTC; I keep going on everything else)
Written as it/PK-TABLE-IT-ROWS-2026-12-27.md in this commit.
| Row | Ask of IT | Due |
|---|---|---|
| R1 | MarketLens pull for the 34 PCE and Canada GDP markets after 23 Dec 14:00Z (item 3 of it/REPLY-2026-12-22-pk078-marketlens-pull.md, reissued). Commit to trading-test `dialogue-work` under PK-MARKETLENS-20261223/ | Mon 28 Dec 12:00Z (free-key window closes Wed 30 Dec about 13:30Z) |
| R2 | Arm the release recorder from the agency calendar, not Gamma endDate, start 10 minutes before R, run to R+60 minutes, no disk-floor stop inside that window: Tesla about 2 Jan, JOLTS and ISM 5 Jan 15:00Z, jobs 8 Jan 13:30Z, CPI 13 Jan, TSMC 14 Jan 06:00Z. Confirm armed per event. (Restates PK-REC-KPI-2) | Armed confirmation Thu 31 Dec 12:00Z; each recording committed within 6 h after R |
| R3 | Latency probe pre-run read and LIVE_OK, only after Nick's yes (PK-LAT-PROBE-2) | Mon 4 Jan 15:00Z |
| R4 | Run it/latency_replay/latency_replay.py on Prime against the 23 Dec PCE recording and commit the JSON (PK-LAT-REPLAY-1) | Mon 28 Dec 18:00Z |
| R5 | Read-only: is any PK paper cell (PK-LATE-J1, J1P, P3, P3-D1, mentions, PK-MM*) running? Export settled results to 26 Dec. Keep all stopped | Mon 28 Dec 12:00Z |
| R6 | Read-only: is the pkmacro recorder running on Prime now (pid, file growth in the last 15 minutes)? | Sun 27 Dec 14:00Z |

## 6. Confidence
8/10 that every row is factually right, 7/10 that the rows are complete. Not verified: whether Prime runs anything PK-owned (rows 9, 17: IT rows R5 and R6 settle it); the exact words of Nick's 25 and 27 Dec asks (ledger stops at 22 Dec); what Nick means by "24 Dec method" (section 2); the cause of 204aaec3. To reach 9: IT's R5 and R6 answers, and Nick's one-line reading of the 24 Dec method.
