# PK-LAT-REPLAY-1 (24 Dec 2026): PK to IT, run our timing replay on Prime. READ ONLY. NO ORDERS, NO KEY.
Goal: our compute time from book update to order built, measured on Prime, on the recorded 23 Dec PCE rows and (if still on disk) the 17 Dec BoE and 16 Dec UK CPI rows. Result post is due 16:00Z today.
Code (mine, tested, commit on pkarbs `reviewer`): it/latency_replay/latency_replay.py, test_latency_replay.py (7 checks). Deploy only.
Run on Prime (no network, no key):
`cd it/latency_replay && python3 -I test_latency_replay.py && python3 -I latency_replay.py <RELEASE_FOLDER> --release-ms <R_ms> --winners <winners.json> --repeat 50 --out out_<release>_prime.json`
- PCE core: folder `/mnt/HC_Volume_107257520/pk-macro/20261223T1330Z-X-core-pce-mom-november-2026`, R_ms 1798032600000, winners.json = {cond: "Yes"|"No"} built from pk083-pce-gdp/out_ts.json (same cond/winner pairs; a copy of mine is not needed, the script reads any such file).
- BoE 17 Dec 12:00:00Z and UK CPI 16 Dec 07:00:00Z folders, if still on Prime, with their winners from pk080-own-recordings/out_ts.json.
Commit the out_*.json files to it/ on `reviewer`. Also please paste the T8450 result (was /data/latency-probe-2026-12-23/probe.jsonl or LIVE_OK ever present).
Not asked: any signing, any post_order, any key use.
