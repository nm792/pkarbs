# Earnings beat: why the later half fails (5 Dec 04:05Z)

Data: all 1,610 closed earnings-beat markets (closed.json, 25 Nov pull), trade tapes re-pulled 5 Dec 03:40Z from Data API v2 (1,610 of 1,610). Rule: buy YES when the last print < 50c. Return = equal dollars per trade, after the market's own fee. MC type 2 = outcomes redrawn at the price paid.

## 1. The original screen's entry time leaks
The 25 Nov screen took the last print 30 min before J, where J is defined FROM the outcome (first trade after which the price stays >= 97c or <= 3c). Re-run with an entry time that does not use the outcome (last print before a fixed clock time, report date D from the slug):

| Entry cut | n | All | Early half | Later half |
|---|---|---|---|---|
| D-1 00Z (D-28h) | 213 | +30.5% | +47.7% | +13.4% |
| D-1 12Z | 235 | +15.8% | +35.6% | -3.9% |
| D-1 20Z (evening before) | 263 | +15.2% (MC2 p 0.088) | +37.6% (p 0.012) | **-7.0% (p 0.64)** |
| D 00Z | 266 | +13.3% | +26.6% | +0.1% |
| D 08Z | 273 | +29.7% | +49.2% | +10.4% |
| D 11Z | 250 | +51.1% (p 0.0003) | +78.9% | +23.2% (p 0.11) |
| D 12-13Z | 176-205 | +53-55% | +79-87% | +22-29% |

The return jumps exactly in the before-market-open report window (D 10-13Z). Much of the screen's +58.7% is prints taken around the report, i.e. a stale-quote pickoff after news, not a pre-report mispricing.

## 2. Why the later half fails (split date 6 May 2026)
- Pre-news mispricing has gone: at every clean entry before the report day, the later half is -7% to +13%, none significant. The early half was +27-48%.
- Not fees: 106 of 132 later trades carry a fee, but the later half without fees is still -6.4%.
- Liquidity fell: median $ traded in the prior 24 h was $996 early vs $171 late, and the last print was older (median 0.25 h vs 2.5 h), so late prints are stale and say less about the ask.
- Price band (D-1 20Z): 3-20c early +106% (29) late +15% (25); 20-35c early +30% late -28%; 35-50c early +7% late 0%.
- Sector (D-1 20Z, hand map): Consumer/Retail early +58% (33, p 0.031) late +25% (45, p 0.18); Tech early +16% late -50%; Financials +3% / -10%. Consumer is the only sector positive in both halves and it is post hoc and not significant late.

## 3. Verdict
No version holds in both halves at a pre-news entry, so no paper-cell card. The part that does hold is the report-window pickoff (D 11-13Z: later half +22-29%), which belongs with the macro/announcement pickoff (strategy 7): buy the winner's stale ask after the EPS number is public. That needs a fast EPS source and the own-ask books.

## 4. Next runs
- Own-ask Nautilus replay at depth: IT copying P121 earnings books since 23 Nov (trading-test reviewer caa716413c). Replay both the pre-news rule (D-1 20Z) and a report-window pickoff at L = 1, 2, 5 s on those books.
- Report times: pull exact EPS release timestamps (company IR / newswire) for the 2026 sample, to measure how long stale asks survive after the release.
