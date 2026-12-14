# Macro-release pickoff against the four gates (14 Dec 2026, PK thread)

**Verdict: FAILS gate 3 (2 recorded releases, minimum 8). NOT a finding. No IT run spec written, because the spec header cannot be answered YES on G3 and the latency leg is unmeasured.** Confidence 8/10 (read: STRATEGY row 7, INSIGHTS I-46/I-50/I-52/I-53, SPEC-macro-pickoff-paper-2026-11-24, paper/capture_replay.py, pickoff_strategy.py, pickoff_core.py, replays/jobs-20261204/replay.jsonl; NOT read: the raw book files, which live on Prime, not in git; I did not re-run the replay).

## What we trade (plain)
Polymarket markets that settle on a scheduled number (Core PCE, jobs, unemployment, CPI). Before the release we hold each token's own best ask. When the number prints we decide every bucket from the printed value (YES where true, NO where false) and buy the winning token at its own ask if the ask is under 0.99, up to $200 a token and $2,000 a day, as a marketable IOC. The edge is that some asks are still at old prices for a few seconds after the print. Nothing is held on the strength of a forecast.

## Gates
| Gate | Result | Basis |
|---|---|---|
| G1 no future info | **PASS by design** | Decision uses the book at or before R+L and the printed value; settlement never enters (capture_replay.py stamps ReleaseNumber at R+L; pickoff_strategy.py refuses numbers before R). Caveat: "9 of 9 won" on jobs is by construction (winner comes from the print), so it is not evidence of edge. Only price and depth are. Planted checks: 40 in pickoff_core (c412453c1e), not re-run today |
| G2 executable ask, fees, depth | **PASS for the replay, with three limits** | Nautilus on recorded own-token books, PolymarketFeeModel, 250 ms hold, $200/trade. Limits: (a) top 3 book levels only; (b) assumes no other taker hit the ask first; (c) **the print-to-us latency L is unmeasured**: stale asks lasted 3.9-6.5 s on PCE; on jobs fills fell from 9 (L 0.5 s) to 8 (2 s) to 0 (5 s). The only real source test, the 10 Dec CPI BLS poll, got HTTP 503 on 50 of 54 polls and the 3 successes at 13:30:15, 13:30:44 and 13:30:54Z still showed the old number; no poll saw the new print |
| G3 enough recorded releases | **FAIL** | Releases with seconds-level own-token books: **2** (Core PCE 25 Nov, 14 markets; jobs 4 Dec, 16 markets). CPI 10 Dec: no book file after 13:30Z on Prime (UNVERIFIED whether any exists). Fed 9 Dec: no result found. Spec minimum: 8 releases, top release under 40% of total, lower 95% bound above 0 |
| G4 register and documents | **FIXED today** | PK-010 added. STRATEGY row 7 quotes +$91.62 and +$108.44 correctly but without "2 releases, replay, L unmeasured"; those words are added to PK-010 and this file, row 7 text left to the daily STRATEGY run |

## Figures (all paper, Nautilus replay, one release each, no p-value possible)
- Core PCE 25 Nov 2026 13:30Z: +$91.62 on $130.80 staked = +70% per $, 3 fills, L 0.5 to 2 s (I-50, capture_replay.py b3ab5798).
- Jobs 4 Dec 2026 13:30Z: +$108.44 on $600.79 staked = +18.0% per $, 9 fills at L 0.5 s; +$77.68 at L 2 s; 0 fills at L 5 s (replay.jsonl, a1f6adefde).
- Stock close 27 Nov: -$1.42 on 1 fill; Swiss vote 29 Nov: $0 on 4 markets (I-52, I-53).
- Two releases is 2 data points: the sum is +$200.06 over 2 days of events, not a rate. $ per day is not claimable.

## What would fix it (data, not opinion)
1. **A print source with a measured L.** Poll BLS/BEA/DOL at 100 ms from T-2 s on the next release and log first-byte time of the new number. The 10 Dec CPI test could not measure this (503s). Fix owner: IT, jobs 8 Jan 13:30Z is the next scheduled BLS timer (P274). Pass line: median L under 2 s.
2. **6 more recorded releases** (to reach 8). Candidates before 8 Jan are in paper/calendar.json (Canada and US data, GDP, JOLTS, ISM). Recorder start rule: at least 3 h before R, health read 1 h before (I-46 fix). Count them from the files before filing, per G3.
3. Then rerun capture_replay.py unchanged over all releases at the measured L, report per-release P&L, top-release share and bootstrap bound.

Next step and owner: IT confirms, in its status row, which releases from calendar.json it can record before 8 Jan and whether a 100 ms BLS first-byte log runs on 8 Jan. Nick does not need to act. No new spec until that count exists.
