# Latency probe order, Tue 5 Jan 2027 15:00:00Z (spec, written 25 Dec 2026 05:45Z)

**Status: PROPOSED. Nick has NOT approved this slot yet. No LIVE_OK and no order until his yes is recorded in `it/APPROVAL-latency-probe-2027-01-05.md` on pkarbs `reviewer`.**

Replaces the slot in `SPEC-latency-probe-2026-12-23.md` (commit 19ea65b778), which did not run: IT had no job for it and never wrote LIVE_OK (it/IT-REPLY-2026-12-23-latency-probe-1500Z.md, commit 69f8b8960c; register PK-081, PK-084). Nick's 19 Dec approval covered only 23 Dec 13:30Z.

## Nick's words and parameter marks
19 Dec 02:45Z "1-3 are OK", 02:47Z "Send it", 02:54Z "My yes is enough": one real small order at the next US release to measure our own delay to the venue.
- one real order, 5 YES shares, limit 0.002, $0.01 most at risk, post-only, self-expiring: **as typed / unchanged**
- release, time and market: **changed** (23 Dec 13:30Z PCE to 5 Jan 15:00Z JOLTS), so it needs his new yes.
- new guard (tick must be 0.001): added, makes the script refuse in one more case, changes no order parameter.

## Why this slot
Next US releases with a Polymarket market after 23 Dec (Gamma public-search read 25 Dec 05:38Z, 10 queries: ISM, JOLTS, job openings, jobless claims, PMI, unemployment, payrolls, inflation, GDP, CPI): none ends between 25 Dec and 4 Jan. First two are both Tue 5 Jan 2027, 10:00 AM ET = 15:00:00Z by their own rules text: JOLTS November (event 1495798, 8 markets, Gamma volume 38,327 shares) and ISM Manufacturing PMI December (event 1495787, 10 markets, 7,670 shares). JOLTS is the busier book, so it is the better load test. Later: ISM Services 7 Jan 15:00Z, jobs and unemployment 8 Jan 13:30Z. Release times are from the market rules, not checked against the BLS or ISM calendars (UNVERIFIED).

## Order (exact)
| item | value |
|---|---|
| Event | JOLTS Job Openings: November 2026, event 1495798, slug `jolts-job-openings-november-2026`; rules: BLS release "currently scheduled to be released on January 5, 2027, at 10:00 AM ET" |
| Market | "Will JOLTS Job Openings be between 7.4M and 7.5M in November?", condition `0x0250fac247d61c31e98ac0476d1b909a13008000000000000000000000000100` |
| Token | YES `1047704136730407101138193129794838324376696808824742295779462445213425860864` |
| Order | BUY 5 shares (venue minimum 5), limit **0.002**, GTD post-only, expiry = send + 600 s |
| Send time | 2027-01-05T15:00:00.000Z, exactly one `post_order` call |
| Most money at risk | **$0.01** (5 x $0.002). Code refuses above $0.05 |

Read live 25 Dec 05:39Z (CLOB /markets, /book, /clob-markets): active true, closed false, accepting_orders true, seconds_delay 0, tick 0.001, minimum size 5, neg_risk true. YES bids 0.019 (13), 0.018 (160), 0.011 (254), 0.010 (673.14), 0.005 (50), 0.003 (576), 0.002 (350), 0.001 (3,215); asks 0.081 (84), 0.082 (160). So 0.002 rests six levels under the best bid. Dry run from this container 25 Dec 05:40Z: "dry ok: guards pass, nothing signed or sent".

## Code
`it/latency_probe/latency_probe.py` and `test_latency_probe.py` (5 tests pass) on pkarbs `reviewer`, this commit. Changes from 19ea65b778: market constants, SEND_AT, one new guard (tick must be 0.001, because 0.002 is not a valid price on a 0.01-tick book). Written and tested by PK; IT deploys and runs only.

## Who does what, and by when (all UTC)
1. Nick: yes or no on the card. Until yes, nothing live.
2. IT, read only, due Mon 4 Jan 2027 15:00Z (24 h before, so a lapsed key can still be fixed): key file `/etc/pkarbs/pm-session.env` present, mode 600, holds `POLYMARKET_SESSION_PRIVATE_KEY` and `POLYMARKET_DEPOSIT_WALLET` only; session key still authorised for the deposit wallet (last verified 4 Nov: UNVERIFIED now); collateral >= $0.02; geoblock `blocked:false` from Prime; venv has `polymarket-client==0.16.0`; `create_limit_order` accepts `token_id` (or needs `asset_id`) and handles a neg_risk market; `chronyc tracking` offset under 50 ms; `python3 -I test_latency_probe.py` and `--mode dry` pass on Prime. Report as `it/IT-REPLY-latency-probe-prerun-2027-01-05.md`.
3. IT, 5 Jan 14:55Z, only if step 1 is yes and step 2 passed: `mkdir -p /data/latency-probe-2027-01-05 && touch /data/latency-probe-2027-01-05/LIVE_OK && python3 -I latency_probe.py --mode live --out /data/latency-probe-2027-01-05`. The script refuses if started later than 14:59:30Z.
4. IT: record full-depth books for events 1495798 and 1495787 from 14:30Z to 15:30Z (same recorder settings as the 23 Dec PCE window).
5. IT: commit `probe.jsonl` to `it/latency_probe/out-2027-01-05/` by 15:30Z. PK posts the result by 16:30Z and adds the register entry.

Script refuses (no order) if: wrong market, token, price or size; stake over $0.05; seconds_delay not 0; not accepting orders; tick not 0.001; 0.002 not strictly below the best bid; price crosses the ask; key file readable by group or others; owner key present; no LIVE_OK; started under 30 s before send time. Backstop: if the order is still open at 15:11:30Z the script cancels that one order id.

## What is measured
send-to-ack ms on the monotonic clock (n = 1 order), ack status live or delayed, seconds_delay, rested or filled, send lateness, signing ms separately. Read against the measured stale-ask windows: PCE 23 Dec asks gone at +8,677 to +8,799 ms (n = 6 markets, PK-084), Bank of England 17 Dec +810 and +821 ms (n = 2, PK-080). Not measured: print-to-us time (BLS to our feed) and queue time to a fill. One sample cannot support any $ figure.

## Four gates (a measurement, not a strategy test)
1. Nothing known after entry is used: market, price and time are fixed constants now. PASS.
2. Executable ask, fees, depth: not applicable, resting order, no P&L claimed.
3. Enough recorded markets: n = 1 order gives one latency point. Stated.
4. Register: PK-085 added for this spec; result entry follows the run.
Why the test can give a usable answer (Nick 19 Dec): it sends a real order at the release instant, which is the only way to measure our send-to-ack under release load.

## Risks
- Key authorisation may have lapsed since 4 Nov: then the script exits before any order, and Nick would need to re-authorise on his machine. Step 2 finds this 24 h ahead.
- Tick or book could change by 5 Jan (bid falls to 0.002 or lower): the script refuses, no order, and the slot is missed. Next candidates ISM Services 7 Jan 15:00Z and jobs 8 Jan 13:30Z would each need a new yes.
- The script has never sent a live order; client calls checked by signature and dry run only.

## Confidence: 7/10
To reach 9: IT's pre-run read (key, authorisation, balance, geoblock, client call on a neg_risk market) by 4 Jan 15:00Z, and the 15:00Z time checked against bls.gov/schedule (host not read here).
