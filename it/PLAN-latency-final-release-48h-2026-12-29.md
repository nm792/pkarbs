# APPROVED PLAN PK-106 (copy for IT, 29 Dec 2026)
Approved by Nick 29 Dec 2026 04:31:57Z, his words "Approve PK's plan" (relayed via Duet after Allow). Run as written; IT owns the J1 code. Zero orders, read-only.

Finished-work check as it applies (items 1-3, 7, 9):
1. No look-ahead: publish time and J1 first-seen are logged as observed; no selection uses later data.
2. Executable price: no $ figure unless priced at book at publish + measured latency, recorded depth only; otherwise the gap in ms.
3. Enough data: counts per contract type (Netflix 10 events, about 20 sports finals, 3 post-count events); if n is too small say so, do not extrapolate.
7. As typed: Nick's spec is "Approve PK's plan" = the plan below, unchanged.
9. Goal fit: measures the print-to-J1 and print-to-book legs missing from the stale-ask pickoff test (GOAL: stale prices at releases); no copy test here.

---
# PLAN (no test run): measure our latency on ANY contract that resolves on a published final, next 48 h
Written 29 Dec 2026 ~03:30Z by PK thread. Awaiting Nick's approval. Nothing below has been run except the Gamma data check.

Coverage: US 0 valid/0 scored | international 0 | KPI 0 (EPS-beat 0) | recorded books: US 3, intl 8, KPI 1 (none in the window) | window 29 Dec 03:00Z to 1 Jan 00:00Z (plan only; no result)

## 1. Question (serves GOAL)
For which kinds of contract can we, on a real final, get (a) publish time, (b) J1 read time, (c) first book move, so that print-to-J1 and print-to-book are measured, not assumed? Total latency = see + decide + send must fit the stale-ask window. Send leg is already measured: J1 send-to-ack median 65.9 ms, p90 73.5 ms (n = 84, 18 Dec, not at a release). Open legs: publish-to-J1-read n = 0, first book move n = 0 in the window. Read-only: no orders.

## 2. Data check (done, 29 Dec ~03:20Z)
Polymarket Gamma /events/keyset sweep, closed=false, endDate 29 Dec 03:00Z to 1 Jan 00:00Z, 50 per page, paged to the end: 5,511 distinct events (file /tmp/sw/ev.json, session-local; script keeps cursor via after_cursor). By end-date hour: 150-250 per hour through 30 Dec 02:00Z (crypto/finance up-down), then 2-100 per hour.
By type (events, Gamma volume in shares, not dollars): crypto 3,373 (1.39M); finance 1,048 (6.84M); sports 878 (3.33M); weather 154 (out of scope); other 58 (12.97M).
NOT checked: what Prime recorders or J1 can capture (server-side, unreachable from this session); Predict.fun (API not read, no key; it mirrors Polymarket slugs per the note); Netflix publish time (netflix.com blocked in this session).

