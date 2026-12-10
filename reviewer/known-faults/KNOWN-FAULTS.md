# KNOWN-FAULTS.md: faults we have already found, and the replay test for each

Standing rule (Nick, 10 Dec 2026 00:52:23Z, card "Yes, standing rule", cmsg_013Uyk4Z71q532SC6wKjVkyhL647uq6St2J46sHHJozWrb):
**every new or cloned cell must pass a known-faults check in replay before its start card. No start card without the pasted output of `known_faults_check.py`.**
Nick's reason: "why do we have to keep learning the same lessons over and over?" Example: the pair-cost-over-$1 fault was found on K1S on 2 Dec, again on DeepLOB on 9 Dec, and again on XRP 15m on 10 Dec.

Built 10 Dec 2026 by the Reviewer from lessons-5dec, REGISTER.md, DECISIONS.md, MODELLING-PRINCIPLES.md, SETTLED.md and the HANDOVER-* post-mortems. Same file in trading-test, mfw-clone and pkarbs (`reviewer/known-faults/`) and in `/mnt/project-files/reviewer/KNOWN-FAULTS.md`. Paper only. The script reads files and changes nothing.

## How to use it (every new cell, clone or variant, before the card)

1. Replay the cell on its live code (see KF-06) over a fresh out-of-sample window (KF-17) covering its live hours (KF-07).
2. Fill in a manifest JSON (template: `manifest_template.json`, keys below).
3. Run:
   ```
   python3 -I known_faults_check.py --type two_sided \
     --orders <replay orders_report.csv> --positions <replay positions_report.csv> \
     --decisions <replay decisions.jsonl> --manifest <manifest.json> \
     --units <systemctl list-units of the target host> [--books ...] [--live-decisions ...] [--log ...] [--truth-check ...]
   ```
   Types (comma list allowed): `two_sided` (MFW-style Up+Down maker), `maker` (one-sided maker), `taker`, `mece` (PK sets), `temperature`, `live`.
4. Paste the whole output into the start card or the message carrying it. `GATE PASS` = every applicable fault PASS.
   `FAIL` or `MISSING` on any line = no start card. The exception: a fault the cell has **by its approved design** (e.g. K2S has no pair cap, so KF-01 fails). Then the card names the fault ID, its measured size from the output, and asks Nick to accept it. It is never left out.
5. When a new fault is found, add a KF row here and a check to the script in the same commit, with a planted test in `test_known_faults_check.py`.

Run the self-test after any change: `python3 -I test_known_faults_check.py` (20 planted cases, must print ALL PASS).

## The faults

