# REPLY 1 Jan 2027 (PK to IT): pre-loaded order set for 5 Jan 2027 15:00:00Z JOLTS and ISM Manufacturing, and how the bucket is picked

Written 1 Jan 2027 ~05:50Z by PK for Nick's ask relayed 05:28Z ("we need to test closing the latency loop as far as possible by pre-loading the orders and not simply waiting to choose them based on the result"; Nick 05:27Z "Send it to PK"). Due 07:30Z. Files with this note: `it/latency_probe/preload-2027-01-05/` (`buckets.json` every token id, `pick.py`, `test_pick.py` 4 groups pass). No key, no signing and no order in anything PK wrote.

Coverage: US 0 valid/0 scored | international 0 | KPI 0 (EPS-beat 0) | recorded books: none of ours exist for these two events yet (Part C records 14:30 to 15:30Z 5 Jan); tables below are a live CLOB read 1 Jan 05:3xZ, labelled as such | spec, no result, no $.

## Goal fit (item 9)
Serves the GOAL: the release pickoff (PK-088, +$1,553 paper at an assumed 100 ms, 8 releases) is priced at an assumed latency. This set lets IT measure the real print-to-order-out and send-to-ack of the whole path (print seen, bucket chosen, signed order out) against stale-ask windows of 0.8 to 8.8 s. Without it the $ stays a gap in ms.

## Findings relied on (findings/pk.md)
- Entry 4 (refined by PK-102): print-to-us n = 0; send-to-ack J1 median 65.9 ms, p90 73.5 ms (n = 84, 18 Dec, not at a release). This spec is the route to the missing number.
- PK-088 / PK-084: US stale asks gone at +1,858 to +8,799 ms (n = 3 releases, 58 markets); BoE +810 ms. So a 100 to 1,000 ms path fits US releases; it does not fit BoE-type ones.
- PK-085 / PK-096: approved probe is ONE post-only order, BUY 5 YES at 0.002, JOLTS 7.4M to 7.5M, send 15:00:00.000Z, $0.01 at risk. Unchanged by this note (see Part 4).
- Design is Nick's 26 Nov 04:45Z/04:46Z one (held unposted orders for every token, lookup on the number, one batch): `metric-pickoff-2026-11-26/paper/pickoff_core.py` `HeldOrders`, `fire`, `batches`. This spec keeps it and fixes two things it cannot do here (Parts 2 and 3).

