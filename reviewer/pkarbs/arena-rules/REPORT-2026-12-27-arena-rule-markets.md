# Arena-rule markets resolving 31 Dec 2026 12:00 ET: assessment (27 Dec 2026, read about 06:20-06:50Z)

Checked against Nick's brief: on track. Brief (Nick, 27 Dec 05:40Z, as typed): "the point is not 'the two leaders' but our assessment of the resolution criteria. Since google has three high ranked models, if there is no additional testing between now and the resolution date, it may be that there is a small edge in checking many such contracts". Scope widened to the other arena-rule markets on Nick's "yes" 06:17Z. Parameters: markets = all arena-rule markets listed (as typed/yes); pricing = each token's own CLOB asks, $200 per side, fee 0.05*p*(1-p) taker (market feeSchedule rate 0.05, takerOnly; docs.polymarket.com/trading/fees); candidate only.

## Result
No resolution-text edge found. Every board shows ORDINAL ranks (1,2,3...), including ties on rounded score (e.g. Math 5 and 6 both 1,532 get different ranks). So the "tied rank" and "unrounded score" clauses never fire in what arena.ai shows today, and Google's three models do not create a tie; they split Google's vote and block other labs from ranks 2-4. The only gap that looks small against its price is Chinese third place (Z.ai 1,477 vs Moonshot 1,475). It is a candidate, not a finding.

## Boards read (Chrome, arena.ai, own tab, no bot check hit; points = Arena score)
- Text Overall, style control ON (labs view): OpenAI 1,552; Google 1,529; Meta 1,515; Anthropic 1,505; Moonshot 1,488; Alibaba 1,485; Z.ai 1,483; Xiaomi 1,481.
- Text Overall, style control OFF (labs view, 9,587,327 votes, 24 Dec): OpenAI 1,548; Google 1,539; Anthropic 1,511; Meta 1,507; Xiaomi 1,492; Alibaba 1,487; Z.ai 1,477; Moonshot 1,475; Baidu 1,468; DeepSeek 1,452; ByteDance 1,449.
- Math (style off; 741,996 votes, 415 models, 24 Dec): OpenAI 1,578; Google 1,540/1,536/1,535/1,532 (ranks 2,3,4,6); Anthropic 1,532 (rank 5), 1,530; best Chinese Z.ai 1,508, Alibaba 1,507. Labs view not re-read (browser disconnected); lab order inferred from the models view.
- WebDev (Overall; 1,163,800 votes, 178 models, 23 Dec; labs view read): OpenAI 1,938; Anthropic 1,853; Moonshot 1,780; Google 1,762; Microsoft 1,742; Alibaba 1,736; MiniMax 1,732.
- No AutoEval or Preliminary tag appeared on the text pages.

## Per market (YES ask for $200, avg price, break-even probability after fee; depth at top of book)
| Market (ordered by 31 Dec rule) | Gap on board | Price (break-even P) | Verdict |
|---|---|---|---|
| Style ON #1: OpenAI | +23 pts over Google | 0.989 (0.990) | fair; no edge |
| Style ON #2: Google | +14 over Meta, 23 under OpenAI | 0.908 (0.912); top 0.89 x 90 sh | possible small edge: Google #2 needs no flip of 23 pts nor a 14-pt Meta jump; WebDev/Math lab markets with similar buffers price 0.95+. Unsupported probability |
| Style ON #3: Meta | +10 over Anthropic | 0.900 (0.904); bid 0.75 | roughly fair |
| Math best: OpenAI | +38 over Google | 0.934 (0.937); only 21 sh at 0.933 | cheap versus Style #1 (23 pts at 0.989); Math has 13x fewer votes so wider noise; candidate, thin |
| Math #2 Google / #3 Anthropic | 8 and 24 pts buffers | 0.958 / 0.952 | fair |
| WebDev best: OpenAI | +85 | 0.983 | fair |
| WebDev #2: Anthropic | +73 over Moonshot | 0.968 | fair |
| WebDev #3: Moonshot | +18 over Google | 0.937 (0.940); bid 0.65, wide | fair to slightly rich; Google needs +18 in one update |
| Chinese best: Xiaomi | +5 over Alibaba | 0.940 (0.943) | fair or slightly rich; Alibaba YES 0.095 avg (needs +5 flip) |
| Chinese #2: Alibaba | +10 over Z.ai | 0.933 | fair |
| Chinese #3: Z.ai YES 0.85 / Moonshot YES 0.10 | +2 only | Z.ai NO: 855 sh avg 0.234 (0.243); Moonshot YES avg 0.193 (0.201) | candidate: a 2-pt gap is inside normal Arena noise, market implies about 15-20% flip. Break-even P(flip) = 24%. I have no noise measurement; unsupported |
| #1 tie market: Anthropic NO | Anthropic 37 under #1 | 0.963 (0.964); 116 sh at 0.96 | no tie exists to pay Yes; only a new model could. Max +3.6c/sh; hold-to-resolution needs Nick's word |
| Chinese "best / top 3 by score" (strict, no ties) | n/a | Yes 0.002 | no edge |
Style/Math/WebDev non-leading tokens at 0.001-0.02 asks are lottery tails; thin NO books (0.999 ask) give under 0.1c/sh, no use.

## Verdicts
- Stand-alone: none proven. Net win if right is 1-9c/share on the favourite side; $200 per side gives at most about +$8 to +$19 per market if right (e.g. Style #2 Google 220 sh x 0.088 = +$19; Meta #3 +$21), and total loss if wrong. No $/day.
- Stack layer: yes in principle (all are one correlated bet that no new arena model lands and scores stay put until 31 Dec; do not count them as independent). What would settle it: (1) Arena's confidence-interval column and per-model vote counts for the 2-pt Chinese gap and the Math board; (2) history of Arena score changes between updates (boards read were dated 23-24 Dec, so none updated in 3 days; how often they update before 31 Dec is unknown); (3) a re-read of all five boards on 30 Dec and any new model announcement.
- Nick's thesis (Google's three models create a rank tie): not supported on today's site; only risk is a resolver reading a different rank display than the ordinal one seen.

Coverage and timing: prices read 27 Dec about 06:30Z (CLOB books, own token each), boards 24 Dec data. Not read: Math labs view; Chrome extension disconnected before that read.
Confidence: 6/10. Boards, rules, prices and fees are read live; the flip probabilities are not measured.
