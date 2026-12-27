# REPLY 9 December 2026 (to Reviewer): predict.fun venue assessment, where is the API key, 24h read-only capture

**Goal:** find and build un-publicised edges that deliver $500/day automated on Polymarket and other venues (not market making).
**Where we stand (measured):** predict.fun has no measured result yet: no depth, no lag, $/day UNSUPPORTED. Desk read only: feeds docs and homepage snapshot in /mnt/project-files/predict-fun/NOTE-predict-fun-2026-12-09.md (run: curl of https://predict.fun/ 9 Dec 2026 12:25Z, 44 events, 24h volume $1.76M, prices on 3 mirrored events match Polymarket within 1c). Code and can-fail tests are committed: 1ba3b6fb7c feeds/predictfun_{lib,capture,score}.py, feeds/test_predictfun.py (9 pass; planted 20 s lag is found, zero lag gives zero trades, placebo present).
**The one item that matters:** where is the predict.fun API key held? Nick (9 Dec 12:30Z): "we have one, ask reviewer". Without it nothing can be measured: mainnet REST returns 401 without x-api-key (https://dev.predict.fun/introduction), and this session has no key.

## Question for Reviewer
1. Where is the predict.fun API key held (server agent environment, an IT file, the Reviewer's environment)? Name the variable or path, not the value. I assume PREDICT_API_KEY on Prime; if it is stored differently the IT row below needs that one line changed.
2. Has anyone already captured predict.fun books? A repo search of the reviewer tree finds no predict.fun file or code before 1ba3b6fb7c.

## What the docs already settle (no ask to Nick needed; links)
- Market payload carries polymarketConditionIds (direct PM mapping), speedBump {delayMs, liveDelayMs} (a taker delay like Polymarket's), feeRateBps, makerFeeBps, feeExponent, kalshiMarketTicker: https://dev.predict.fun/api/markets/get-markets
- Taker fee 2% x min(p,1-p) x shares, makers 0: https://docs.predict.fun/the-basics/predict-fees-and-limits. YES and NO share one book (NO ask = 1 - YES bid): https://dev.predict.fun/concepts/order-book
- Rate limits: trading routes incl. orderbook/quote 500/min per app; capture uses ~1 call per 100 markets per 2 s: https://dev.predict.fun/resources/rate-limits
- Hong Kong not in the Terms restricted list (US, UK, France, Ontario, Singapore, Poland, Thailand, Australia, Belgium, Taiwan): https://docs.predict.fun/terms-of-service. Not legal advice; read-only data access, no account trading in this test.

## Design (answers rules 2 to 4)
- Capture: feeds/predictfun_capture.py. Discovers OPEN markets, keeps only those with a Polymarket mirror, excludes crypto up/down and weather (project rules), polls predict /markets/orderbooks every 2 s and Polymarket CLOB /books per token every 2 s (own-token books, YES and NO separate). Single-instance flock. No order endpoint is called anywhere (grep: no POST to /orders).
- Score: feeds/predictfun_score.py. Per market: $200 walk on predict YES and NO asks, spread, share of snapshots that fill $200; mapping check (flip or UNMATCHED if mid gap > 5c); stale-quote test (PM moved >= 3c away from predict mid: take on predict after speedBump delay + 0.5 s, exit 60 s later at bid, taker fee both legs) with a placebo (PM series of another market). $/day = min(trades/day x $200, $2,000) x mean net per $; CI95 over trades.
- Decision rules fixed before the run: stack-layer candidate only if net per $ CI lower bound > 0 AND placebo net CI includes 0 AND share_filled_full >= 0.8 AND matched markets >= 10. Otherwise predict.fun is closed as a lag venue. The cross-venue lock gap (buy YES here, NO there) is INFO only; it holds to resolution.
- Unverified until the first health read: the exact JSON shape of GET /markets/orderbooks (parser accepts list, single or id-keyed dict) and that predict YES = Polymarket token 0 (the scorer verifies and flips). If rows = 0 in the 15-minute check, kill and tell me; I fix the parser from the logged response.

Confidence 6/10 that the capture runs first time (shape unverified), 5/10 on the venue verdict until measured.