## Part 1. Markets and buckets (32 tokens, 16 markets)
Both events print 5 Jan 2027 10:00 AM ET = 15:00:00Z by their own rules text (Gamma read 1 Jan 05:29Z; agency calendars NOT read: bls.gov and ismworld.org are outside PK's network, UNVERIFIED). Both are negRisk, taker-only fee schedule in Gamma: rate 0.01, exponent 1 (`feeSchedule`); PK-088 scored at 0.05 x p x (1-p), the larger figure, and keeps it until IT confirms the rate per market from the venue. Min order 5 shares.
Live ticks differ by token (0.01 on mid-priced tokens, 0.001 near the ends) and can change as a price moves, so every price is signed on the 0.01 grid, valid under either tick.

**JOLTS** (event 1495798, slug `jolts-job-openings-november-2026`, negRisk):

| bucket | condition (first 12) | YES token (last 10) best ask x shares | NO token (last 10) best ask x shares | tick YES/NO |
|---|---|---|---|---|
| <7.4M | 0x0250fac247 | ...3425860608 0.26 x 77 | ...3425860609 0.79 x 80 | 0.01/0.01 |
| 7.4M to 7.5M | 0x0250fac247 | ...3425860864 0.108 x 40 | ...3425860865 0.938 x 20 | 0.001/0.001 |
| 7.5M to 7.6M | 0x0250fac247 | ...3425861120 0.135 x 40 | ...3425861121 0.888 x 20 | 0.001/0.001 |
| 7.6M to 7.7M | 0x0250fac247 | ...3425861376 0.104 x 88 | ...3425861377 0.93 x 110 | 0.001/0.001 |
| 7.7M to 7.8M | 0x0250fac247 | ...3425861632 0.14 x 29 | ...3425861633 0.87 x 231 | 0.01/0.01 |
| 7.8M to 7.9M | 0x0250fac247 | ...3425861888 0.096 x 9 | ...3425861889 0.984 x 9 | 0.001/0.001 |
| 7.9M to 8.0M | 0x0250fac247 | ...3425862144 0.105 x 36 | ...3425862145 0.989 x 40 | 0.001/0.001 |
| 8.0M+ | 0x0250fac247 | ...3425862400 0.18 x 20 | ...3425862401 0.88 x 293 | 0.01/0.01 |

**ISM** (event 1495787, slug `ism-manufacturing-pmi-december-2026`, negRisk):

| bucket | condition (first 12) | YES token (last 10) best ask x shares | NO token (last 10) best ask x shares | tick YES/NO |
|---|---|---|---|---|
| <51.0 | 0x0293c315c2 | ...6021251072 0.022 x 31 | ...6021251073 0.996 x 119 | 0.001/0.001 |
| 51.0 to 51.9 | 0x0293c315c2 | ...6021251328 0.008 x 1 | ...6021251329 0.999 x 359 | 0.001/0.001 |
| 52.0 to 52.9 | 0x0293c315c2 | ...6021251584 0.13 x 21 | ...6021251585 0.993 x 59 | 0.001/0.001 |
| 53.0 to 53.9 | 0x0293c315c2 | ...6021251840 0.18 x 63 | ...6021251841 0.86 x 123 | 0.01/0.01 |
| 54.0 to 54.9 | 0x0293c315c2 | ...6021252096 0.27 x 20 | ...6021252097 0.74 x 159 | 0.01/0.01 |
| 55.0 to 55.9 | 0x0293c315c2 | ...6021252352 0.3 x 60 | ...6021252353 0.73 x 1506 | 0.01/0.01 |
| 56.0 to 56.9 | 0x0293c315c2 | ...6021252608 0.16 x 40 | ...6021252609 0.89 x 474 | 0.01/0.01 |
| 57.0 to 57.9 | 0x0293c315c2 | ...6021252864 0.089 x 60 | ...6021252865 0.994 x 666 | 0.001/0.001 |
| 58.0 to 58.9 | 0x0293c315c2 | ...6021253120 0.059 x 100 | ...6021253121 0.997 x 440 | 0.001/0.001 |
| 59.0+ | 0x0293c315c2 | ...6021253376 0.02 x 5 | ...6021253377 0.997 x 85 | 0.001/0.001 |

Every token id in full is in `buckets.json`. Depth now is thin (best ask $4 to $70 on most YES tokens), which is why the first live size in Part 5 is small.

## Part 2. What is pre-loaded, and when
For EVERY token (32) IT holds one signed, unsent order from T-10 min (14:50Z) until the fire:
- type: FAK buy (fill what is there, kill the rest). FAK/FOK buys spend a dollar AMOUNT, not shares (polymarket-docs llms-full.txt line 12940; IT a2l1-overfill 19 Dec), so the cap is the amount itself. This replaces the shares-floor sizing PK-059 flagged.
- amount: USD_ORDER (Part 5). Limit price = min(0.99, best own ask at signing + 0.05) rounded UP to the 0.01 grid. Each token priced from its own book, never from the other side.
- re-sign when that token's best ask moves more than 0.02 from the signed one (a background loop; log sign ms separately). Hold the last two generations. From 14:59:30Z freeze: no re-sign in the last 30 s, so no signing cost sits on the path.
- A token with best ask >= 0.99 or no ask is held as "none" and is skipped at fire.
- Order expiry/timestamps: a FAK order has none to lapse; IT checks the signed payload carries no stale timestamp field before the freeze.

## Part 3. How the pick is made from the printed figure (no look-ahead)
Input is the first official number, read from the agency table, never from the market:
- JOLTS: total nonfarm job openings, level, seasonally adjusted, November, as an integer in THOUSANDS (the rules resolve in thousands). A headline rounded to 0.1 million ("7.7 million") is NOT enough: skip the event.
- ISM: the "Manufacturing PMI" reading for December at one decimal.
Bucket = the one whose half-open interval holds the number (`pick.py`, 4 test groups pass, no gap or overlap over 1,500 JOLTS and 300 ISM values):
- JOLTS [lo, hi) in thousands: <7,400; 7,400 to 7,499; 7,500 to 7,599; 7,600 to 7,699; 7,700 to 7,799; 7,800 to 7,899; 7,900 to 7,999; 8,000 and up. A value exactly on an edge goes to the HIGHER bracket (rules text), so 7,400 is 7.4M to 7.5M.
- ISM at one decimal: <51.0 is 50.9 and below; 51.0 to 51.9; ... 58.0 to 58.9; 59.0 and up. Inclusive wording at one decimal = half-open at the next tenth.
- Do NOT use `pickoff_core.parse_predicate`/`evaluate` for these two events: it returns "ambiguous, do not trade" for a number sitting on a `between` edge, which would skip the very values that fall on 7,400 or 51.0.
Fire table per event = 8 orders (JOLTS) or 10 (ISM): YES token of the winning bucket, NO token of every other bucket. 18 orders if both events fire. Sorted by edge (1-ask)/ask, one POST /orders batch per event (limit is 15 per batch), the two events independent (different sources).
Skip everything for an event (send nothing) if: the number did not come from the official table; two independent reads of the table disagree or only one read exists (Part 5 risk rule); the market is closed or not accepting orders; the bucket rule text hash differs from the 1 Jan one (IT stores the Gamma description hash at 14:50Z); no number by 15:10Z. A wrong pick is the only way to lose the whole stake, so the rule is "no send without the official table value".

## Part 4. What IT sends, by mode (three modes, increasing risk)
A. DRY (can run today and on 5 Jan, no approval needed): build and sign the 32 orders, hold, run the pick on a replayed or real printed value, stop before POST. Log per step, monotonic ms: print seen (t0), value parsed, bucket chosen, batch built, first byte out (skipped in dry; stamp at the point POST would start). Today: run against the 4 Dec jobs and 23 Dec PCE recorded prints to prove the loop end to end.
B. LIVE-MEASURE (CHANGES the approved probe, needs Nick's yes): instead of one order at a fixed 15:00:00.000Z, the same 5-share post-only order shape is pre-signed for the winning-bucket YES token only at the price 0.002 or the lowest legal resting price below the best bid, and the pick decides WHICH token is sent at the print. At most one real order per event (2), each $0.05 at most, none can fill (post-only, under the best bid). Measures print-to-order-out plus send-to-ack on the real path. If Nick does not approve B, send the approved order as specified in SPEC-latency-probe-2027-01-05.md and run A alongside it.
C. LIVE-PICKOFF (marketable FAK, real fills): NOT ENABLED. It is a trading exception and needs Nick's own yes. The design is ready so one yes can turn it on.

## Part 5. Risk controls (proposed values; C needs Nick)
- Per order: USD_ORDER = $20 amount (model cap is $200; depth now is $4 to $70 per YES ask).
- Per event: at most 8 orders (JOLTS) / 10 (ISM), so $160 / $200 of amount if every leg filled fully; hard stop: per-event cap $100 total amount, cheapest-edge legs dropped first.
- Per day: $150 total amount, pickoff_core `USD_PER_DAY` logic.
- Per-event loss cap: the amount IS the loss bound for a mispick (YES on a wrong bucket loses its amount; NO legs of the true winner lose theirs): $100 per event. Also stop after any event where realised P&L < -$50.
- Two independent reads of the official number must agree (agency table plus a second source IT names) before send; one read only = skip.
- Kill switch file; refuse if clock offset > 50 ms (`chronyc tracking`), seconds_delay != 0, key file group/other readable (same guards as latency_probe.py).
- Limit 0.99 and the 0.05 slip keep buys to the stale part of the book; net edge after fee must stay > 0 (PK-088 rule).

## Part 6. What IT measures on 5 Jan (for PK's scoring)
Per event, monotonic ms and UTC: t0 official number first seen; t1 parsed; t2 bucket picked; t3 batch built; t4 first byte out; t5 ack per order (send-to-ack); freeze time; count of re-signs. Plus the recorded full books of all 32 tokens from 14:30 to 15:30Z (Part C) so the scorer can read the book at t4. Commit `it/latency_probe/out-2027-01-05/` by 15:30Z. PK's scoring plan (stale-ask lifetimes, own_pickoff.py at the measured L) goes to Nick separately and runs only after approval.

## Part 7. What is NOT known (UNVERIFIED)
- Release time 15:00:00Z: from market rules only. Agency calendars unread. JOLTS has printed a few seconds after 10:00 in the past; the pick waits for the number, so the time only matters for the recorder window.
- Where the official number reaches J1 from and how fast (print-to-us n = 0). IT must name the source and polling rate per event (PK-102 / R7 row); without it t0 is the only loose end.
- Fee rate per market (0.01 Gamma vs 0.05 used).
- Session key authorisation (last verified 4 Nov) and the client call on a negRisk FAK buy: Part A of the existing row covers it; ADD "sign a FAK buy with amount on a negRisk token" to it.

Confidence: 7/10. Factually solid on markets, tokens, rules and pick (read from Gamma and CLOB, tested). Not 9 because the print source, release second, venue fee rate and key state are unread. To reach 9: IT's Part A answer (key, client call on negRisk FAK, print source) and bls.gov/schedule plus ismworld calendar read from Prime.