## 3. Candidate contracts (end times UTC; each with what captures it)
| # | Contract | n in 48 h | End / final time | "Release" and source | Capture needed | Scope flag |
|---|---|---|---|---|---|---|
| A | Netflix Top 10 weekly (top and #2, US and global, show and movie), week of 29 Dec | 10 events (vol 9k-48k sh) | market end 30 Dec 04:59Z; Netflix page publishes Tue 29 Dec, time UNVERIFIED | Netflix Tudum Top 10 page / TSV | J1 timestamp poller on the page (print-to-J1); recorder on the 10 events | In scope (public timed publication, same model as macro). Netflix line earlier judged only by notes in forecast-edges |
| B | Elon Musk # tweets 22-29 Dec; 28-30 Dec; Trump Truth Social posts 22-29 Dec | 3 events (1.70M, 128k, 92k sh) | 29 Dec 17:00Z; 30 Dec 17:00Z | Final = tracker count at cut-off, not a release; measures time from last qualifying post to book move | J1 poll of tracker + post feed; recorder on the buckets | Timing evidence only: not a stale-ask pickoff; tweet-count edge was never proven (10 Nov audit) |
| C | Sports finals, 29-31 Dec: Casa Pia-Famalicao 18:45Z, Hull-Leeds 19:30Z, Spurs-Brighton 19:30Z, Everton-Man City 20:15Z, Benfica-Sporting 20:45Z (29 Dec); Ipswich-Chelsea, Estoril-Alverca 20:15Z (30 Dec); NBA 23 events; NCAA 166 | about 880 events, about 20 with volume over 70k sh | game end, about 2 h after the start times shown (Gamma endDate = scheduled start) | Final whistle from a score feed | Score feed read on J1 (TheSports MQTT is the fastest per the 9 Nov note) + recorder with each market's own seconds_delay | In scope (sports speed); sports taker-hold tests must use seconds_delay |
| D | Finance up/down and hit (SPX, Gold, Silver, WTI, NatGas), 1,048 events | about 115 per commodity | daily; SPX close 31 Dec 21:00Z is outside 48 h | Chainlink Data Streams price at the end minute | Stream read needs credentials (UNVERIFIED) | Metals "not passed" and perps closed in memory: measurement only, not a strategy |
| E | Crypto up/down 5M and 15M (BTC, ETH, SOL, XRP, others) | 3,373 events, one every 5 min per coin | rolling | Chainlink 60 s TWAP stream | as D | MFW owns crypto and market making: out of PK strategy scope. It is the only candidate with n in the hundreds, so a latency-only measurement would need MFW's recorder and a yes from Nick |
| F | Rest of "other" (Fed, Iran, recession, elections, 58 events) | 58 | 31 Dec 00:00Z to 23:59Z | no timed final | none | Not usable: resolve on judgment or no stated time |

## 4. Method (read-only, 24 Dec method not applicable: this is a measurement, not a strategy)
1. Per release: record publish time (source timestamp or site header), J1 read time (first time a poller on J1 sees the value), first book move after publish in the recorded Polymarket book, and, for context, send-to-ack 65.9 ms. Output per release: print-to-J1 ms, print-to-book ms, ceiling = earliest paying window minus 73.5 ms (same format as PK-102).
2. Sports: final whistle to first book move, using each market's own seconds_delay; no $.
3. $: only if a measured book at publish + measured latency shows a paying stale ask (recorded depth only); otherwise gap in ms.
4. Needs the poller and recorder to be live before each final. Under the project rule, nothing is said to be running unless IT shows a pid and file growth in the last 15 minutes.

## 5. Yardstick
$500/day goal; pickoff stack so far +$1,553.43 over 8 releases (+$53.57/day, 10.7%), latency n = 0 (PK-098, PK-102). Each result is shown beside this with worst day, max drawdown, days positive, per-day spread. A single 48 h window cannot give days positive; it gives n of finals only.

## 6. Gaps and how to close them now
- G1 Poller on J1 reading Netflix / tracker / score feed = server code: needs Nick's approval and an IT owner (IT owner for the 5 Jan probe is still unnamed as of the 28 Dec 15:20Z read).
- G2 Without G1, nothing new can be measured from a cloud session. What we hold now: the 7-day MarketLens key (via IT pull only; this session's proxy refuses the host): finals of the last 7 days (Netflix 22 Dec, sports finals 22-28 Dec) give print-to-book ms n = however many IT pulls, key window closes about 30 Dec 13:30Z. Public Polymarket trades tape (1 s) gives first-trade-after-final on past Netflix and sports finals with no approval: offline, can start now.
- G3 Chainlink credentials (D, E) unknown.

## 7. Output and due times (UTC)
- 29 Dec 12:00Z: Nick approves or edits this plan; IT names owner and confirms a pid for a recorder on A and C (one yes for server code; a zero-order poller).
- 29 Dec 14:00Z: offline tape check on past Netflix and sports finals (n and first-trade lags), no approval needed, starts as soon as Nick says go.
- 30 Dec 05:00Z: result for A (Netflix 29 Dec) and 29-30 Dec sports finals (C) if poller live: print-to-J1, print-to-book, n, ceiling, plus gap if empty.
- 31 Dec 03:00Z: 48 h total: n per contract type; register entry PK-106.

## 8. Confidence
6/10. Factual: Gamma sweep counts and end dates read directly (high); Netflix publish time, recorder capacity, Chainlink access, sports end times are not verified. To reach 9: IT live read of what the recorders and J1 can capture (pid, file growth); Netflix Tudum publish time (netflix.com is blocked here; needs Nick or IT to allow it or IT to read it); Chainlink access answer.
