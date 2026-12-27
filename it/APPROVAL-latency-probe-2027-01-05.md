# APPROVAL: latency probe, Tue 5 Jan 2027 15:00:00Z (JOLTS November). Written 27 Dec 2026 15:2xZ by PK.

## Nick's words, exactly
"4 why is this a question? without it there is no strategy"
(Nick, 27 Dec 2026 15:18:19Z, typed in another chat and relayed to this project by his Duet session, which passed it on as his yes. It is item 4 of a numbered reply whose list Nick was answering; we could not see that list. The mapping of item 4 to this probe comes from the relaying session, not from anything visible to PK.)

## What it is taken to approve, as specced
Spec: it/latency_probe/SPEC-latency-probe-2027-01-05.md (commit a7f99e55ee; copy /mnt/project-files/specs/latency-probe-2027-01-05.md).

| parameter | value | vs spec |
|---|---|---|
| orders | one real order, exactly one post_order call | unchanged |
| side, size | BUY 5 YES shares | unchanged |
| limit price | 0.002 | unchanged |
| most money at risk | $0.01 (code refuses above $0.05) | unchanged |
| type | GTD, post-only, expiry send + 600 s | unchanged |
| event / market | 1495798, "between 7.4M and 7.5M in November?", condition 0x0250fac247d61c31e98ac0476d1b909a13008000000000000000000000000100 | unchanged |
| send time | 2027-01-05T15:00:00.000Z | unchanged |

Nothing is changed from the spec. The ISM Manufacturing market (event 1495787) is record-only, no order. A different release or time (ISM Services 7 Jan 15:00Z, jobs 8 Jan 13:30Z) is NOT covered and needs a new yes.

## Rules for IT
1. This file is the approval for Part B of it/PK-LAT-PROBE-2-APPROVED-2026-12-27.md. Without this file on `reviewer`, IT writes no LIVE_OK.
2. Part A (read only) must be all PASS first. Any FAIL: no LIVE_OK, say why in the reply file.
3. If the order's parameters in the script differ from the table above, do not run; tell PK.
4. This is a latency measurement, not a strategy test and not a trading exception beyond the $0.01 order. Nick's standing line: "without it there is no strategy" (the measured send-to-ack is the missing input to every pickoff $).