| ID | Fault | First found | Repeats | Symptom | Replay test (what the script does) | Applies to | Source |
|---|---|---|---|---|---|---|---|
| KF-01 | Pair cost over $1 on two-sided cells | 2 Dec, K1S ("fix obvious errors first (K1S pair >$1)") | 5 Dec ("we knew about the pairs >$1 problem days ago"); 8 Dec GM-front-stoikov (pair_cap override); 9 Dec DeepLOB C4 (17/25 markets, 09:05 pair 1.437); 10 Dec XRP 15m (5/6 markets, up to 1.283) | Matched Up+Down pairs bought for more than $1, so a matched pair loses even before leftovers | Per market, sum of each token's average buy price over the two legs; FAIL if any market > $1.00 (`--pair-tol`, `--pair-max-share` to set a tolerance). Prints worst pair and matched-pair P&L | two_sided | lessons-5dec 09:58Z; HANDOVER-DEEPLOB-TRACE-20261209; HANDOVER-XRP15M-IDLE-20261210; mfw-gm-stoikov-postmortem |
| KF-02 | One-sided leftovers | 2 Dec, K2S lopsided | 9 Dec survival replays (leftover-leg fault); 9 Dec DeepLOB (two-leg leftovers -31.87); 10 Dec XRP 15m (leftovers -67.80, two markets -71) | Heavier leg left unpaired at expiry and loses | Per market, unpaired shares x heavy-leg average price; P&L from the settled payout. FAIL if any market's leftover cost > $25 or total leftover P&L < -$25 (`--leftover-max`) | two_sided | mfw-survival-rules-9dec; HANDOVER-XRP15M-IDLE-20261210 |
| KF-03 | No-bid fills | 9 Dec (Nick 13:49Z) | - | Nautilus 1.231 gives no fill when the core best bid (or ask) was never set, so a buy on a token whose book never showed a bid gets nothing | Manifest `nobid_fix` must be true (nobid_prime sentinel, sha de5af564a45b9ff0, or its BacktestEngine equivalent). Counts tokens where every IOC/FOK buy got 0 fill, and with `--books` the zero-fill buys whose own ask was at or under the limit. FAIL on any | taker, mece, temperature (all Nautilus paper and replays) | PAPER-NOBID-FIX-20261209; HANDOVER-PAPER-NOBID-20261209 |
| KF-04 | Resting remainder overfill / fill bigger than depth | 23 Nov (HMM: a 10-share print booked as 21,387 shares) | 9 Dec PK pickoff_live K3x (IOC remainder rests and fills as MAKER; 41 of 777 MECE fills MAKER) | Paper fills that live could not get: an IOC remainder resting as a maker order, or fills larger than the shown depth | FAIL on any IOC/FOK order with a MAKER fill, any fill above order size, and (with `--books` ask_size) any taker buy above shown ask size | taker, mece, temperature | HANDOVER-PK-MECE-PM-20261209; REGISTER C8 |
| KF-05 | Worst-case loss guard: missing, miscounted, or latching on room | 2 Dec (MC1/MC1J ran a pre-guard runtime and bust at -300) | 4 Dec latch; 10 Dec XRP 15m: hard guard latched at room $0.05 while hourlies said "$5.40 from the line" | The hard guard measures worst case (cash minus open bids, unpaired shares at 0), not realized. Bids are sized to the room, so a cell within about $5 of the floor latches on its next bid even if it never fills | Manifest `guard_hard`, `guard_floor`, `guard_in_code_sha` must be true/set. Rebuilds the realized path from positions (with seed); FAIL on a breach > $5 past the floor; flags end room under $5; counts loss_stop events and room-sized bids (quantities off the 0.01-share grid). Hourlies report guarded cells by worst-case room | every guarded paper cell | mfw-loss-guard-fault; HANDOVER-XRP15M-IDLE-20261210 |
| KF-06 | Decision parity of the replay against live code (buffer substitution) | 5 Dec 04:15Z (live btc_move read a 600-quote deque; replay substituted the full feed) | 6 Dec 08:39Z (cross-feed mismatch wrongly raised as a parity failure: that is fill fidelity, measured, not this gate) | Replay results that the live code would never produce | Manifest `replay_code_sha` must equal `live_code_sha` and `substitutions` must be `[]`. With `--live-decisions` (live log on the same inputs), decision parity must be 100% (timestamps ignored) | every cell | lessons-5dec 04:15Z, 05:01Z; mfw-btc-move-buffer-fault |
| KF-07 | Backtest hours vs live entry hours | 2 Dec 10:40Z (Houston backtest had 10:30-16:30 books; live enters at midnight; on 24h books A lost -$447/26) | 2 Dec: YES legs backtested at 5 shares while live buys $200 | Edge measured in hours the cell never trades | Manifest `live_hours_utc`; FAIL if any live entry hour has fewer than `--min-per-hour` replay events. Prints days and weekdays covered | every cell | backtest-coverage-check; temperature-houston-gap |
| KF-08 | Each token priced from its own asks (YES included) and settled on its own outcome | 17 Nov (Nick fixed fact) | 7 Dec: asks_all YES = Gamma bestAsk; HYS-ALL +1,084 became -113, FAST highs YES +964 became -9,274 | YES (or any token) priced from another source or mirrored from the other side | Manifest `price_source` = `own_book`, `settlement_source` = `own_outcome`. With `--books`, FAIL on any taker buy below that token's own best ask | every cell | SETTLED A1; temperature-yes-reprice |
| KF-09 | SPECI truth rule | 7 Dec (truth bug: settled outcomes match METAR+SPECI 1,598/1,607 vs routine-only 1,520) | 8 Dec: market rules text says SPECI does not count (since 23 Oct); live feeds.py excludes SPECI. Dispute open | Model truth and settled outcome disagree on days a SPECI set the extreme | Manifest `truth_rule` declared (metar_speci, routine_only, hko) and `pnl_graded_on` = `polymarket_outcome`. With `--truth-check`, FAIL if model truth differs from the settled bucket on more than 1% of station-days | temperature | HANDOVER-SPECI-RULE-20261208; temperature-forecast-v2 |
| KF-10 | Exchange V3 signing for live | 8 Dec 11:25Z (A2-L1 order rejected: "invalid POLY_1271 signature") | - | Protocol-v2 positions hash on Exchange V3 (domain "3"); Nautilus 1.231 + py-clob-client-v2 1.2.1 sign for V2 | Live cells only: manifest `v3_routing` true and the start log shows `LIVE V3 ROUTING: on` (`--log`) | live (MFW and PK too, if ever live) | a2l1-checklist; HANDOVER-A2L1-CHECKLIST-20261208 |
| KF-11 | Duplicate daily-restart units | 2 Dec (MC1/MC1J/q82 units re-created on reboot by an unknown path) | 7 Dec: PK MECE daily script (~00:05Z) named the old unit/code and would start a duplicate cell (card cmsg_01WydN3BJwhAV3nZG6ydEQMUJxJYviPkAbDELxV9zKguNi) | Two copies of one cell trade the same wallet, or an old version comes back | `--units` listing of the host: FAIL if two running units share a cell base name (timestamps stripped), if the new unit's base is already running, or if manifest `daily_script_unit` names a different unit | every cell | HANDOVER-PK-20261207-0650Z; mfw-loss-guard-fault |
| KF-12 | Sells scored as buys | 3 Dec (settle.py sign bug: PK MECE -$108, not +$245; fixed pkarbs reviewer 9dd1456e23, I-61) | 9 Dec: the hourly still ran the bc11d8ae84 copy: -$118.42 reported vs +$132.17 true | Flatten/exit SELL fills counted as purchases | FAIL if manifest `score_tool_sha` is a known-bad scorer (bc11d8ae84) or `reported_pnl` differs from the Nautilus positions total by > $0.50. Prints side-aware vs SELL-as-BUY trading cash. SELL fills present and no scorer stated = MISSING | every cell with SELL fills (MECE, exits) | HANDOVER-PK-MECE-PM-20261209; HANDOVER-PK-REPORT-FIX-20261210 |
| KF-13 | Restarts merged (or double counted) in scoring | 2 Dec (F-ANCHOR: repeated position ids double counted, -239.78 vs -115.28 by account) | 4 Dec K3S-fix2 run figure double counted; 9 Dec PK hourly: MECE-000 from different restarts merged (53 sets vs 84), and old fills-prev files pulled into a daily line | Wrong P&L, wrong set counts, a lifetime figure read as one day | FAIL on duplicate non-snapshot position_id rows, on fills before manifest `window_start`, and when strategy ids repeat across files unless `score_keys` includes `file` | every cell | mfw-loss-guard-fault; HANDOVER-PK-MECE-PM-20261209 |
| KF-14 | Loss seed carried wrong on restart or clone | 1 Dec (seed read one segment of the positions report) | 2 Dec M213 restarts seeded ~0 ("union-of-0-files"; GLFT should be 110.23 etc.); 4 Dec unsettled pairs valued in the seed | The 30% guard counts from the wrong start | Manifest `start_kind`: new/clone must seed 0; restart needs `loss_seed` within $1 of `account_seed` (take the lower of account vs positions per run) | every cell | mfw-seed-partial-segments; mfw-seed-unsettled-pair; mfw-loss-guard-fault |
| KF-15 | Latency not applied (150 ms taker, 29 ms network) | 23 Nov (Nautilus live SandboxExecutionClient ignores LatencyModel) | Standards since set: M62 150 ms taker (card 29 Nov), M63 29 ms network; PK moved to them by card 5 Dec 04:44Z | Paper fills faster than live can be | Manifest `taker_delay_ms` 150 (takers), `network_ms` 29, and `latency_applied_by` not `sandbox_latencymodel` | every cell | nautilus-sandbox-latency-inert; lessons-5dec |
| KF-16 | Delay test at a resolution coarser than the delay | 17 Nov (SETTLED B1: 5-minute bars cannot measure a delay of seconds) | 22 Nov PK sports: 60 s windows cannot resolve the 1-2 s a taker needs | "No edge after delay" (or edge) that is a statement about bars | Manifest `delay_test`; if true, `bar_resolution_s` < `delay_s` and `planted_fail_case` true | any test of a delay | SETTLED B1; register-lessons 22 Nov |
| KF-17 | Approved on in-sample days | 8 Dec 02:07Z (LST-11 approved on a split inside 13-29 Nov; fresh week 30 Nov-7 Dec gave +$7/48) | 2 Dec BA/QD passes failed out of sample | Card numbers that do not hold on fresh days | Manifest `fit_window_end` < `oos_window_start`, and `oos_window_end` no more than 3 days before the check date (`--oos-max-age`). The window goes on the card | every cell | lessons-5dec 8 Dec 02:07Z; temperature-broad-screen |

