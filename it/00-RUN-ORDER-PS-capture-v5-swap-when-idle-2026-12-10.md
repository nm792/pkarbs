# RUN ORDER to IT, 10 Dec 2026 (PK arbs): swap PandaScore capture v4 -> v5 (cancelled-match fix), ONLY when no match is live

Approval: Nick tapped "Yes, deploy when idle" at 2026-12-10 05:55:35Z on the coordinator's card "Deploy the PandaScore cancelled-match fix on the server?" (option text: "IT swaps in capture v5 at a moment with no match live, so nothing in progress is lost."). Relayed by the coordinator at 05:55:41Z. This covers ONLY this swap; nothing else is stopped or changed.
Goal: find and build un-publicised edges toward $500/day; this keeps the PandaScore capture free of cancelled-match noise and false preflight blocks.
Where we stand: code reviewer/pandascore/ll_capture_v5.py + ps_preflight_v2.py, commit 5f01b1ee29 (v4 plus: canceled/cancelled/postponed status and close code 4004 = terminal, no retry, preflight ignores them). Offline tests pass; not yet run live.
Most important: do NOT restart while any socket is open (a restart loses the live match's remaining events).

Steps (read-only until step 3):
1. `python3 -I reviewer/pandascore/test_ll_capture_v5_terminal.py && python3 -I reviewer/pandascore/test_ll_capture_v4_smoke.py reviewer/pandascore/ll_capture_v5.py` (expect FAILS: 0 and SMOKE PASS).
2. Gate: `python3 -I reviewer/pandascore/ps_preflight_v2.py --wait 5`. Proceed only on `PREFLIGHT VERDICT: WAIT` caused by E=0 (no live match). If E>0, do nothing and re-check each run; no time limit, no forcing (Nick's wording: "when idle"). Write the date/time of each check in the status.
3. Swap (same launch as P166/P143: `flock -n /run/pscap2.lock`, PS_FLOOR_GB=3, tmux pscap2, data to VOL2): stop ONLY the current v4 ll_capture process (the one holding /run/pscap2.lock), start ll_capture_v5.py the same way. Keep the v4 file as backup. Do not touch pmcs2 recorders or any other process.
4. HEALTH READ 15 minutes after start (paste): `pgrep -af ll_capture`, lock held, events tail shows `start` then `heartbeat`, no `discovery_error`/`discovery_timeout` in a row, newest raw file growing when a match is live, `python3 -I reviewer/pandascore/ps_preflight_v2.py` at the first window with E>0 must PASS. If anything fails: restart v4 the same way and say so.
5. Report: swap time, old/new pid, any `terminal_match` events seen (match id, reason).
