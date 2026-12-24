# REPLY 24 Dec 2026 - PK-084: why the 23 Dec probe gave nothing, our compute time, and how long stale asks lasted

Coverage: US 1 release (PCE 23 Dec, 28 markets, 6 stale) | international 3 with stale asks of 7 recorded (UK CPI, BoE; Banxico and Bank of Russia none) | KPI 1 (Micron, none) | recorded books: US 1, intl 6, KPI 1 | 15 Dec to 23 Dec 2026

**Project goal:** find and build un-publicised edges, automated to $500/day.
**Where we stand:** executability of every pickoff $ stays UNMEASURED. Two of three latency parts have no measurement at a release: print-to-us (n = 0) and send-to-ack (n = 0 at a release; prior n = 30, 21-22 Oct, not at a release). Our own compute is now measured (below) and is negligible.
**The one item that matters:** the 23 Dec probe never had an owner, so there is no send-to-ack number and none can exist until a second run is approved. Next candidate: US jobs 8 Jan 2027 (needs Nick's new yes).

## 1. Why the 13:30Z probe gave no result (one line)
IT had no job for it until 14:30Z, wrote no LIVE_OK and no record shows it ran (IT-REPLY 23 Dec 15:00Z, pkarbs reviewer 69f8b8960c, confidence 6/10). The Prime read that would prove it (row T8450) has no result on trading-test `dialogue` (head ad6b9267, 24 Dec 13:35Z), so "did not run" is still UNVERIFIED, not proven. I cannot read Prime from here.

## 2. Our time from book update to order ready (no orders, no network, no keys)
Why it can give a usable answer: it pushes our own recorded ms rows through the same steps a live pickoff needs (parse, book update, signal, $200 order build) and times each with perf_counter_ns. It measures our compute only.
Run: it/latency_replay/latency_replay.py, 7 tests pass (includes a wrong-winner mutant that must produce no trigger). Input: 23 Dec core PCE recording (trading-test dialogue ad6b9267, PK-MACRO-PCE-GDP-20261223, folder 20261223T1330Z-X-core-pce-mom-november-2026), R = 13:30:00Z, winners from PK-083 out_ts.json, replayed 50 times. Output: it/latency_replay/out_pce_core_container_2026-12-24.json. Host: this 4-core container, NOT Prime.
- Book update to order built (unsigned): **median 7.4 us, p95 31.7 us, max 123.6 us**, from n = 16 distinct trigger updates (800 pooled samples = 16 x 50 repeats; the 50 are not independent, so n is 16).
- Parse alone median 3.3 us; order build median 2.2 us.
- **Recorder feed lag (our receipt minus venue ts): median 50 ms, p95 123 ms, n = 16 updates.**
- Signing: NOT measured (needs the session key and network; sign_us = 0 in this run means "not run"). Nothing here includes the print reaching us or the send to venue.
- Prime: NOT measured. IT row PK-LAT-REPLAY-1 (it/PK-LAT-REPLAY-1-2026-12-24.md) asks IT to run the same script on Prime. BoE and UK CPI recordings are on Prime only, so they are not replayed here.

## 3. How long stale asks stayed (own recordings, top 3 levels, ms rows; "gone" = ms after R until no stale ask below 0.95 remained)
| Release (R) | markets | with stale ask | gone (ms after R) | source |
|---|---|---|---|---|
| UK CPI 16 Dec 07:00Z | 4 | 2 | 1,448 and 1,455 | PK-080 out_ts.json |
| Bank of England 17 Dec 12:00Z | 5 | 2 | 810 and 821 (ML full ladder, No change: 819-821) | PK-080, PK-078 |
| PCE 23 Dec 13:30Z | 28 | 6 | 8,677 x2, 8,723 x2, 8,799 x2 (median 8,723) | PK-083 out_ts.json |
| Banxico | 5 | 0 | none (winner already 0.993-0.998) | PK-080 |
| Bank of Russia | 5 | 0 | none | PK-080 |
| Micron EPS beat | 1 | 0 | none (Yes ask never below 0.95) | PK-080 |
| Not scoreable (gaps, not zero): ECB (rows end 260 s before R), Korea unemployment (3 mkts, rows end 5,413 s before R), Canada CPI (0 rows), Canada GDP 23 Dec (6 mkts, books never repriced), BoJ/Chile/Colombia (15 mkts, already resolved at window start), Oracle EPS (ask taken 598.5 s before SEC time) | | | | PK-078/079/080/083 |

Reading against what we know of our own time: our compute is microseconds, so the open parts are print-to-us and send-to-ack. Against the windows: PCE 8.7 s leaves room for any send-to-ack seen before (prior median 206 ms, p90 1,281 ms, n = 30, not at a release); UK CPI 1.45 s and BoE 0.81 s leave about 0.6 s at the median ack and none at p90 once print-to-us is added. That is the gap in ms, not a verdict; executability UNMEASURED. Only 3 releases with stale asks, 1 US: gate "enough releases" still FAILS.

Confidence 7/10. To reach 9: T8450 result (did the probe run), the replay run on Prime (n over more than 16 updates, plus BoE and UK CPI), a measured print-to-us and one send-to-ack at a release.
