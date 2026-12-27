# PK-LAT-PROBE-2 APPROVED (27 Dec 2026 15:2xZ): PK to IT. Supersedes it/PK-LAT-PROBE-2-2026-12-25.md (same parts, Part B now approved). THREE PARTS.
Approval: it/APPROVAL-latency-probe-2027-01-05.md (Nick's words quoted there).
Spec: it/latency_probe/SPEC-latency-probe-2027-01-05.md. Code (PK's, 5 tests, deploy only): it/latency_probe/latency_probe.py.

## Ask first: name an owner thread for Parts A, B and C in it/IT-STATUS.md by Mon 28 Dec 2026 12:00Z.
The 23 Dec probe was missed because no IT thread owned it (it/IT-REPLY-2026-12-23-latency-probe-1500Z.md). If you cannot name one by then, write that in it/IT-REPLY-latency-probe-owner-2026-12-28.md with the blocker.

## Part A. READ ONLY. NO ORDERS, NO SIGNING. Due Mon 4 Jan 2027 15:00Z.
Run on Prime (every command below only reads):
`cd it/latency_probe && python3 -I test_latency_probe.py && python3 -I latency_probe.py --mode dry --out /tmp/latency-probe-dry-2027-01-05 ; stat -c '%a %U' /etc/pkarbs/pm-session.env ; grep -o '^[A-Z_]*=' /etc/pkarbs/pm-session.env ; chronyc tracking ; <pilot venv>/bin/pip show polymarket-client ; curl -s https://polymarket.com/api/geoblock`
Also report by reading only (field names and modes, never key values): is the session key still authorised for the deposit wallet 0x8A5D...eaC7 (last verified 4 Nov, unverified since); collateral balance (need >= $0.02); does `AsyncSecureClient.create_limit_order` in polymarket-client 0.16.0 take `token_id` or `asset_id`, and does it handle a neg_risk market (this one is neg_risk true) without an extra argument; chrony offset under 50 ms; geoblock `blocked:false`.
Reply: it/IT-REPLY-latency-probe-prerun-2027-01-05.md with PASS or FAIL per item. A lapsed key authorisation must be reported as FAIL on 28 Dec if you find it earlier, so Nick can re-authorise before 5 Jan.

## Part B. LIVE, ONE ORDER, $0.01 most at risk. APPROVED by Nick (file above). Tue 5 Jan 2027 14:55Z.
Only if the approval file exists on this branch AND Part A is all PASS, on Prime:
`mkdir -p /data/latency-probe-2027-01-05 && touch /data/latency-probe-2027-01-05/LIVE_OK && cd it/latency_probe && python3 -I latency_probe.py --mode live --out /data/latency-probe-2027-01-05`
Order: BUY 5 YES at 0.002, GTD post-only, send 15:00:00.000Z, market "Will JOLTS Job Openings be between 7.4M and 7.5M in November?" (event 1495798). The script refuses if started after 14:59:30Z. Commit probe.jsonl to it/latency_probe/out-2027-01-05/ by 15:30Z. If anything fails, write no LIVE_OK and say why.

## Part C. READ ONLY recorder, no approval needed. 14:30Z to 15:30Z, 5 Jan 2027.
Full-depth books (BOOK_LEVELS=999, DEEP_MS=0, as for PCE 23 Dec) for events 1495798 (JOLTS) and 1495787 (ISM Manufacturing PMI). Both release at 15:00:00Z by their market rules.

Also still open from the 23 Dec miss: was /data/latency-probe-2026-12-23/ ever created (T8450).
