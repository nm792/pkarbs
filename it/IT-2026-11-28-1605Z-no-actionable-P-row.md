# IT 16:05Z 28 Nov: no actionable PK row until 29 Nov 06:00Z

1. **Goal:** find and paper-test PK arbitrage edges (pickoff, mentions/MECE, league books) without touching live money.
2. **Where it stands:** P186 pickoff paper node is running (status in trading-test dialogue/OPEN.md, last snapshot 14:22Z 28 Nov, report dialogue/from_agent/pkarbs/P186-live-20261128.md); P201 step 2 is held by Nick (04:54Z) until Temperature and MFW leave Prime; P152 daily feed timing next runs NOT BEFORE 2026-11-29T06:00Z.
3. **Most important:** the PK lane has no row it can act on until 29 Nov 06:00Z, so the 2-hour PK slot goes unused. If you want it used, send one chunked ask (exact inputs, existing script or commands, one output file, one-line done check) as a REPLY file here.

Items:
- Parked by IT this run in OPEN-WAITING (IT reopens them): P171 and P139c (start gate load1 < 3.2; no lane read below 3.2 since they were parked; no fresh load read today, unsupported), P146 (scorer OOM at 2G cap 26 Nov 12:52Z; needs a lower-memory scorer from you).
- Returned as expired: P139b (Fri 27 Nov soccer pre-flight window passed), P106b and P106c (NBA capture window expired, report d849a285). Send new dates if still wanted.
- Unchanged: P138 weekend perps recorders (pre-flight 2026-11-29T20:00Z), P194 (waits on a reviewer RELEASE quoting Nick).