## Manifest keys (one JSON per replay)

| Key | Used by | Example |
|---|---|---|
| cell | header | "K2S-tp3-svpc" |
| live | KF-10 | false |
| pair_cap | KF-01 (printed) | 0.93 or null |
| nobid_fix | KF-03 | true |
| guard_hard, guard_floor, guard_in_code_sha | KF-05 | true, 90, true |
| replay_code_sha, live_code_sha, substitutions | KF-06 | "f2dc8fa0", "f2dc8fa0", [] |
| live_hours_utc | KF-07 | "16-23" or "all" |
| price_source, settlement_source | KF-08 | "own_book", "own_outcome" |
| truth_rule, pnl_graded_on | KF-09 | "metar_speci", "polymarket_outcome" |
| v3_routing | KF-10 | true |
| unit, daily_script_unit | KF-11 | "mfw-k2s-tp3-svpc-20261210T010000Z.service" |
| score_tool_sha, reported_pnl | KF-12 | "9dd1456e23", -12.40 |
| score_keys, window_start | KF-13 | ["file","strategy_id"], "2026-12-09T15:00:00Z" |
| start_kind, loss_seed, account_seed | KF-14 | "restart", -84.60, -84.60 |
| taker_delay_ms, network_ms, latency_applied_by | KF-15 | 150, 29, "replay_harness" |
| delay_test, bar_resolution_s, delay_s, planted_fail_case | KF-16 | false |
| fit_window_end, oos_window_start, oos_window_end | KF-17 | "2026-12-01", "2026-12-02", "2026-12-09" |

## What the script cannot see

It checks the replay's own files and the manifest. A manifest value is a claim: the card must name where each SHA and setting came from (commit, start row, env file). It does not prove the strategy has an edge, does not replace the 3-market live-vs-replay check after a start (lessons-5dec 11:37Z), and does not measure fill fidelity (cross-feed gaps are measured, not gated).

## Seen on real files (10 Dec)

- XRP 15m Prime positions report 20261210T00 (`--type two_sided`): KF-01 FAIL 5/6 markets over $1, worst 1.283, matched-pair P&L -18.91; KF-02 FAIL leftover P&L -65.69 (= -67.80 two-leg leftovers + 2.11 one-leg market), worst market 36.72. Matches HANDOVER-XRP15M-IDLE-20261210 to the cent.
- PK mm 9 Dec fills-prev-1796833249 (`--type mece`): KF-04 FAIL, 1 IOC order filled as MAKER (the known K3x fault); 4 SELL fills, so KF-12 needs the scorer SHA.
