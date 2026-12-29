# PLAN (nothing run): score the next release our recorders catch, same pickoff model as 23 Dec PCE
Written 29 Dec 2026 ~14:50Z by PK thread. Awaiting Nick's approval. Trigger: Nick 29 Dec 14:31Z "Do both" (score a live release, not only re-run 23 Dec).
Coverage: US 0 valid/0 scored | international 0 | KPI 0 (EPS-beat 0) | recorded books: US 3, intl 8, KPI 1 (none new) | plan only, no result

## 0. Goal fit (item 9)
Tests the frozen release-pickoff rule on a release recorded AFTER the rule was fixed, with our measured send leg, toward the $500/day stack.

## 1. Question
On the next release whose books we record in full, what is the paper $ of the PK-088 stale-ask pickoff at recorded depth, priced at R + print-to-us + 65.9 ms send (median; p90 73.5 ms)?

## 2. Data check (read 29 Dec ~14:45Z)
- Gamma, tags macro-indicators and kpis, open events ending 29 Dec 14:00Z to 6 Jan 00:00Z: 8 events, all macro, 0 KPI. Dated 31 Dec: PBoC rate change by 31 Dec (3 mkts), Fed rate before 2027 (21), 4 events ending 1 Jan 04:59Z (placeholders). These are year-end period markets, not timed prints: no stale-ask test. 5 Jan: ISM Manufacturing PMI Dec (10 mkts, event 1495787), JOLTS Nov (8 mkts, event 1495798), both R = 15:00:00Z by market rules (Gamma endDate 06:00Z/08:00Z is a placeholder). No Polymarket market found for 31 Dec jobless claims.
- Prime timer list read 27 Dec (PK-R6 file, 10:27Z, from git, Prime itself UNVERIFIED): 21 pkmacro units, not 114 (the "114" figure I could not find). Next units: 31 Dec 15:59Z, 16:59Z, 17:59Z; 5 Jan 06:00Z and 08:00Z (placeholder times, would MISS the 15:00Z print); 8 Jan 12:00Z/13:30Z jobs. The 15:00Z JOLTS/ISM books are only covered by probe Part C (recorder 14:30-15:30Z, full depth, events 1495798 and 1495787), owner row T9414, pre-run due 4 Jan 15:00Z.
- So the earliest release with a timed print AND an armed full-depth recorder is Tue 5 Jan 2027 15:00:00Z (JOLTS 8 markets + ISM 10 markets = 18 markets, 2 releases). Nothing earlier is verifiable from here. UNVERIFIED: that Part C is live (needs pid and file growth read by IT).

## 3. Method (frozen, no variants)
Scorer reviewer/pkarbs/pk088-all-own-recordings/own_pickoff.py, PK-088 spec.json exactly as typed: own YES and NO books, $200 taker spend, asks below 0.95, fee 0.05 x p x (1-p), top 3 levels, paper, delays +100/+500/+1,000 ms (plus +1,500 ms). Winner from the official print, read after scoring and not used for entry. Then re-priced at measured latency: R + print-to-us from the R7 poller log (T9415) + 65.9 ms send + 7.4 us compute; if the poller log is empty the result is the gap in ms (stale-ask end minus send leg), not a $ per day. Variants tried: 1 rule x 4 delays; no threshold search. Held-out: the 8 earlier releases (25 Nov to 23 Dec) are the fitting set; 5 Jan is untouched, so the 5 Jan score is the held-out score and is shown first, then the in-sample +$1,553.43.

## 4. Yardstick
$500/day; worst market, worst release, max drawdown, days positive. n = 2 releases on 1 day: days positive is 1 of 1 or 0 of 1, no per-day spread; stand-alone $/day NOT claimed.

## 5. Output and due times (UTC)
- 4 Jan 15:00Z: IT pre-run read (Part A). 5 Jan 15:30Z: recording committed. 5 Jan 21:30Z: held-out score posted (within 6 h of the file), with coverage line and register row.
- 30 Dec 14:00Z: ask IT for a live read (pid, file growth) of whether the 31 Dec and 5 Jan units exist, and to add a 15:00Z JOLTS/ISM timer if absent.

## 6. Alternatives (labelled, not part of this plan)
B. Tonight's sports finals 29 Dec 18:45-20:45Z (Hull-Leeds, Spurs-Brighton, Everton-Man City, Benfica-Sporting): timing only (final whistle to first book move), needs a recorder and a score feed; not verified armed. Own plan if Nick wants it.
C. 23 Dec Canada GDP re-run via MarketLens: IT side rescue, window closes about 30 Dec 13:30Z, does not hold this up.

## 7. Confidence 7/10
Counts and dates read directly (Gamma 29 Dec, PK-R6 27 Dec). Not verified: Prime live state, release times vs agency calendar, whether any earlier recorded release exists. To reach 9: IT pid and file-growth read on Prime.
