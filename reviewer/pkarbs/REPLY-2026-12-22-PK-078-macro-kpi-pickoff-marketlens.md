# REPLY 22 Dec 2026 (PK arbs): PK-078, macro and KPI pickoff measured on MarketLens books

Coverage: US 0 valid/scored | international 3 (central-bank decisions) | KPI 2 (EPS-beat 2) | recorded books: US 0, intl 3, KPI 2 (MarketLens YES-token millisecond books); rest public tape: none used | 14 to 18 Dec 2026

**Nick, 22 Dec 02:38Z (as typed):** "and WTF is PK arbs doing? we identified significant opportunities possible in macro and corporate KPIs and I have absolutely nothing"
**Nick's line (14 Dec 14:13Z, as typed):** "PK's best remaining lead is picking off stale prices at macro releases, with one PCE (+$91.62) and one jobs release (+$108.44) so far. Then it needs to get on to these, assuming they are not complete bullshit too."

Spec sent with his "Send both" (22 Dec 02:39Z), each parameter marked:
- Source MarketLens millisecond Polymarket books: as typed.
- Period "since 1 Mar 2026": **CHANGED. Only 14 to 18 Dec 2026 is scored.** The key is a free one on Prime; MarketLens's own SDK page says a free key reads only markets open in the last 7 days and the archive back to 1 Mar costs $39 a month. This session is also refused the MarketLens host (call and error below).
- Markets, macro releases and corporate KPI: **CHANGED. 3 central-bank decisions and 2 EPS-beat markets only**; 0 US macro, 0 non-EPS KPI.
- Stale-quote lifetime, size at stale prices: as typed.
- Taker at 100 ms, 500 ms, 1 s after fees and depth: as typed (fee 0.05 x p x (1-p) per share; Gamma's fee schedule for these markets shows rate 0.01, so 0.05 is the harsher number).
- Rank event classes by $ per event, one recommendation: as typed, but n per class is 3 and 2, which fails the "enough releases" gate.
Because two parameters are changed, this is a partial measurement and a blocker report, not the as-typed result. The as-typed run needs the archive.

**Goal:** find and build automated, un-publicised edges worth $500 a day.
**Where we stand (measured):** 5 releases scored on millisecond books. One paid: Bank of England 17 Dec. The other four had nothing to take. Run PK-078, file reviewer/pkarbs/pk078-ml-pickoff/out_held_windows.json, code ml_pickoff.py (22 checks), commit of this file, inputs trading-test marketlens-releases-20261219 @798240532e (25 market files), releases.csv, winners.json.
**The single item that matters most:** sample size. n = 1 paying release proves the stale price exists and how fast it dies; it cannot rank classes. The archive (or IT's pull of this week's 10 further releases) is what turns this into a ranking.

**Why this can give a usable answer:** the rows carry exchange milliseconds, so the book at +100, +500 and +1,000 ms is read directly; the stale price is known to die inside 1 s.

## Results (every $ is paper, at an assumed latency: executability UNMEASURED until the 23 Dec 13:30Z latency probe measures send/ack)

| Release (release instant, source) | Winner token before the print | (a) Stale quote lifetime | (b) Size at stale prices | (c) $200 taker order after fee, at 100 ms / 500 ms / 1 s | (c) Whole stale ladder after fee, 100 ms / 500 ms / 1 s |
|---|---|---|---|---|---|
| Bank of England, 17 Dec 12:00:00Z (scheduled noon publication; ms not checked against the Bank) | "No change" YES, bid 0.071, ask 0.138 | first other taker +819 ms; last stale ask gone +821 ms | 5,314 shares, $1,243.1 on 25 ask levels below 0.95; only 200 shares ($27.6) at 0.138 | **+$1,106.9 / +$1,106.9 / $0** (n = 1 order, 1 market) | +$4,031.7 / +$4,031.7 / $0 on $1,243.1 spent |
| Bank of Mexico, 17 Dec 19:00:00Z (scheduled) | "No change" YES, ask 0.993 | none: already priced | $0 | $0 / $0 / $0 | $0 |
| Bank of Russia, 18 Dec 10:30:00Z (scheduled) | "No change" YES, ask 0.996 | none: already priced | $0 | $0 / $0 / $0 | $0 |
| Micron EPS beat, 17 Dec 21:02:00Z (SEC 8-K acceptance) | YES, bid 0.999, no asks | none: ask side empty | $0; best any instant in the 20-minute window $0 | $0 / $0 / $0 | $0 |
| Oracle EPS beat, 14 Dec 21:15:02Z (SEC 8-K acceptance) | YES, bid 0.999, no asks | not measurable: the asks were taken at 21:05:03.528Z, 598.5 s BEFORE the SEC time, so the SEC time is not the release instant | 15 shares, $13.6 (asks 0.89, 0.90, 0.93) before that sweep; best any instant +$1.34 | $0 / $0 / $0 | $0 |

Not scored: ECB 17 Dec (MarketLens data ends 12:07:20Z, decision 13:15Z); General Mills EPS beat (market ended 39 hours before the filing). In 12 of the 15 central-bank markets the winner is the NO token, whose own book MarketLens does not carry; they get no $ (a NO ladder derived from YES bids is in the output as a cross-check only and is the same print seen from the other side).

## Arithmetic of the Bank of England row (added 22 Dec 03:05Z after the coordinator's challenge; the figures stand)
The challenge was that a $200 order cannot make +$1,106.9. It can, because the stale ask was about 15 cents for a token that pays $1.
| | $200 order | Whole stale ladder |
|---|---|---|
| Bought at R+100 ms (same book at R+500 ms) | 1,315.38 shares, average price 0.1520 (levels 0.138 x 200, 0.147 x 320, 0.153 x 125, 0.154 x 122, 0.159 x 293.57, part of 0.160) | 5,314.15 shares, average price 0.2339 (25 levels, 0.138 to below 0.95) |
| Cost | $200.00 | $1,243.14 |
| Buy fee, 0.05 x p x (1-p) per share | $8.48 | $39.29 |
| Settles at $1.00 a share ("No change" won) | $1,315.38 back, **+$1,106.90** | $5,314.15 back, **+$4,031.73** |
| Or sold into the bids 60 s later (best bid 0.999, sell fee $0.07 / $0.27) | $1,314.06 back, +$1,105.52 | $5,308.84 back, +$4,026.15 |
| Sold 10 s later (best bid 0.303, book still thin) | +$2.06 | -$689.42 |
| Sold 2 s later (best bid 0.153) | -$113.15 | -$1,067.61 |
Check: 200 / 0.1520 = 1,315.4 shares; 1,315.38 - 200.00 - 8.48 = 1,106.90. The return is (1 / 0.152) - 1 = 5.6 times cost before fees. The per-release average is 1,106.90 / 3 scored central-bank releases = $368.97, unchanged. Every other row is $0 because there was no ask below 0.95 to buy (cost $0, shares 0), so there is no arithmetic to restate. The bids did not catch up for some seconds, so this is a hold-for-about-a-minute or hold-to-settlement trade, not a 2-second flip. n = 1 order, 1 market, 1 release. Executability UNMEASURED.

## Ranking by $ per release ($200 order, paper, assumed latency)
| Class | Releases scored | With a stale ask | $ per release at 100 ms | 500 ms | 1 s |
|---|---|---|---|---|---|
| International central-bank decisions | 3 | 1 | $369.0 (total $1,106.9) | $369.0 | $0 |
| KPI, EPS-beat markets | 2 | 0 | $0 | $0 | $0 |
| US macro | 0 | | not measured | | |
| International macro data | 0 | | not measured | | |
| KPI, bracket markets (revenue, margin, sales) | 0 | | not measured | | |

**Recommendation (one): central-bank rate decisions first.** It is the only class with a measured stale ask, the size was real ($1,243 resting, $23,243 traded in the first 1.5 s, n = 38 trades), and decisions come on a fixed clock. Stated plainly: this rests on 1 paying release of 3, so it is UNPROVEN, not a finding. EPS-beat markets can be put last on size alone: $13.6 and $0 of asks (n = 2).
What the Bank of England print tells us about speed: nobody took the stale ask for 819 ms, then one sweep emptied it in 2 ms. Our send-to-ack on J1 was median 65.9 ms, p90 76.1 ms (n = 86 orders, 18 Dec, not at a release; trading-test marketlens-releases-20261219 pk076-latency/README.md). Time to see and read the decision is unmeasured. So executability is UNMEASURED.

## What MarketLens could not supply, with the exact call and error
1. From this session: `curl https://api.marketlens.trade/v1/markets?limit=1` returned HTTP 000; proxy log: "api.marketlens.trade:443, connect_rejected, HTTP 403 (this session's network settings don't allow this host)". Same for marketlens.trade. No MarketLens key is set in this session; the key is on Prime (IT README, 19 Dec: "free-tier key, nothing bought").
2. History since 1 Mar 2026: not callable on a free key. Source: PyPI marketlens 1.8.15 description: "Order book history starts 2026-03-01; a free key reads markets open in the last 7 days, with 2M data rows once. Pro reads the full archive for $39/mo." The SDK error for an older market is 403 HISTORY_WINDOW_EXCEEDED.
3. Macro coverage of the archive is UNCONFIRMED: the same page lists crypto and equities from 1 Mar, sports June, weather July, esports and politics August, and does not name economics. IT row 2 checks 36 markets (one per class per month, March to November) at no cost before anything is paid.
4. NO-token books: not in MarketLens (YES-centric prices). Our own recorder holds them.

## Gates
1. No entry rule uses anything after entry: PASS (buy the print-implied winner at R+L from the book at that ms; test "no look-ahead" fails if a later row is used). The "best any instant" figure is a labelled ceiling, not a result.
2. Executable ask, fees, depth: PASS for YES tokens; NO tokens unpriced.
3. Enough releases: **FAIL.** 3 and 2 per class. Fix: the archive (155 US macro and central-bank events with a clock since 1 Mar in our event map, 1,325 company events) or, free, 10 more releases from this week (IT rows 3 to 5).
4. Register: PK-075 (same Bank of England print at fee 0.01 and +0.5 s: +$1,113.7) is REPLACED by PK-078 for the $ figure; timing unchanged. Neither STRATEGY.md nor INSIGHTS.md quoted the old figure; INSIGHTS row I-71 and a STRATEGY changelog line are added in this commit.

## Next, with owner
- IT (by 22 Dec 08:00Z): it/REPLY-2026-12-22-pk078-marketlens-pull.md rows 1 to 6: plan check, free archive check, this week's 47 markets in 10 releases, four release times, three wire times.
- Nick: one card, the $39 a month archive, to be bought only if IT's free check shows macro and earnings books in it.
- PK: score whatever lands and report by 22 Dec 10:00Z; PCE and Canada GDP after 23 Dec 14:00Z.

Confidence 8/10 correct (figures reproduce from the files; release instants are scheduled clocks, not checked to the ms; fee rate as briefed), 9/10 mutually exclusive (one row per release, one token per market, NO cross-checks excluded), 4/10 exhaustive (5 of several hundred releases since 1 Mar). To raise exhaustive to 9: the archive pull, publisher-verified release instants, and NO-token books.
