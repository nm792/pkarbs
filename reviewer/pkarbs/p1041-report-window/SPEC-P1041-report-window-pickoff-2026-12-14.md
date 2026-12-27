# P1041 v2 spec: earnings report-window pickoff replay (14 Dec 2026, 05:5xZ)

**Decisions first**
1. P1041 now tests the report-window pickoff only. The beat-entry version (+58.7% per $ on 278 trades, and the cd8cec7905 replay of it) is WITHDRAWN: see WITHDRAWN-P1041-beat-entry-2026-12-14.md. Nick said yes 14 Dec 05:28Z (relayed by Duet).
2. Entry has no lookahead. Release time R is known before the event (Gamma `endDate`; exact timestamp optional). Buy YES at the first recorded row at or after R + 300 s if the YES ask is in [0.03, 0.50). The outcome is read only at settlement; the entry function has no outcome argument and a test enforces that.
3. Earlier half and later half are scored separately (split at the median decision time), and both must be positive. Fees are Gamma's per-market rate x p(1-p) on every ladder level. Fills walk only the YES token's own asks, $200 cap per trade, $2,000/day cap, and live size = paper size / 1.4 (the 1.4 is Nick's figure via Duet 14 Dec; no run in my files supports it, so it is UNSUPPORTED as a measurement).
4. No $/day is claimed. The script prints one only with measured own-token depth, and labels it FLOOR/UNPROVEN below 100 trades.

**Goal:** find and build un-publicised automated edges toward $500/day, paper only until proven.
**Where we stand:** no PK strategy has a proven positive $/day (reviews/pk-strategy-list.md, 14 Dec). For this idea: pre-news entry fails the later half (D-1 20Z later half -7.0%, p 0.64; rework-20261205/README.md, closed.json 25 Nov pull, trade tapes 5 Dec). The report window is the only part that held: D 11-13Z later half +22% to +29% (same README, section 1). That number is on PRINTS with a clock cut, not own asks, with mixed pre-market and after-close reporters, so it is a lead, not a result.
**Most important item:** whether the recorded books show a YES ask under 50c that is still stale 5 minutes after the scheduled release, with real depth, in both halves. Everything else is secondary.

## What it tests
Hypothesis H1: after the EPS number is public, cheap YES asks on "beats quarterly earnings?" markets are stale, so a taker who buys them just after release earns more than the fee plus the price implies. Mechanism evidence so far is only the print-level jump at D 10-13Z. The pickoff does not need to know the EPS: it buys every cheap YES at R+5 min, so it is a price-only rule. (A stricter variant that conditions on a known beat needs a fast EPS source: not tested here, no paid feed.)

## Frozen rule (all constants fixed before any run)
| Item | Value |
|---|---|
| Universe | markets in P121 `earnings_beat/books.jsonl` (YES token rows, oi 0), resolved (closed, final 1/0) |
| R | `--release` file if given (exact), else Gamma event `endDate` (nominal). Event with neither is skipped, never guessed |
| Decision | first YES row with t >= R + 300 s, at most 120 s late; ask in [0.03, 0.50) |
| Fill | first row with t >= decision + the market's own secondsDelay (CLOB `/markets`, per rule in sports-hold notes; 0 if none); ask must still be in band |
| Size | walk own YES asks in band, <= $200; then live = paper / 1.4 |
| Fee | Gamma feeSchedule rate x p(1-p) per share, per ladder level |
| Day cap | $2,000 of live cost per UTC day |
| Control | same rule with R - 86,400 s (day before, same markets) |
| Sweep, all reported | delta = 60, 300 (primary), 900, 3600 s. 4 tried, so a winner outside 300 s needs p < 0.0125 |

## Gates (each can fail; script prints PASS/FAIL per gate)
- G1 at least 100 trades after haircut and day cap. Below that the answer is UNPROVEN whatever the sign.
- G2 earlier half and later half both per-$ > 0.
- G3 MC type 2 placebo (outcome redrawn at the price paid) p < 0.05.
- G4 report window beats the control clock: paired by event, 95% CI of the difference above 0. This is the placebo for "cheap YES just wins" (calibration at 0-50c was +7 to +12 pts in the 25 Nov file calib.txt, so cheap YES alone can look good).
- G5 net excluding the top 3 trades > 0.
- G6 event-clustered 95% CI lower bound > 0.
Pass = all six. Anything else is not a strategy. Passing only licenses a Nautilus paper cell, never live.

## Known limits (stated before the run)
- Books are 1 row per minute, so a 5 s taker delay is not resolved; a hold above 0 uses the next minute row. Coarse, labelled.
- Gamma `endDate` is nominal. Sample: ADI endDate 14:00Z and it closed 14:02Z; CRWD 21:00Z. For some markets `closed` is days before `endDate` (ZS closed 23 Nov, endDate 2 Dec), which leaves no rows at R and they are skipped. Not verified that endDate equals the real release time for most names.
- Stage 2 (not built): exact R from the SEC EDGAR 8-K item 2.02 acceptance time per ticker, passed with `--release`. I did not write or test the fetch.
- Books exist only on Prime since 23 Nov: one earnings season tail, so n is probably under 100 (G1 then returns UNPROVEN, and the script says so).
- Own-token depth: only what the recorder captured; the NO book is not used.

## Run (IT, read-only, after the 11:00Z reset; same light gate as P147; no orders, no keys, no server code)
```
cd <pkarbs checkout>/reviewer/pkarbs/p1041-report-window   # at the commit named in the IT order
python3 -I test_report_window_replay.py                    # expect "20 checks passed"
B=/mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper/earnings_beat/books.jsonl
python3 -I report_window_replay.py --books $B --fetch /tmp/rw_outcomes.json
for D in 60 300 900 3600; do python3 -I report_window_replay.py --books $B --outcomes /tmp/rw_outcomes.json --delta $D > /tmp/rw_d$D.txt; done
```
Paste back the first 14 lines of each of the 4 files, plus `wc -l $B` and the first and last `t` of the books. If the file is missing or under 1 day, say so and stop.

## Evidence for this spec
- Test run: `python3 -I test_report_window_replay.py` here, 20 of 20 pass, script commit 989a533c4c (pkarbs, branch `reviewer`). Mutation check: moving the entry earlier, flipping the haircut, and removing the fee each made a named test fail.
- No replay on real books has been run by me; that needs Prime. All performance numbers above are quoted from the 5 Dec rework (inputs named there) and are prints, not asks.

**Confidence: 7/10** that the spec is correct, its parts do not overlap, and it covers the test. To reach 9: (a) a dry read of the P121 books header (row fields, whether `asks` are full ladders, row count, date span) to confirm the script's input schema; (b) one check that Gamma `endDate` is within a few minutes of the real release for a sample of 20 markets; (c) the 1.4x paper/live ratio traced to a run.
