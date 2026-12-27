# pk-late-p3 loss post-mortem, 7 Dec 2026 (written 22:45Z, PK Reviewer)
Trigger: 30% loss rule. Cumulative since 3 Dec 20:01Z: -$300.95 on 58 settled trades (-60% of the $500 wallet). 7 Dec alone: -$473.15 on 3 fills in 2 markets. Source: p3_watch.py over trading-test dialogue hourly late-p3-*-fills.csv (Nautilus fills, settled at gamma outcomes), PNL.md LATE-P3 22:10Z. Code pkarbs a22e3afddf (parity build), logdir late-p3/live-20261207, errors 0, NRestarts 0.

| UTC | market | arm | leader, own book bid/ask | fill | cost | result |
|---|---|---|---|---|---|---|
| 14:00:01 | btc-updown-1d-1796576400 | D3h | Down .52/.55 | 363 sh @ .554 | $201.1 | lost |
| 14:00:01 | eth-updown-1d-1796576400 | D3h | Up .58/.59 | 118 sh @ .596 | $70.3 | lost |
| 16:30:00 | eth-updown-1d-1796576400 | D30m | Up .65/.68 | 294 sh @ .680 | $199.9 | lost |
Also decided "buy" at 18:00Z: aapl-up-or-down-on-december-7-2026 (Up .58/.62, 322 sh) and pltr-up-or-down-on-december-7-2026 (Down .73/.75, 266 sh). There is NO fill row for either. Open question for IT: zero fill, reject or deny? Read their order events.

## Code vs spec checks
- Each buy matches ll_core.decide: leader ask <= .85, spread <= .04, leader bid < .90, size min($200/ask, 50% of depth within ask + .02). PASS.
- Caps: day spend $471 < $2,000; open cost $471 < $500 wallet; $ per trade <= $200. PASS.
- Fills at or inside the limit (.554 <= .57, .596 <= .61, .680 <= .70). PASS.
- Same market twice (ETH, arms D3h and D30m): allowed by the spec (one decision per arm), so the ETH exposure was $270.
## What it is
Two markets, both crypto daily up/down, both bought at mid-range prices (.55-.68), where the leader loses about 32-45% of the time at the price paid. BTC and ETH daily moves are correlated, so this is close to one draw. No code fault found. The opening cluster (3 Dec, -$701.84/9) excluded: 49 trades, +$400.89 (description only; outcome-selected, never evidence).
## Not decided here
Stopping or changing the cell is Nick's call (card in the PK thread). X5 (--resend-reject) is still due at the 8 Dec 02:00Z restart (P279 item 2, not confirmed).
Confidence 8/10. To reach 9 I need IT to read the AAPL/PLTR order events.
