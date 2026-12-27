# PK-079: pickoff rerun on our own recordings, 22 Dec 2026 (report 16:45Z; stop point)

Coverage: US 0 valid/scored | international 0 new (3 central-bank decisions, 15 markets, pulled and gate-failed; 5 earlier PK-078 releases unchanged) | KPI 0 new (EPS-beat 0 new) | recorded books readable by PK: US 0, intl 0, KPI 0 (own-recorder copies are on Prime only; MarketLens copies of 5 releases held); rest public tape | period 14 to 18 Dec 2026

**Nick's words (22 Dec 16:16Z, via Duet):** "Send it to PK" = rerun the pickoff tests on our own recordings for UK CPI, Bank of England, ECB, Bank of Mexico, Micron EPS, Bank of Russia, Korea unemployment, Canada CPI, plus the 15 pulled markets, corporate KPI included, same model. Parameters: model ml_pickoff.py as typed ($200 order, fee 0.05 x p x (1-p)): as typed. Latency 100/500/1000 ms assumed: as typed. Scope all recorded history per market: as typed. Nothing changed, so there is a result to report: it is a recording gap.

**Project goal:** find and build unpublicised Polymarket edges, target $500/day automated.
**Where we stand (measured):** pickoff has 1 paying release in 5 scored (BoE 17 Dec, +$1,106.90 on a $200 order at 100 and 500 ms, $0 at 1 s, n = 1 market; PK-078, run PK-078, pkarbs reviewer e5859708f4, out_held_windows.json). Executability UNMEASURED until the 23 Dec 13:30Z probe. This job adds no new scored release.
**The one item that matters most:** none of our own recordings can be read from a cloud session. They sit on Prime, and neither repo's reviewer branch holds a copy of any (checked 22 Dec 16:2xZ: trading-test reviewer d026d10004 and pkarbs reviewer 91299ba100). So the own-recording rerun cannot run until IT commits the files. Row sent to IT: it/REPLY-2026-12-22-pk-own-recordings-export.md.

## 1. What each recording covers (what I could read)
| Source | Events | Readable now | Coverage |
|---|---|---|---|
| MarketLens held windows (trading-test marketlens-releases-20261219 @798240532e) | BoE 17 Dec, Banxico 17 Dec, Bank of Russia 18 Dec, Micron EPS, Oracle EPS (+ ECB, GIS, no usable rows) | yes | YES-token books only, ms times, about -300 s to +586 s round release; already scored in PK-078 |
| MarketLens free-key pull (trading-test marketlens-releases-20261222 @229a4af4c2, OUT/) | Bank of Japan (5 markets), Chile (5), Colombia (5) = 15 markets, 14,230 rows | yes | 45 to 60 min window ending at ML resolved_at; mostly 1-minute snapshots, deltas only for BoJ |
| MarketLens, 14 events (Canada CPI and GDP, UK CPI and jobs, PCE, Michigan, Micron, Korea jobs; 74 markets) | | no | none held (IT 15:23Z, second-hand: the report it/pk-webb-unpicked-20261222/REPORT-FOLLOWUPS-1520Z.md is on neither repo's reviewer branch, so I could not read it) |
| Own recorders on Prime (both tokens, per PK-REC-INTL-KPI-1): UK CPI 16 Dec, BoE, ECB, Banxico, Micron EPS, Bank of Russia, Korea unemployment, Canada CPI | 8 releases | NO | not in any repo. Only ECB has a stated extent: 5,064 rows 11:45:00Z to 13:10:39Z (ECB-NOTE.md, marketlens-releases-20261219) |

## 2. Gate line per event (data covers the release window, and the design fits a stale price that dies in about 10 s)
| Event | Release instant | Verdict |
|---|---|---|
| Bank of Japan 18 Dec | about 02:53Z (11:53 JST, one recap; unverified) | FAIL, gap: pulled window is 23:07Z to 00:07Z, 2 h 46 min before the release; 4 of 5 books already at 0.001 or 0.995 at window start |
| Chile 15-16 Dec | not found | FAIL, gap: all 5 books at 0.001 or 0.999 from the first row; window is the hour after ML resolved_at, not the release |
| Colombia 18 Dec | 20:03Z if the BanRep page time (15:03 Bogota) is the release; unverified | FAIL, gap: window 19:34Z to 20:31Z contains it but all 5 books already at 0.001 or 0.999 at 19:34Z, 29 min before; release instant or window is wrong, nothing pre-release to pick off |
| ECB 17 Dec 13:15Z | 13:15Z | FAIL on stated extent: own recorder ends 13:10:39Z, 4 min 21 s before the release. IT to confirm last row time |
| UK CPI, Korea jobs, Canada CPI (own recorders) | UK CPI 16 Dec 07:00Z | UNKNOWN, cannot read: export needed |
| BoE, Banxico, Bank of Russia, Micron (own recorders) | as PK-078 | Own copies not readable; ML copies already scored in PK-078 (BoE paid, Banxico and BoR winner already 0.993 and 0.996, Micron ask side empty) |
| Corporate KPI (Micron, Oracle, GIS) | 8-K acceptance time is not the release (Oracle moved 598.5 s earlier) | Needs wire times; no KPI result possible |
| 14 events with no ML data | | Gap: own recording or nothing |

Check script: reviewer/pkarbs/pk079-own-recordings/gate_check_ml_pull.py; output out_gate_check_ml_pull.json. 15 of 15 markets FAIL (14 book-already-settled, 5 of the 15 also fail the window test; BoJ window ends before release). The check can pass: it needs the release inside the window and a book not yet at its resolved level. Dollar figures for the 15 markets: none, scorer not run (0 valid markets; running it would only print $0 for a wrong reason).

## 3. Against the register (findings/pk.md)
Agrees with PK-078: n stays 1 paying release in 5, enough-releases gate FAILS. Refines PK-078: the 15 pulled markets add 0 releases because the pull windows were built on ML resolved_at, not the release instant (IT's pull rows used "ML resolved_at (IT 22 Dec; issuer clock not read)" as the release). Overturns nothing. New entry PK-079.

## 4. What fixes it (needs IT, rows in the IT file)
1. Commit the own-recorder files for the 8 releases (UK CPI, BoE, ECB, Banxico, Micron, Bank of Russia, Korea jobs, Canada CPI) with row count, first and last row time, depth, secondsDelay, both tokens.
2. Re-pull BoJ (02:53Z), Colombia and Chile windows only if the 7-day free key still covers them (market ended 18 Dec, so yes until about 25 Dec) with the window centred on the verified release, not ML resolved_at.
3. Canada GDP and PCE after 23 Dec 14:00Z stay as ordered (A3).
PK reruns ml_pickoff.py within 60 minutes of any file landing. This thread ends here; the rerun is a new short job from the IT file.

Confidence (0-10): 8. Facts: the 15 market books and the zero own copies in git are read directly; BoJ and Colombia release times are single web sources, Chile's is missing. Mutually exclusive: events are one row each. Exhaustive: covers all 14 + 8 + 15 items named in the brief. To reach 9: IT's own recording paths and last-row times, and an issuer-page read for the three central-bank times (IT's box can read them).

Sources: BoJ recap via search 22 Dec (https://smartscope.blog/en/blog/bank-japan-raises-policy-rate-around-1-5-2026/); BanRep https://www.banrep.gov.co/en/news/board-directors/december-2026.
