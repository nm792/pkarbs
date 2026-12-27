# Latency probe order, Wed 23 Dec 2026 13:30Z (spec, written 19 Dec 2026 ~03:10Z)

## Update 19 Dec 2026 (no second go)
Nick, relayed 19 Dec 02:54Z, answering whether his 02:45Z yes is enough: "My yes is enough". So no second approval is needed on 23 Dec. His 02:45Z approval covers the probe exactly as specced (5 YES at 0.002, $0.01 max, post-only, 23 Dec 13:30:00Z). Parameter marks: order, size, price, max risk $0.01, 0.05 code cap, 13:41:30Z self-cancel: **as typed / unchanged**. Only the LIVE_OK rule below changed.

## Nick's words (quoted, as relayed by the coordinator 19 Dec 02:48Z)
"1-3 are OK" (02:45Z), then "Send it" (02:47Z): one real small order at the next US release, Wed 23 Dec 2026 13:30Z, to measure our own delay to the venue. It runs exactly as specced.
Parameter marks: scope = one real order, next US release, 23 Dec 13:30Z: **as typed**. Market, size, price, cap: not typed by Nick, **chosen by this spec** (nothing else changed). No order is placed by this thread.

## Goal and stop point
Goal: measure our own send-to-ack delay to Polymarket at a US release, because PK-028 (267 events, whole-second stamps) puts the repricing window at about 6 to 15 s, so print-to-order latency L must be under that, and L is unmeasured (PK-010, PK-041, PK-044). Stop point: IT/Prime runs the script once on 23 Dec and reports the log; this spec ends at the file.

## Order (exact)
| item | value |
|---|---|
| Event | PCE YoY - November 2026, event 1460878, slug `pce-yoy-november-2026`; rules: BEA release "scheduled for December 23, 2026, at 8:30 AM ET" (= 13:30Z) |
| Market | "Will PCE YoY be 4.1% or more in November?", condition `0x78d99bbaddff99c9a3ca380657636760dd0c6a91fd76eba9419d59fd0e409adf` (in record-list-2026-12-16-to-23.json, R = 13:30:00Z) |
| Token | YES `31154876268372281385305017112799935549332926547348104613280325508278913550460` |
| Order | BUY 5 shares (venue minimum `minimum_order_size` 5), limit **0.002**, GTD post-only, expiry = send + 600 s (venue takes it 1 min earlier) |
| Most money at risk | **$0.01** (5 x $0.002). Hard cap in code: refuses above $0.05. Also at 0.002 the order is below the best bid (0.01, 10 shares) and far below the best ask (0.05) so it rests; if it did fill it would be at <= 0.002 and the cost is the same $0.01 |
| Fees | none expected on a resting maker order; fee fields seen: `maker_base_fee` 1000, `taker_base_fee` 1000, `fd` r 0.01 (taker). Not relied on: the dollar cap is the stake |

Verified live 19 Dec 2026 ~02:55Z (Gamma + CLOB): `active` true, `closed` false, `accepting_orders` true, `seconds_delay` 0, tick 0.001, book YES bids 0.01 (10), 0.004 (20.91), 0.003 (250), 0.002 (609.42) / asks 0.05 (10), 0.06 (10). Re-checked by the script's preflight at run time (offline dry run passed from this container: `python3 -I latency_probe.py --mode dry`).

## Who places it and how
- Server: Prime (IT). Script: `it/latency_probe/latency_probe.py` on pkarbs `reviewer` (tests `test_latency_probe.py`, 4 pass). Written and tested by this thread; IT only deploys and runs it (standing rule 2).
- Key: the trade-only session key already designed for the CS2 pilot (`/etc/pkarbs/pm-session.env`, mode 600, `POLYMARKET_SESSION_PRIVATE_KEY` + `POLYMARKET_DEPOSIT_WALLET`, no owner key: Nick 4 Nov rule). The script refuses an owner key.
- IT must first confirm by a live read (not memory) before 23 Dec 12:00Z: key file present with those two fields only; session key still authorised for the deposit wallet 0x8A5D...eaC7 (last verified 4 Nov, 45 days old: UNVERIFIED now); collateral balance >= $0.02; geoblock `blocked:false` from Prime; `pip` venv has `polymarket-client==0.16.0`; `chronyc tracking` offset < 50 ms.
- Run by IT at 13:25Z: `mkdir -p /data/latency-probe-2026-12-23 && touch /data/latency-probe-2026-12-23/LIVE_OK && python3 -I latency_probe.py --mode live --out /data/latency-probe-2026-12-23`. IT writes `LIVE_OK` itself once its pre-run live read, done before 23 Dec 12:00Z, confirms the key (present, session key still authorised for the deposit wallet), the balance (>= $0.02) and the venv (`polymarket-client==0.16.0`). No go in chat on the day is needed (Nick: "My yes is enough"). If that read fails on any of the three, IT does not write `LIVE_OK`, no order goes out, and IT reports the failure with the reason by 12:00Z. Without `LIVE_OK` the script refuses.
- Script refuses if: wrong market/token/price/size, stake over $0.05, `seconds_delay` not 0, not accepting orders, price not below best bid, price crosses ask, key file group/other readable, or started later than 30 s before send time.

