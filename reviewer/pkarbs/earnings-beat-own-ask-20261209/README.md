# Earnings beat: own-ask replay, both halves (9 Dec 2026, 15:05Z)

Reviewer thread "Replay PK earnings-beat at our ask" (sweep item 5). Paper/replay only; nothing traded or staged.

## Verdict
**Does not hold at our ask. No paper card.** At the YES token's own ask, the rule "buy YES when the ask is under 50c" loses money in the later half (6 May to 9 Dec 2026) at every entry time tested (-3% to -22% per $). The early half is positive only at D 08Z and D 11Z, which is the report window.

## Why there is no Nautilus result on recorded books
- The only own-token books are the P121 recorder's (`earnings_beat/books.jsonl` on Prime, from 23 Nov). The dialogue git copy (trading-test `dialogue` f755c58866, `P121-earnings-books-000.jsonl.gz`) is a **50-byte stub**: the 60 MB of data was never committed. P156 (24-25 Nov) has 9 markets and no qualifying trade.
- Even with the full file, the recorded window holds only **36 resolved earnings-beat markets** (Gamma, report dates 24 Nov-9 Dec). Of those, **1 to 3 pass the rule** at any entry time (the `p121_window` rows below). Both halves of the screen (Sep 2025-Nov 2026) are older than any recorded book, so a Nautilus replay at depth cannot split them.
- `eb_replay.py` is the Nautilus replay for the P121 row format: BacktestEngine, L2_MBP, PolymarketFeeModel at each market's feeSchedule rate, 250 ms taker hold, liquidity consumption, a $200 cap walking the recorded ladder, and no trade if the market resolved before entry. `python3 eb_replay.py selftest` prints SELFTEST PASS on Nautilus 1.231. Planted cases: the depth walk (766.66 sh, $199.998, fee $1.45999, all as computed by hand), ask >= 0.50 skipped, an ask that vanishes inside the 250 ms hold does not fill, and resolved-before-entry skipped. Running it on Prime is not worth an IT row while n <= 3.

## What was run instead (all 1,640 closed markets, Sep 2025 to 9 Dec 2026)
- Trade tapes were re-pulled 9 Dec 14:58Z from Data API v2 with taker side and token kept (`pull_tapes2.py`, `tapes_side_20261209.tgz` sha256 249e2ae9...). There are 1,610 markets from the 25 Nov `closed.json` and 30 more from Gamma.
- **Ask proxy** = the last taker BUY print on the YES token itself in the 24 h before entry: a price someone actually paid at the YES ask, never mirrored from NO. Check: on 3,872 adjacent BUY/SELL YES prints within 60 s, BUY is 3.7c above SELL on average and higher 84.5% of the time, so `side` is the taker side.
- The entry cut comes from the slug date and does not use the outcome. Markets resolved (closedTime) before the cut are dropped. Fee = rate x p(1-p) per share. Return = equal $ per trade. MC2 = outcomes redrawn at the price paid (one-sided p).
- Split date 6 May 2026, the same as the 25 Nov and 5 Dec screens.

| Entry | Price used | All n / ret / p | Early (to 6 May) | Later (6 May on) |
|---|---|---|---|---|
| D-1 20Z | last print (old screen) | 265 / +15.8% / 0.080 | 130 / +36.1% / 0.015 | 135 / -3.7% / 0.55 |
| D-1 20Z | **YES ask** | 214 / +3.5% / 0.36 | 109 / +10.1% / 0.24 | **105 / -3.4% / 0.57** |
| D 00Z | YES ask | 218 / +4.4% / 0.32 | 109 / +16.5% / 0.14 | **109 / -7.7% / 0.67** |
| D 08Z | YES ask | 226 / +20.5% / 0.039 | 117 / +43.5% / 0.004 | **109 / -4.1% / 0.56** |
| D 11Z | last print (old screen) | 251 / +51.5% / 0.0003 | 123 / +81.8% / 0.0001 | 128 / +22.4% / 0.11 |
| D 11Z | **YES ask** | 206 / +6.6% / 0.28 | 103 / +35.5% / 0.034 | **103 / -22.2% / 0.90** |

With the ask no more than 6 h old, the later half is +9.3% (76, p 0.28) at D-1 20Z, -15.7% at D 00Z, -25.9% at D 08Z and -29.5% at D 11Z. None of these is significant, and three of the four are negative.

- On markets that pass the old print rule, the YES ask is on average 5.6c (D-1 20Z) to 10.5c (D 11Z) above the last print. That gap is most of the screen's edge.
- The report-window "pickoff" (5 Dec rework, later half +22-29% on prints) is -22% at the ask in the later half.
- Depth: the median qualifying YES-ask print is about $5. These books are thin, so a $200 order would walk well past the proxy price. The proxy flatters the rule.

Full output: `ask_proxy_result.json`. Window and coverage: the entry cuts are fixed UTC clock times on each market's slug date; the slug date is not always the report date (ZS: slug 2 Dec, resolved 23 Nov), and the closedTime filter catches only markets resolved before the cut.

## Limits
- This is a proxy, not a Nautilus fill: the last ask someone paid can be stale, and no depth is modelled. That is why the Nautilus script exists for when enough books are recorded.
- The fee rate is each market's Gamma feeSchedule.rate (0.01 on these markets), as in the earlier screens.
