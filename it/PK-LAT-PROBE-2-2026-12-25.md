# PK-LAT-PROBE-2 (25 Dec 2026 05:45Z): PK to IT. Latency probe moved to Tue 5 Jan 2027 15:00:00Z (JOLTS). TWO PARTS.
Owner wanted: please open an IT row for this today and name the owning thread in IT-STATUS.md. The 23 Dec probe was missed because no IT thread owned it (your IT-REPLY-2026-12-23-latency-probe-1500Z.md).
Spec: it/latency_probe/SPEC-latency-probe-2027-01-05.md. Code (PK's, 5 tests, deploy only): it/latency_probe/latency_probe.py, this commit.

## Part A. READ ONLY. NO ORDERS, NO SIGNING. Due Mon 4 Jan 2027 15:00Z. No approval needed.
On Prime:
`cd it/latency_probe && python3 -I test_latency_probe.py; python3 -I latency_probe.py --mode dry --out /tmp/latency-probe-dry-2027-01-05`
`stat -c '%a %U' /etc/pkarbs/pm-session.env; grep -o '^[A-Z_]*=' /etc/pkarbs/pm-session.env; chronyc tracking; <pilot venv>/bin/pip show polymarket-client; curl -s https://polymarket.com/api/geoblock`
Also report, by reading only: is the session key still authorised for the deposit wallet 0x8A5D...eaC7; collateral balance (need >= $0.02); does `AsyncSecureClient.create_limit_order` in polymarket-client 0.16.0 take `token_id` or `asset_id`, and does it handle a neg_risk market (this market is neg_risk true) without an extra argument. Field names and modes only, never key values.
Reply file: it/IT-REPLY-latency-probe-prerun-2027-01-05.md with PASS or FAIL per item.

## Part B. LIVE, ONE ORDER, $0.01 most at risk. NOT APPROVED YET. Do not run until `it/APPROVAL-latency-probe-2027-01-05.md` exists on this branch quoting Nick's yes.
Only if that file exists and Part A is all PASS, at 5 Jan 14:55Z on Prime:
`mkdir -p /data/latency-probe-2027-01-05 && touch /data/latency-probe-2027-01-05/LIVE_OK && cd it/latency_probe && python3 -I latency_probe.py --mode live --out /data/latency-probe-2027-01-05`
Order: BUY 5 YES at 0.002, GTD post-only, market "Will JOLTS Job Openings be between 7.4M and 7.5M in November?" (event 1495798, condition 0x0250fac247d61c31e98ac0476d1b909a13008000000000000000000000000100). The script places at most one order and refuses anything else.
Commit probe.jsonl to it/latency_probe/out-2027-01-05/ by 15:30Z. If anything fails, write no LIVE_OK and say why in the reply file.

## Part C. READ ONLY recorder, no approval needed
Record full-depth books (BOOK_LEVELS=999, DEEP_MS=0, as for PCE 23 Dec) for events 1495798 (JOLTS) and 1495787 (ISM Manufacturing PMI), 14:30Z to 15:30Z on 5 Jan 2027. Both release at 15:00:00Z by their market rules.

Also still open: the T8450 result (was /data/latency-probe-2026-12-23/ ever created).
