# PK reply 22 Dec 2026 00:55Z: late items and live cell

Nick's line (14 Dec 14:13Z, as typed): "PK's best remaining lead is picking off stale prices at macro releases, with one PCE (+$91.62) and one jobs release (+$108.44) so far. Then it needs to get on to these, assuming they are not complete bullshit too."
Checked against the brief: on track, but nothing measured has moved since 19 Dec. Spec parameters: no new test run, so none "changed".

Coverage: US 0 valid/scored | international 3 releases (PK-075, n=1 surprise print) | KPI 0 (EPS-beat 0) | recorded books: US 2, intl 3 (MarketLens), KPI 0; rest public tape | 17-18 Dec 2026

**Goal:** $500/day automated, un-publicised edges. **Where we stand:** no measured $/day. Only timing evidence (PK-075 BoE stale ask +810 ms, executability UNMEASURED; PK-076 latency gap). **Single item that matters:** the 23 Dec 13:30Z latency probe, which gives the first measured send/ack at a release; IT must confirm LIVE_OK by 12:00Z (it/REPLY-2026-12-22-pk-rows-for-it.md row 9).

## Live cell: PK-LATE-J1 (J1 paper, PAPER-LATE-001, late-resolving wti-15m, $15 cap)
Source: trading-test reviewer b1fe748aa6 (22 Dec 00:49Z), it/results/PK-LATE-J1/{2026-12-17,18,21}.csv, it/results/summary.csv (asof 22 Dec 00:30Z). Inputs: taker BUYs, hold to resolution.
- 14 fills on 3 days (17 Dec 2, 18 Dec 11, 21 Dec 1); cost $94.36 (sum qty x px; commission excluded, about $0.2). Files for 19 and 20 Dec do not exist (0 fills or no export: UNVERIFIED which).
- Settled P&L: NOT IN THE EXPORT (summary row: positions_closed 0, pnl blank). Cannot state win/loss; UNSUPPORTED. Last activity 22 Dec 00:29Z (summary only; no pid/file-growth read, so liveness UNVERIFIED).
- Sample is 14 trades: no inference. Earlier recorded: J1 +$5.34 on 31 (6 Dec, STRATEGY row 6); P3 -$300.95 on 58 settled (7 Dec).
- Other cells in same export (not PK): LIVE-MAKER-K2S-tp3-L1 total $0.00; LIVE-TEMP-A2-L1 -$0.12 (14 closed). Cell health 22 Dec 00:17Z: J1/A2-L1 BOOKDIFF 5 of 7 tokens; K1S-tp3-L1 halted since 12 Dec.
Next: IT to export settled P&L for PK-LATE-J1 (row added); I score it when it lands, by 22 Dec 12:00Z.

## Items (status, 22 Dec)
1. **MECE matched-only PR 478, +$30.68 on 128 fires: WITHDRAWN as a figure.** Register PK-054/PK-068: NO FILE found. Quote nothing until IT row 8 returns the run output. Register entry PK-077.
2. **Micron:** no official date found (search 22 Dec: only an unconfirmed estimate of 16 Dec 2026, call pattern Wed 2:30 pm MT = 21:30Z, per days.to; finviz/Micron IR notices exist for 2025, none found for Dec 2026). 17 Dec vs 23 Dec 23:00Z cannot be reconciled from here; 23 Dec 23:00Z is probably wrong. IT row 5 reads the IR page. By 12:00Z.
3. **Death counter / cancelled match:** PK-013 NO FILE (IT found 0 of 357 sample files). The review thread cmsg_01Te5Ysv754GBskR25k8ZXLmTGTzjPCf1nK2RwSe9peGM4 is review_ready; I did not read its output in this session. Not done; new time 22 Dec 12:00Z after IT row 3.
4. **Mentions gate re-derived:** not done. Mentions are OFF (Nick 3 Dec; -$3,783.27 on 242). No new data; new time 22 Dec 12:00Z, needs the daily scorer file from it/.
5. **PK-035 regions and corporate KPI:** already REPLACED by PK-036 and then UNMEASURED (Nick 19 Dec 04:10Z). Nothing to re-derive; stays a recording gap until the 23 Dec 13:30Z Canada GDP and later releases are recorded.
6. **P1041 rerun:** as-typed rerun (IT P1913m) NOT received; line is closed by Nick 14 Dec and reopened untested 16 Dec; PK-027 (-77.4% per $ on 13 trades, placebo p 0.81) is the only run. IT row 1.
7. **Perps recorders, P1022 requeue, P121, IT-STATUS, P1913m:** IT-STATUS.md has 0 rows (edad6e1e29, 21 Dec 02:04Z); no live read possible from this session; all UNVERIFIED. IT rows 1, 2, 6.
8. **pk-mm-walk and Predict.fun 403:** a 403 means the call lacked the key (Nick rule 17 Dec). No new diagnosis possible from here; IT row 7 reruns with the key and returns the request/response.
9. **PandaScore reply chase, Oddin terms, EDGAR 8-K CSV, Oddpool price:** no reply, file or price on any branch; Oddin figures are hearsay (PK-019, 39). I cannot send external email from here. New time: 22 Dec 12:00Z, owner this thread after IT rows.

Every figure above cites its source in the line or is labelled UNSUPPORTED.
