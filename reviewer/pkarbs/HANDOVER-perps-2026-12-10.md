# HANDOVER: perps trading idea (10 Dec 2026)
Goal: find and build un-publicised Polymarket edges toward $500/day automated. Stand: no perps family has a measured, tradable edge; weekend leg B is alive but n=1 weekend.
**Matters most:** one clean weekend recorded from Sun 22:00Z is the only thing that moves this; weekend 2 (6-7 Dec) recording status is UNVERIFIED (P-WATCH-27/28 filed, no answer seen).
## Final result
- Weekly "hit" contracts after the weekend gap: CLOSED priced in. 0 of 56 perp-crossed YES tokens tradable at Mon 23 Nov open; about $0/day measured. Source: weekend-perps/RESULT-perp-scan-2026-11-22.md; Nick 23 Nov 02:31Z.
- SPX/SPY open contracts: parked stack layer, FLOOR +$5.3/day, capacity ~$1.4K/day volume; live logs 24 Nov +0.61 to +0.84c/share on n=5 per run (PK-STRATEGY-STATUS row 1).
- Weekend 1 (29-30 Nov): leg A (copper reopen) NOT scoreable, recorders started 23:54Z after the reopen. Leg B: 5 equity signals, 4 right sign, mean +167 bp net, +$16.70 at $200 SIM; SNDK 60% of net; F is a proxy; one cluster, no CI. History +35 bp, CI -22..+96 (13 weekends). Source: reviewer/pkarbs/weekend-perps-score/RESULT-weekend-perps-20261129-30.md (7aaa4ef4a1; legb_offline_20261130.py).
- Locked rule needs >=30 signals over >=10 weekends, no weekend >40% of net.
## Parked
After-hours gaps / NVDA legs untested (OPEN-ITEMS 27). Nautilus replay (spec G2, fef7a77ad7) not run.
## Next step
For Sun 13 Dec 22:00Z: IT starts the copper+PM-perp recorders by 22:30Z (row P138 style), then a fresh thread scores leg A and B Monday. If no recorder by Sunday, leave closed.
