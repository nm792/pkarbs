# PK-REC-INTL-KPI-1: record international macro and corporate KPI releases (read-only, no orders)

Coverage: US 0 valid/scored | international 0 | KPI 0 (EPS-beat 0) | recorded books: US 2 releases (PK-010), intl 0, KPI 0; rest public tape | period 6 Jun 2025 to 10 Dec 2026 (553 calendar days); this order covers 23 Dec 2026 to 9 Jan 2027.

Project goal: find and build unpublicised edges on Polymarket, target $500/day automated.
Where we stand: no $-per-day figure for macro, international or KPI pickoff is measured. Nick (19 Dec 04:10Z, "Yes, all of them") had every public-print $/day figure marked UNMEASURED (register findings/pk.md rows PK-0nn-U1, appended 19 Dec). What exists is event counts and timing evidence from public tapes (PK-036, run PK-036-20261218, pkarbs reviewer 18fd15b51f, out36.json.gz: 245 valid of 2,134 scored events) and 0 recorded books for international or KPI releases.
Item that matters most: record both tokens' books around the releases below, so a $/day can be measured at all. Without recordings no international or KPI figure can ever be measured.

## Order (to IT)
For each release in the table: record BOTH outcome tokens (YES and NO) of every open Polymarket market on the event (Gamma event slug found by title; list the condition ids you subscribe to in the recorder log).
- Depth: at least the top 10 levels each side.
- Rows at most 1 s apart (book snapshots or deltas applied to a book), plus every trade.
- Fields per row: receive time in ms (UTC), token id, side, price, size, and the market's secondsDelay.
- Window: R minus 30 min to R plus 60 min, R from the table.
- Read-only. No orders, no keys able to write.
Default if no reply: no international or KPI rerun is done on public tapes; nothing is quoted.

## Release times, checked on 19 Dec 2026 (verified = source page read; unverified = not confirmed on the agency's or company's own page)
| # | Release | Coordinator's time | Checked time (UTC) | Status | Source |
|---|---|---|---|---|---|
| 1 | Canada GDP by industry, October 2026 (and flash November) | 23 Dec 12:30Z | **23 Dec 13:30Z** (StatCan publishes 8:30 a.m. Eastern; in December Eastern = UTC-5, so 13:30Z, not 12:30Z) | **Date verified; clock unverified** (8:30 ET is Statistics Canada's standing time, not read on this release's page) | StatCan, The Daily, GDP by industry, September 2026, 30 Nov 2026: "October 2026 data will be released on December 23" https://www150.statcan.gc.ca/n1/daily-quotidien/261130/dq261130b-eng.htm (found via search; page itself not fetchable from this session) |
| 2 | General Mills Q2 FY2027 | 23 Dec 14:30Z | **WRONG: already released 17 Dec 2026**; pre-recorded remarks about 6:30 a.m. CT (12:30Z), live Q&A 8:00 a.m. CT (14:00Z) | **Verified, coordinator date wrong, nothing to record on 23 Dec**. Ask IT whether this one was recorded | General Mills 8-K exhibit 99, 17 Dec 2026 https://www.sec.gov/Archives/edgar/data/0000040704/000162828026079908/a20261217ex99.htm |
| 3 | Micron Q1 FY2027 | 23 Dec 23:00Z | **Unverified, probably wrong.** No 2026 announcement found. Micron's pattern is a Wednesday, 2:30 p.m. Mountain call (4:30 p.m. ET = 21:30Z), mid to late December; one aggregator estimated 16 Dec 2026 (unconfirmed, may already have passed) | **Unverified** | Micron's IR site (investors.micron.com) did not resolve from this session; pattern from the 2025 notice https://www.chartmill.com/news/MU/gnwcq-2025-11-19-micron-technology-to-report-fiscal-first-quarter-results-on-december-17-2025 . IT to read the IR page before arming |
| 4 | Mexico unemployment (INEGI ENOE), 24 Dec | 24 Dec | Unverified. INEGI publishes ENOE monthly about 4 weeks after the month; no confirmed date or time found | **Unverified** | INEGI press-room calendar (inegi.org.mx/app/saladeprensa/calendario) not read |
| 5 | Japan unemployment, November (Statistics Bureau) | 25 Dec | Unverified. Last year's release was dated 26 Dec 2025 in Japan (about 23:30Z on 25 Dec); 2026 date not confirmed | **Unverified** | e-Stat / Statistics Bureau release calendar not read |
| 6 | PBoC loan prime rate (LPR) | "by 31 Dec" | Unverified. LPR is published on the 20th (next working day if a weekend), 9:00 China time: 22 Dec 2026 (Sunday 20th) = 01:00Z on 22 Dec, by the standing rule; not confirmed on PBoC's page | **Unverified** | PBoC calendar not read |
| 7 | Mexico annual inflation (INEGI), December | 9 Jan | Unverified; INEGI usually publishes the first-half and full-month CPI around 9 Jan at 6:00 a.m. Mexico City (12:00Z) | **Unverified** | INEGI calendar not read |

## Question to IT
Were these recorded, and where is the output? (a) UK CPI 16 Dec, (b) ECB 17 Dec, (c) Bank of England 17 Dec, (d) Banxico 17 Dec, (e) Bank of Russia 18 Dec, (f) General Mills Q2 17 Dec. Reply in it/ with file path, rows, first and last row time, and the depth recorded. If not recorded: say so; no rerun is possible for past releases.

## What this does not claim
No dollar-per-day figure. The release times above are checked, not proven: only row 2 is verified end to end. Statistics Canada, INEGI, e-Stat, PBoC and Micron IR hosts did not resolve from this session's network, so those dates rest on search results; IT's box can read them.

Confidence (3-part, 0 to 10): (1) facts correct 7: row 2 and Canada's date are read from sources, rows 3 to 7 are explicitly unverified; (2) elements mutually exclusive 9: one row per release; (3) collectively exhaustive 6: the list is the coordinator's list plus the 17 and 18 Dec question, other releases (UK, Eurozone, Argentina, Brazil, KPI companies) are not covered. To reach 9: IT reads the agency pages for rows 1 and 3 to 7 and lists the other releases to record.
