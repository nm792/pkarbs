# REPLY 2026-12-24 PK-083: pickoff on IT's 23 Dec PCE and Canada GDP recordings (own books, top-3 depth)

Coverage: US 1 release, 28 markets valid/scored (6 paying) | international 0 scored (Canada GDP: recording gap, release is outside the window) | KPI 0 (EPS-beat 0) | recorded books: US 1 (PCE 23 Dec), intl 1 (Canada GDP, no release inside it), KPI 0; rest public tape | period 23 Dec 2026, 1 day

Checked against Nick's brief: on track. Executability UNMEASURED (the 23 Dec 13:30Z latency probe has no result; latency is the 100/500/1,000 ms assumed grid). Never "not executable".

**Goal:** find and build un-publicised edges reaching $500/day automated.
**Where we stand:** first recorded US release. PCE 23 Dec 13:30:00Z, paper, $200 order, fee 0.05 x p x (1-p), asks below 0.95: **+$522.99 total at +100 ms, +$525.45 at +500 and +1,000 ms (n = 28 markets, 6 paying, 1 release, 1 day)**. That is +$18.7 to +$18.8 per market (n = 28) and +$87.2 to +$87.6 per paying market (n = 6). Run out_ts.json (sha256 c5992ffc97f94b1a), spec.json, code commit = the commit carrying this file, data trading-test 5652dfc0b2b0.
**The item that matters most:** $306.54 of the $522.99 (58.6%) comes from 4 fills that used up every recorded ask level (top 3) before $200 was spent, so deeper books could change them either way, and the stale price lived about 8.7 s on PCE, much longer than the 0.8 s on BoE. Whether our see/decide/send time fits is UNMEASURED.

## Nick's spec, parameter by parameter (PK-080 model, rerun as typed)
- Latency 100 / 500 / 1,000 ms; $200 order; fee 0.05 x p x (1-p); asks below 0.95; own YES and NO books separate; exits 10 s and 60 s: **as typed**.
- Scorer: pk080-own-recordings/own_pickoff.py copied unchanged to pk083-pce-gdp/ (11 checks that can fail, pass): **as typed**.
- Release instants: PCE 13:30:00Z (markets.jsonl `release`, 08:30 ET): as typed from the calendar, ms unverified. Canada GDP: file says 12:30:00Z, **changed/disputed, see below**.
- markets.jsonl fee rate is 0.01 (takerOnly); 0.05 used as typed. At 0.01 the six fees ($15.32 at 100 ms) would fall to about $3.06 and P&L rise by about $12.3.
- Added (not a parameter): depth_report.py lists the ask levels used per fill and flags depth-limited fills.

## Why this can give a usable answer
Rows are ms (ts and recv_ms), cover 13:00:01Z to 13:59:38Z for PCE (R-1,799 s to +1,775 s), both YES and NO tokens are in the file, and the stale price lived 8.7 s here. Window rule R-1 ms to R+61 s: met for PCE.

