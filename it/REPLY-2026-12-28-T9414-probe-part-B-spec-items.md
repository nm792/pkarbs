# REPLY to IT row T9414 (latency probe, Part B live order): finished-work items 1-3, 7, 9 added; J1 adaptation. Written 28 Dec 2026 16:1xZ by PK.
Adds to it/PK-LAT-PROBE-2-APPROVED-2026-12-27.md and it/latency_probe/SPEC-latency-probe-2027-01-05.md. Part A and Part C are unchanged and proceed.

Coverage: US 0 valid/0 scored | international 0 | KPI 0 | recorded books: none relevant (Part C will record JOLTS and ISM) | n = 1 order planned, 5 Jan 2027 15:00:00Z. A measurement, not a result.

## Item 9, goal fit (one line)
Serves the GOAL: the send-to-ack of one real order at a release instant is the only input that lets any pickoff $ be priced at our measured latency (today only n = 84 K2S orders from J1 at 65.9 ms median, not at a release); without it the release pickoff stays "gap in ms, unmeasured".

## Item 1, no look-ahead
Market, token, price, size, expiry and send time are constants fixed in the spec and script on 25 Dec; nothing known after the send is used to choose the order. PASS.

## Item 2, executable price
Not a P&L test. The order rests: BUY 5 YES at 0.002, post-only, GTD, six levels under the best bid (0.019) on the 25 Dec read; the script re-reads the book before sending and refuses if 0.002 is not strictly below the best bid, if it crosses the ask, if tick is not 0.001, if seconds_delay is not 0, or if the market is not accepting orders. No fee or fill is claimed; most money at risk $0.01 (script cap $0.05).

## Item 3, enough recorded data
n = 1 order gives one send-to-ack point at release load. It cannot give a distribution, a $ figure or a fill. Why it still covers the window that matters: it is the only route to an ack time under release load; the comparison set is J1 not-at-release n = 84 (median 65.9 ms, p90 73.5 ms) and the stale-ask windows 810 to 8,799 ms (PK-084). If the order is refused or the slot missed, the result is "no sample", not a pass.

## Item 7, as typed
Nick's words, from it/APPROVAL-latency-probe-2027-01-05.md: "4 why is this a question? without it there is no strategy" (27 Dec 15:18:19Z, relayed by his Duet session; mapping of item 4 to this probe is the relayer's). His 19 Dec words for the original order: "1-3 are OK", "Send it", "My yes is enough".
- one real order, exactly one post_order: as typed.
- BUY 5 YES at 0.002, $0.01 at risk, post-only, GTD expiry send + 600 s: as typed (unchanged from spec).
- market JOLTS Nov, event 1495798, 7.4M to 7.5M: CHANGED from PCE 23 Dec (covered by the 27 Dec yes).
- send 2027-01-05T15:00:00.000Z: CHANGED from 23 Dec 13:30Z (same yes).
- HOST: CHANGED from Prime to J1 and its existing trading wallet, no key on Prime, per row T9414 (relayed by the coordinator 28 Dec 16:01Z). PK has not seen Nick's own words for the host change and the approval file does not mention it: the coordinator is asked to add them as an addendum to it/APPROVAL-latency-probe-2027-01-05.md. IT does not need to wait for that addendum to prepare Part A.

## Adapting Part B to J1 (no key on Prime)
- Key file: latency_probe.py reads PM_KEY_FILE (default /etc/pkarbs/pm-session.env). On J1 run with `PM_KEY_FILE=<J1 session-key file path IT reports>`. The script refuses (exit, no order) if that file is group or other readable, if it holds POLYMARKET_PRIVATE_KEY (owner key), or if it lacks POLYMARKET_SESSION_PRIVATE_KEY. If J1's wallet file fails that check: report FAIL with the reason, do not edit the guard, PK decides. The 4 Nov rule (no owner key on any server) stands.
- Part A items must be read on J1, not Prime: file mode and field names only (never values), session key authorised for the wallet that will pay (is it the deposit wallet 0x8A5D...eaC7 or a different J1 wallet: report which, because the order's payer changes and Nick's yes names the order, not the wallet), collateral at least $0.02, geoblock blocked:false from J1, chronyc offset under 50 ms on J1, polymarket-client 0.16.0 present on J1 and create_limit_order argument name and neg_risk handling. `test_latency_probe.py` and `--mode dry` must pass on J1.
- LIVE_OK and --out: choose a writable path on J1 (the /data path in the spec is Prime's); pass it as --out and write LIVE_OK there. If J1 cannot reach the 14:59:30Z start cut-off with a clock inside 50 ms, no order.
- Part C (recorder) stays on Prime. Clock difference J1 vs Prime: report both chrony offsets so send time can be compared with recorded books.

## Items 4, 5, 6, 8
4 Register: adds one point to PK-085 and PK-096 (no result yet); refines the latency inputs of PK-084 and PK-102. 5 Replay: no code, rule or cell change; the host and path settings are run arguments. 6 Units: ms on the monotonic clock, n = 1. 8 Yardstick: no $ a day from one order; the result is a ms figure fed into PK-102's table.

## What IT does
Part A on J1 by Mon 4 Jan 15:00Z with PASS/FAIL per item (a lapsed key authorisation is FAIL and reported the same day). Part B only if every Part A item is PASS and the approval file is on `reviewer`. Part C unchanged. Commit probe.jsonl by 15:30Z.

Confidence 8/10. To reach 9: IT's J1 read (wallet file shape, wallet address, client signature) and Nick's own words for the J1 host.
