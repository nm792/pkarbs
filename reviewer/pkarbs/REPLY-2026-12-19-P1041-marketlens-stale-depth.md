# REPLY 19 Dec 2026 (PK arbs): P1041 on MarketLens books, 0-10 s stale-ask depth

Coverage: US 0 | international 3 releases scored (BoE 17 Dec 12:00Z, Banxico 17 Dec 19:00Z, Bank of Russia 18 Dec 10:30Z; 15 markets) + ECB 17 Dec 0 covered | KPI 0 usable (Micron: empty book; ORCL, GIS: release time is a PROXY, not covered) (EPS-beat 0) | recorded books: US 0, intl 3 (MarketLens YES-token books, exchange ms), KPI 0; rest public tape | 17-18 Dec 2026

**Goal:** find and build an automated, un-publicised edge worth $500/day.
**Where we stand (measured):** on recorded ms books, 1 of 3 covered international releases had a stale price to take, and it lasted under 1 second (first reprice +810 / +820 ms after 12:00:00Z). Run: ml_out.json, commit of this file, inputs `marketlens-releases-20261219` @392026d81a (MANIFEST.csv, 23 market files).
**Matters most:** the window is shorter than 1 s. At R+0.5 s the BoE "No change" ask was still 0.138 (pre-print 0.138) and a $200 buy filled at avg ~0.15, paper +$1,113.7 after fee (n = 1 release, 1 market, 1 print; NOT a $/day figure). At R+1.0 s the ask was 0.991 and depth under 0.95 was $0. So the edge exists only if we read the print and have the order resting in under ~0.8 s; our own feed-to-order time is unmeasured here.

**One line before running (why this can answer):** ML gives exchange-ms full-depth books, so 0.5/1/2/5/10 s are observable; the replaced tests (60 s to 1 h) could not.

**Spec status (Nick's as-typed spec is NOT what this tests).** PK-P1041-REPLAY-2 (R+300 s entry, band [0.03,0.50)) is WITHDRAWN (it/REPLY-2026-12-19-pk-p1041-delay-grid-stop.md) and was an earnings report-window rule. This job is the coordinator's relayed design: measure takeable depth at R+d, d in 0.5, 1, 2, 5, 10 s. Every parameter below is "changed" relative to the 18 Dec as-typed order, so nothing here is a P1041 result; it is a new measurement, registered as PK-075.

**Method (frozen before run):** R = our recorder's armed release time (not verified to the ms against the publisher). State = last ML event at or before R+d. Buy token = print-implied winner (Gamma outcome used ONLY to label winner and score; the depth code takes no outcome). Fixed $200 walk up the own ask ladder below 0.95, fee rate 0.01 x p(1-p)/share/level (Gamma feeSchedule; fee formula UNVERIFIED), seconds_delay 0 from CLOB for all 23 markets, so "held" = same as visible. Tests: 15 checks, can fail (e.g. ask 0.97 gives zero fill).

| Release | Result (winner token) | Stale at R+0.5 s | At R+1 s |
|---|---|---|---|
| BoE 17 Dec 12:00Z (5 mkts) | No change YES, pre-print ask 0.138, bid 0.071 | $1,243 below 0.95 (only $28 at or below 0.138); $200 buy +$1,113.7 | ask 0.991, $0 |
| Banxico 17 Dec 19:00Z (5) | No change YES already 0.993 | $0 | $0 |
| Bank of Russia 18 Dec 10:30Z (5) | No change YES already 0.996 | $0 | $0 |
| ECB 17 Dec 13:15Z | ML data ends 12:07:20Z, release not covered | n/a | n/a |

Units: $ depth = price x size summed on one token's ask ladder; P&L = $ per single $200 order, one market. The BoE NO(derived) row (+$1,119.8) is the SAME print seen from the other side and must not be added to the YES row.

**Limits (say so):** (1) n = 1 surprise print; nothing here is statistically testable. (2) ML books are YES-token only; NO rows are derived (1 - YES bid), not the NO token's own book, so they are a cross-check only; our recorder holds the NO books. (3) R is the armed time, ms accuracy unverified. (4) ORCL/GIS/Micron: no usable window. (5) No $/day quoted.
**Next:** need the print-to-order latency we can actually reach (IT: time from publisher to our order, measured) and more surprise releases (US CPI/jobs; ML free tier history if it holds them). Rows for IT: ECB 17 Dec 13:15Z window (ML ends before it); exact Micron/ORCL/GIS publication times.

Confidence 8/10 correct (arithmetic reproduced from the files; release time and fee formula unverified), 8/10 mutually exclusive (rows by release and token; YES and NO(derived) flagged as same-print duplicates), 6/10 exhaustive (3 releases, 1 surprise; ECB and KPI uncovered). To raise exhaustive to 9: more surprise releases with ML coverage and a verified release instant.
