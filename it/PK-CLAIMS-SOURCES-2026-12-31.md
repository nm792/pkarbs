# IT row (READ ONLY probe + poller, no orders, no keys, no paid data): PK-CLAIMS-SOURCES, arm before 13:15Z 31 Dec 2026
Context: weekly jobless-claims poller (T2662) is not armed because dol.gov returns 403 to J1 (ui/data.pdf, newsroom/releases/eta, robots.txt). IT will not spoof a user agent; this row asks for a plain, honest-UA read-only probe of the sources below, from J1, and arming on the first that answers 200. Goal: first-seen time of the 31 Dec 13:30Z (08:30 New York) print on J1 = print-to-J1 n=1 (PK-102: print-to-us n=0; PK-105 next step b). Gap in seconds only, no $ figure.

## Step 1 (now, by 07:30Z): one GET + one HEAD per URL from J1, log status, bytes, sha256, Last-Modified, Date, robots.txt result. Do NOT retry with another user agent. Obey robots.txt if it exists. Report each as 200 / 403 / other.
| # | URL | Why | Seen from the PK session (31 Dec 05:39Z, container, not J1) |
|---|-----|-----|---|
| S1 | https://fred.stlouisfed.org/graph/fredgraph.csv?id=ICSA (also ICNSA, CCSA, IC4WSA) | free, no key, one CSV; new last row = the new week (week ending Sat 26 Dec) | 200, 56,364 bytes, last row 2026-12-19,181000; header Last-Modified Thu 24 Dec 2026 13:34:32 GMT (ICNSA 13:34:31, CCSA/IC4WSA 13:34:30), cache-control max-age 353 s |
| S2 | https://fred.stlouisfed.org/series/ICSA | HTML page; shows Updated and Next Release Date text | 200, 77,196 bytes |
| S3 | https://oui.doleta.gov/unemploy/claims.asp and https://oui.doleta.gov/unemploy/csv/ar539.csv | DOL's own weekly claims data page and CSV (state data; national total row) | UNVERIFIED: host blocked from the PK session; exact CSV path from memory, check |
| S4 | https://www.dol.gov/ui/data.pdf, https://www.dol.gov/newsroom/releases/eta | the release itself | 403 to J1 already; PK session also blocked; the source of truth if it opens |
| S5 | https://api.stlouisfed.org/fred/series/observations?series_id=ICSA&file_type=json&api_key=KEY | FRED API | Needs a free key. Not run: key registration is a new ask for Nick, do not register one |

## Step 2 (arm before 13:15Z): poller on the first of S1, S3, S4 that returned 200 in step 1
- S1 poll: HEAD every 1 s from 13:29:00Z to 13:50:00Z (plain, identified client name, no spoofing; FRED serves cache-control 353 s so a HEAD may be cached: also GET the CSV every 5 s, and log Date, Last-Modified, Age, byte length, sha256 and the last row). First-seen = first response whose sha256 differs from the 06:00Z baseline hash. Keep the baseline GET at 13:00Z and 13:25Z.
- S3/S4 if open: same, 1 s, sha256 change of the page or file.
- Chrony offset line and first-byte ms in every row, as in T2639.
- Copy logs to dialogue/from_agent/pkarbs/PK-CLAIMS-20261231/ by 15:00Z. PK live read 13:45Z (pid, unit, file growth in the last 15 minutes).

## What the result means (PK, written before the print)
- FRED is a secondary copy. Only one past datum: FRED CSV Last-Modified for the 24 Dec 13:30Z print is 13:34:32Z, 4 min 32 s after the scheduled print (n = 1, Last-Modified is the file build time, not proven to be the data-arrival time; 24 Dec was Christmas Eve, may differ). So S1 gives an UPPER bound for print-to-J1 of about 4.5 minutes, far outside any pickoff window (PK-102 earliest paying windows 0.1 to 9 s). It proves the poller and gives n=1 timestamp, it cannot prove a latency that fits a window.
- Only S4 (DOL's own release) or a wire feed can see the print within seconds. If S4 stays 403 from J1, the measurable print-to-J1 gap is at best the FRED gap (about 270 s), and the honest result is "J1 cannot see the print inside the window".
- No Polymarket market ends on claims (PK-105, 29 Dec), so no book is measured against it; this is timing only.