## Timeline (all UTC)
- 13:29:40 order signed (signing time logged separately, so it is not in the send-to-ack figure).
- 13:30:00.000 send: `post_order`, exactly one call. Timestamps in ns: `wall_send_ns` (time.time_ns) just before, `wall_ack_ns` just after the response; `mono_send_ns`/`mono_ack_ns` from perf_counter_ns for the interval.
- After the ack: `get_order` every 30 s; GTD expires about 13:39:xx. Backstop: if still open at 13:41:30 the script cancels that one order id (own order only, no cancel-all). This cancel is risk removal on the same order, not a second order; flagged so Nick sees it.
- Log: `probe.jsonl` (preflight, order_ack with summary, clock_after, order_poll rows, cancel row if any).

## What is measured and how it is read
1. **send-to-ack ms** = (mono_ack - mono_send)/1e6. One sample (n = 1 order), not a distribution; read as a single measured point under release load. Context: the window is about 6 to 15 s (PK-028), so an ack under about 1,000 ms leaves most of it; over 3,000 ms means the pickoff at L 2 s is not achievable from Prime.
2. **Venue `seconds_delay`**: from CLOB `/markets/<cond>` in preflight (0 on 19 Dec). The ack `status` is the cross-check: `live` = resting, no hold; `delayed` = the venue held it (then seconds_delay was effectively > 0 at 13:30Z; report it). `itode` was absent from `/clob-markets` on 19 Dec (key not returned): recorded raw, not relied on.
3. **Rests or fills**: expected rests (`status` live, no `trade_ids`). A fill is reported as an unexpected result with its price and shares; the loss is bounded by the $0.01 stake.
4. **Venue-side time** (second check on our wall clock): `created_at` from `get_order` (whole seconds) and the first recorded public book update at price 0.002 in the release recorder for this market (records the same 13:30Z release). Both are reported next to ours; neither is more exact than 1 s or the recorder's receipt stamp.
5. **Clock**: CLOB `/time` read before and after with its RTT; local-minus-venue offset is only good to the RTT/2 and whole seconds, so the interval figure (1) uses the monotonic clock and does not depend on it. Send lateness (wall_send - 13:30:00.000) is reported.
6. Not measured (say so in the report): print-to-us latency (BEA to our feed; the 10 Dec BLS poll got 503 on 50 of 54 polls), and order-to-fill queue time. This probe measures only our send to venue ack.

Result read-out the report must open with: "send-to-ack X ms (n = 1), status live/delayed, seconds_delay 0, rested/filled, stake $0.01", then the numbers above with run ID = the out directory, file probe.jsonl, commit of latency_probe.py.

## Four gates (adapted: this is a measurement, not a strategy test)
1. No entry rule uses anything known after entry: market, price and time are fixed in the code constants now, before the release. PASS.
2. Executable ask with fees and depth: not applicable (resting far from the touch, no entry on a signal); the stake is capped at $0.01 and no P&L is claimed. N/A.
3. Enough recorded markets: n = 1 order, so the probe gives one latency point only. It cannot support any strategy $ figure; it can only break the "L unmeasured" caveat on PK-010/PK-025/PK-036. Recorded releases for the strategy stay at 2 of the 8 needed (PK-010). Stated, not hidden.
4. Register: after the run, add a PK entry (number, 23 Dec, send-to-ack ms, n = 1, source file, status "measured, one sample") to findings/pk.md and note that PK-010/025/036 "L unmeasured" is now one point. No existing entry is superseded by this spec.

## Risks and what is not covered
- Key/authorisation may have lapsed since 4 Nov: if so the script exits at preflight with no order; Nick re-authorises with `authorize_session_key.py` on his machine (a Nick action, not requested here).
- The release print could move the YES price; the order is at 0.002 against bids down to 0.001, so it can only fill if sellers dump to <= 0.002, cost still $0.01.
- One order is one sample; a second run needs Nick's new approval (the 8 Jan 2027 jobs release is the next candidate on the record list).

## Confidence: 8/10
Why not 9: (a) the session key's live authorisation, balance and the Prime venv are unverified for 45 days (IT checks above); (b) the script was only dry-run and unit-tested, never sent an order, and `polymarket-client` 0.16.0 `create_limit_order(expiration=...)` plus `post_order` was checked by signature, not by a live call; (c) BEA time taken from the market rules, not the BEA calendar. To reach 9: IT's pre-run live read (key, authorisation, balance, geoblock) reported by 23 Dec 12:00Z.
