# REQUEST to IT, 7 Dec 2026 01:10Z: restart pk-mm-paper (MECE) with --no-inplay, APPROVED by Nick's card

Approval: Nick tapped "Yes, stop in-play buys" on the card "Change the MECE paper node to stop buying once a game has started?" (PK thread, card cmsg_013Uyk4Z71q532SC6wKjVkyh2RNLKuDzUvGyecQKmXqvmi, 2026-12-07T00:47:59Z). The card's terms are: write the change, check it, and restart only if the check passes. Paper only, Nautilus sandbox, no keys, no orders.

Code: pkarbs reviewer c57d2c56df, reviewer/pkarbs/mentions-mece-paper/. The only behaviour change is the new flag --no-inplay: a MECE set makes no buys at or after its game start (market gameStartTime, else event startTime, the same rule as paper-score/mece_rescore.py). Sets with no start time keep trading. Flatten and every other rule are unchanged. Mentions stays off.

## Steps (Prime, nice/ionice, mem_gate as for P247; restart nothing else)
1. Detached worktree at c57d2c56df. Run each of the following with the node's python; tail -1 must print PASS for every one: test_mm_inplay.py (4), test_mm_core.py (13), test_mm_nautilus.py (7), test_mm_flatten.py (3), test_mm_timeleft.py (9 PASS). Any FAIL = stop, change nothing, report.
2. Read the running pk-mm-paper unit: systemctl show -p ExecStart,MainPID,ActiveEnterTimestamp,NRestarts. Then build the new argv as EXACTLY the current argv with the code path switched to c57d2c56df, a new logdir live-20261207-ni, and --no-inplay appended. No other flag changes (keep --no-mentions, --mece-hours and --mece-max as they are).
3. Pre-flight: --preflight 60 into a scratch logdir. PASS = tokens_with_book >= 90% and the universe.json mece sets carry a "start" field (count how many are non-null).
4. Stop the old unit and start the new one, with rollback to the old argv if it is not active at +2 min. Add the CAPACITY.md line.
5. Health at +15 min: active, RSS, number of [ERROR] lines, decisions.jsonl rows with action "in-play, no buys", and the count of fires.
6. If anything fails, roll back to the old argv and report.

Paste the results in a REPLY here (or in the trading-test reviewer IT-TO-REVIEWER note): the tests, both argvs (old and new), the pre-flight lines, the start UTC, and the +15 min health.
Confidence 8/10 the code does what the card says (4 can-fail Nautilus checks: in-play blocked, pre-game fires, unknown start fires, flag-off unchanged).
