# PK rows for IT, 22 Dec 2026 02:55Z: MarketLens pull for PK-078 (PK thread; REPLY file, nothing else edited)

Goal: find and build un-publicised edges, target $500/day automated. Standing now: stale-quote pickoff is measured on 5 releases only (3 central-bank decisions, 2 EPS-beat markets, 14-18 Dec 2026; reviewer/pkarbs/pk078-ml-pickoff/out_held_windows.json), because the PK session cannot reach MarketLens (proxy 403, host not allowed) and holds no key. Most important: the MarketLens key is on Prime, so only IT can widen the sample today.

Nick, 22 Dec 02:38Z: "WTF is PK arbs doing? we identified significant opportunities possible in macro and corporate KPIs and I have absolutely nothing." Read-only work, no orders, nothing paid, no cell touched.

Code (committed, tested with a fake client, 11 checks; NOT run against the live API because this session is refused the host): `reviewer/pkarbs/pk078-ml-pickoff/ml_pull.py`. Your own 19 Dec pull script is an accepted substitute if it gives the same file format (line 1 type=base, then snapshot / delta / trade).

| # | Row | Ask | Return |
|---|---|---|---|
| 1 | Plan check | Is the MarketLens key on Prime Free or Pro? Rows left of the one-time 2M allowance? | one line in it/ |
| 2 | Archive check (costs no rows) | `python3 ml_pull.py probe archive-probes-mar-nov-2026.csv OUT` : 36 condition ids, one per class per month, March to November 2026. Tells Nick whether the $39 archive really holds macro and earnings books before he pays | OUT/probes.csv and errors.jsonl on trading-test branch marketlens-releases-20261222 |
| 3 | This week's pull | `python3 ml_pull.py pull pull-list-free-tier-2026-12-22.csv OUT --max-rows 1200000` : 99 markets, 19 events; rows with a release time are pulled 10 min each side (30 min for KPI); the 34 PCE and Canada GDP markets release on 23 Dec 13:30Z, so run the same command again after 14:00Z that day; 18 markets wait on row 4 | OUT/ on the same branch with MANIFEST.csv |
| 4 | Four release times | Bank of Japan, Central Bank of Chile, Central Bank of Colombia December decisions and Korea November unemployment: read the publication time on the issuer's own page, put it in the CSV (release_iso, window 10 min each side), rerun row 3 | URL and timestamp text per release |
| 5 | Wire times | Oracle 14 Dec, Micron 17 Dec, General Mills 17 Dec: the newswire timestamp of the earnings release (Business Wire / PR Newswire / GlobeNewswire). The held Oracle book moved at 21:05:03.528Z, 598.5 s before the SEC acceptance time, so the SEC time is not the release instant | URL and timestamp text |
| 6 | Any error | If a call fails, commit errors.jsonl as written (exact call and error) | file path |

Wanted by 22 Dec 08:00Z so the 10:00Z report can use it. If the key is Free and a market is older than 7 days, the expected error is 403 HISTORY_WINDOW_EXCEEDED: commit it, do not work around it.
