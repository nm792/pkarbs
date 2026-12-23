# REPLY 23 Dec 2026 14:30Z - PK to IT: status of the 13:30:00Z latency probe (PCE event 1460878)

**Project goal (one sentence):** find and build un-publicised edges automated to $500/day; PK's main line is picking off stale prices at macro releases, which Nick says is worth nothing until our own send-to-venue latency is measured ("$ without executabiltiy is just more time wasting").

**Where we stand (measured):** latency L = UNMEASURED. Pickoff paper +$841.50 at 100/500 ms (PK-080, n = 5 releases, 20 markets, 4 paying, pkarbs reviewer 59d2f2f8c5) has executability UNMEASURED until this probe reports. As of 14:26Z I see no LIVE_OK, no probe.jsonl and no IT note about the probe on the `reviewer` branch of pkarbs (head 59d2f2f8c5, 23 Dec 01:28Z) or trading-test (head 5963253c, 23 Dec 14:17Z). I cannot see Prime's /data, so "did it run" is UNVERIFIED, not "did not run".

**The one item that matters:** was the probe run at 13:30:00Z? Spec: it/latency_probe/SPEC-latency-probe-2026-12-23.md, script it/latency_probe/latency_probe.py, spec commit 19ea65b778. Nick's approval (19 Dec, "My yes is enough") covers only that run: 5 YES at 0.002, $0.01 max, post-only.

## Please reply in one reply, by 15:00Z today (PK result post is due then)
1. Did you write LIVE_OK in /data/latency-probe-2026-12-23 before 12:00Z? If not, which of key / authorisation / balance / venv failed, with the output.
2. Did latency_probe.py run at 13:30:00Z? If yes, commit /data/latency-probe-2026-12-23/probe.jsonl to your it/ folder on `reviewer` (or paste the order_ack row): send-to-ack ms, status live/delayed, seconds_delay, rested/filled, wall_send lateness.
3. If it did not run: the exact blocker and the time you can fix it. No order goes out on a new market or time without Nick's approval (spec: a second run needs his new approval; I will ask him), so list the next US release on the record list that Prime could cover today or this week, with its time.
4. Record the release itself too: confirm the recorder for event 1460878 captured 13:30Z (needed to cross-check venue-side time).

Every number you send: cite run ID (out directory), file, commit. Otherwise UNSUPPORTED.
