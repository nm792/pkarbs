# REPLY to IT row T9415 (R7 print-source poll log): source URL and rate limit for every release in scope. Written 28 Dec 2026 16:1xZ by PK.
Adds to it/PK-102-IT-ROW-R7-print-source-log.md (pkarbs branch claude/project-thread-q1hjqo; copy this file's rules into the poller). READ ONLY, no orders, no keys of ours.

Coverage: US 0 | international 0 | KPI 0 | recorded books: n/a (a recording order, no strategy result claimed; finished-work items 1-3 and 7 do not gate it, same ruling as T9413) | releases 2 Jan to 14 Jan 2027.
Item 9 goal fit (one line): print-to-us (ms from the official print to our process seeing it) is n = 0 on all 12 recorded releases (PK-102); every pickoff $ is unmeasured without it.

## READ THIS FIRST: what PK could and could not verify
This session cannot reach bls.gov, bea.gov, bankofcanada.ca or other agency hosts (outside its network allow-list), and no approval exists to read them another way. So NO agency URL or rate limit below was read from the agency's own page by PK. Everything marked UNVERIFIED is from memory or a secondary source. Rule for IT, which can reach the hosts from Prime:
1. Before arming, for each host read, from Prime with an honest user agent, its /robots.txt and its automated-access or API terms page, and paste the lines that state a limit into IT-REPLY-PK-R7.md next to the URL. 
2. Poll interval = the larger of 100 ms and the interval implied by the stated limit. If no limit is stated or the page cannot be read: 1,000 ms (1 request per second per URL), never faster.
3. Honest user agent, e.g. `pk-research-poller/1 (read-only; contact: <an address IT owns>)`; no browser-style agent (coordinator ruling 26 Dec). Do not put Nick's address in it.
4. On HTTP 403, 429 or a captcha/challenge body: stop that URL for that release, log the status, do not retry or rotate. A 404 before R is expected for a release page not yet published and is the signal itself (first 200 with the new number = first-seen).
5. Use conditional requests (If-None-Match or If-Modified-Since) where the server sends ETag or Last-Modified, to keep the load low.
6. Two URLs per release at most (page and API), same cadence rule each.

## US releases (five in scope: 5 Jan JOLTS and ISM Manufacturing 15:00:00Z, 7 Jan ISM Services 15:00Z, 8 Jan jobs 13:30Z, 13 Jan CPI)
| release | R (UTC, from market rules, not checked against the agency calendar) | primary URL (UNVERIFIED) | second URL / API (UNVERIFIED) | limit |
|---|---|---|---|---|
| JOLTS Nov, BLS | 5 Jan 15:00:00Z | https://www.bls.gov/news.release/jolts.nr0.htm (text twin https://www.bls.gov/news.release/jolts.txt if it exists) | BLS API v2 POST https://api.bls.gov/publicAPI/v2/timeseries/data/ with series JTS000000000000000JOL (job openings level, from memory) | page: not read, use 1,000 ms; API: secondary source (search result quoting the BLS API FAQ) says 500 queries a day and 50 requests per 10 s for registered v2 users, so 200 ms is the floor and 120 s at 200 ms = 600 calls would BREACH 500 a day: use the API at 1,000 ms (120 calls) at most |
| ISM Manufacturing PMI Dec, ISM | 5 Jan 15:00:00Z | https://www.ismworld.org/supply-management-news-and-reports/reports/ism-pmi-reports/pmi/ | none known | UNVERIFIED; ISM is a trade body, not an agency: terms of use and any bot protection unknown. If blocked, log and skip; Part C book recorder still captures the market reaction |
| ISM Services PMI Dec, ISM | 7 Jan 15:00:00Z | https://www.ismworld.org/supply-management-news-and-reports/reports/ism-pmi-reports/services/ | none known | as above |
| Employment Situation Dec (jobs, unemployment), BLS | 8 Jan 13:30:00Z | https://www.bls.gov/news.release/empsit.nr0.htm (and empsit.txt) | API series CES0000000001 (payrolls), LNS14000000 (unemployment rate), from memory | as JOLTS. IT already holds timer bls-jobs-poll-0108 (P274): reuse it, add the page poll |
| CPI Dec, BLS | 13 Jan 13:30:00Z (time UNVERIFIED) | https://www.bls.gov/news.release/cpi.nr0.htm | API series CUSR0000SA0, CUUR0000SA0, CUSR0000SA0L1E, from memory | as JOLTS. Only datum on file: BLS API first answer at R + 15.2 s on 10 Dec CPI (n = 1, P266), later than every stale-ask window, so the PAGE is the likelier first-seen source; poll the page at the faster of the two allowed cadences |
BLS API key: IT already holds one under Prime's API key folder (P266, value never printed). Count API calls against 500 a day across all five releases and the 10 Dec style tests.

## Company releases
| release | R | URL (UNVERIFIED) | note |
|---|---|---|---|
| TSMC 4Q26 results, 14 Jan | 06:00:00Z (14:00 Taipei, company-confirmed 25 Dec, PK-087) | https://investor.tsmc.com/english/financial-calendar (calendar, read earlier by a reader tool) and the quarterly results page under https://investor.tsmc.com/english/ | exact release page address NOT known; IT finds it on 13 Jan from the calendar page and logs it. Limit unknown: 1,000 ms |
| Tesla Q4 deliveries, about 2 Jan | date UNCONFIRMED (PK-087); Gamma endDate 1 Mar is a placeholder | https://ir.tesla.com/ | a reader tool is blocked by this site; expect 403: log it and stop. Arm only if PK confirms a date and an open market by 1 Jan 12:00Z |

## International agencies (NOT in the 5 to 14 Jan list; candidates for the next poll order, every line UNVERIFIED, none to be armed now)
| agency | release page / API (from memory) | limit |
|---|---|---|
| BEA (US GDP, PCE) | https://www.bea.gov/news/current-releases ; API https://apps.bea.gov/api/data (needs a UserID) | secondary source (a university cookbook): 100 requests, 100 MB and 30 errors per minute; not BEA's own page |
| UK ONS (CPI, GDP) | https://www.ons.gov.uk/ bulletin pages and https://api.beta.ons.gov.uk/v1 | not read; I recall a published per-10-second cap but cannot state it |
| Bank of England (Bank Rate) | https://www.bankofengland.co.uk/monetary-policy/the-interest-rate-bank-rate | not read |
| Bank of Canada | Valet API https://www.bankofcanada.ca/valet/ | not read |
| Statistics Canada (GDP, CPI) | The Daily https://www150.statcan.gc.ca/n1/dai-quotidien/ ; Web Data Service https://www150.statcan.gc.ca/t1/wds/ | not read |
| ECB | https://www.ecb.europa.eu/press/ ; data https://data-api.ecb.europa.eu/ | not read |
| Banxico | SIE API https://www.banxico.org.mx/SieAPIRest/ (token needed) | not read |
| Bank of Russia | https://www.cbr.ru/eng/ | not read |
| Bank of Korea | ECOS API https://ecos.bok.or.kr/api/ (key needed) | not read |
When one of these releases gets a poll order, IT reads its robots.txt and terms first, as in the rules above.

## Per-poll log line (as in the draft row), plus two fields
local UTC ns at request start and at first byte, HTTP status, SHA-256 of body, new-number flag (rule for the flag per release: the page body contains the headline figure PK lists in the order for that release; PK sends the expected strings, e.g. "Job openings" row for JOLTS, by 4 Jan 12:00Z), URL, interval in ms in force, cert/redirect count. chronyc tracking at start and end. File per release within 2 h of R.

## What IT does by when
Owner named by Tue 29 Dec 12:00Z (by the T9415 row itself). By Mon 4 Jan 12:00Z: policy lines pasted for every host above you will arm, poller armed and confirmed with the same pk_cal_arm.py timers as T9413. PK sends the expected-figure strings per release by 4 Jan 12:00Z; until then the new-number flag is "body hash changed from the pre-release hash".

Confidence 6/10. Why: URLs and series ids are from memory and every rate limit except the two secondary BLS API and BEA figures is unread. To reach 9: IT's pasted robots.txt and access-policy lines from Prime for bls.gov, ismworld.org, investor.tsmc.com, and PK's check of each URL returning the right page.