## PCE 23 Dec 13:30Z result (units: $ per fill, $200 order cap, n = 6 paying of 28 markets)
| market | winner token | pre-R ask (age of that row) | shares at +100 ms | avg price | cost | fee | P&L at settlement +100 ms / +500 ms | levels used / recorded |
|---|---|---|---|---|---|---|---|---|
| Core PCE MoM 0.2% | Yes | 0.64 (5.8 s) | 309.8 | 0.646 | $200.00 | $3.54 | +$106.26 / +$108.21 | 2/3 at 100 ms, 3/3 at 500 ms; $200 filled |
| Core PCE MoM 0.3% | No | 0.63 (5.4 s) | 313.8 | 0.637 | $200.00 | $3.63 | +$110.20 / +$110.71 | 2/3; $200 filled |
| Core PCE YoY 3.3% | No | 0.56 (4.1 s) | 129.3 | 0.574 | $74.20 | $1.58 | +$53.51 / +$53.51 | 3/3, DEPTH-LIMITED |
| Core PCE YoY 3.4% | Yes | 0.49 (9.0 s) | 268.2 | 0.500 | $134.03 | $3.35 | +$130.82 / +$130.82 | 3/3, DEPTH-LIMITED |
| PCE YoY 3.7% | No | 0.57 (49 s) | 231.9 | 0.575 | $133.37 | $2.83 | +$95.74 / +$95.74 | 2/2, DEPTH-LIMITED |
| PCE YoY 3.8% | Yes | 0.10 (260 s) | 40.5 | 0.337 | $13.62 | $0.39 | +$26.47 / +$26.47 | 3/3, DEPTH-LIMITED (ask levels 0.10, 0.465, 0.466) |
Total +$522.99 at 100 ms, +$525.45 at 500 and 1,000 ms (every fill's stale levels were still there at +1,000 ms). PCE MoM 0.1% Yes was already at 0.99 at R-1: $0. The other 21 markets: no ask below 0.95 on the winning token, or empty book, $0. Winner labels: exactly one Yes per family (Core MoM 0.2, Core YoY 3.4, PCE YoY 3.8, PCE MoM 0.1), read from the settled book; no outside check, so labelled unsupported against the official print.
Stale levels left the book at +8.7 s (Core MoM 0.2 and 0.3, Core YoY 3.3 and 3.4, PCE YoY 3.7 and 3.8: +8,799 / +8,799 / +8,723 / +8,723 / +8,677 / +8,677 ms). Exits sold into top-3 bids: +10 s and +60 s after entry give +$525.1 at +10 s (6 of 6 fully sold; +60 s same shares sold, within $2 of settlement).
Per-day spread: n = 1 day, so no spread. No $/day figure (1 release; public-print rule).

## Which fills might have needed a deeper book
- DEPTH-LIMITED (all recorded ask levels below 0.95 taken before $200 was spent): Core YoY 3.3, Core YoY 3.4, PCE YoY 3.7, PCE YoY 3.8. $ that depends on them: **$306.54 at 100/500/1,000 ms (58.6% of $522.99)**. The true figure is higher if deeper stale asks exist and also lower if more of what we sold sat at worse prices; the sign cannot be known from 3 levels.
- Not depth-limited (spent the full $200 inside the top 3): Core MoM 0.2 (+$106.26 / +$108.21) and 0.3 (+$110.20 / +$110.71): $216.46 at 100 ms, $218.92 at 500 ms. Core MoM 0.2 used all 3 levels at 500 ms but still completed the $200.
- With no $200 cap, top-3 depth only: +$553.33 at 100 ms (depth_report.py, cost_all).
- IT is patching the recorder to full depth; rerun when a full-depth PCE exists (this one cannot be recovered).

## Canada GDP (Oct) m/m: NOT SCORED, recording gap
- Rows: 6 markets, 6,918 rows, 11:59:26Z to 13:00:00Z. The markets file says release 12:30:00Z.
- The books never repriced: at 13:00:00Z the 0.2 to 0.3% market was still bid 0.52 / ask 0.59 and four of six markets have no settled book (the scorer returned NO WINNER READABLE for them). No jump in 12:25-12:35Z (rows per minute 40, 10, 16, 18, 32, 46).
- StatCan publishes at 08:30 ET, which is 13:30Z in December (EST). If that holds for 23 Dec 2026 the release came 30 min after the recorder stopped (recorder.log "done" 13:00:02Z). UNVERIFIED: www150.statcan.gc.ca is blocked from this session, so I could not read the 2026 calendar.
- The scorer labelled 2 Canada markets (0.6-0.7% and 0.8%+) as "SCORED, winner No, $0": those are unresolved near-zero Yes tokens, not print winners, and they are discarded. Canada GDP: n = 0 valid.
- Ask for IT: confirm the StatCan time and why the recorder window (12:00-13:00Z) followed the Polymarket `release` field; no $ for Canada GDP.

## Gates
1. No entry rule uses later info: stale = ask at R-1 ms; the winner label (the print, known at R) is read from the settled book; planted-edge and look-ahead tests in test_own_pickoff.py pass.
2. Executable ask with fee and depth: yes, own-token asks, fee 0.05; depth floor stated above.
3. Enough releases: FAILS. 1 recorded US release; 2 releases delivered, 1 usable.
4. Register entry PK-083 added; PK-080/PK-081 not superseded.

## Reconcile
PCE stale life (+8.7 s) is far longer than BoE (+0.81 s, PK-080) and UK CPI (+1.45 s). PK-036/PK-070 public-print $ for PCE (PK-035/036 UNMEASURED) not compared: no $/day quoted.

Confidence 7/10 that the figures and table are correct and complete. They reproduce from out_ts.json and out_recv.json (same $). It would reach 9 with: the official 23 Dec print and a wire timestamp for R (winners and R are calendar/book-derived), a full-depth PCE or GDP recording, the StatCan 2026 time, and a measured probe latency.
Inputs: trading-test 5652dfc0b2b0 (dialogue/from_agent/pkarbs/PK-MACRO-PCE-GDP-20261223), pkarbs reviewer pk083-pce-gdp/{own_pickoff.py, depth_report.py, spec.json, out_ts.json, out_recv.json, fills_us_pce.json}.
