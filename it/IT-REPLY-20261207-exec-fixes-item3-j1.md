
## 2026-12-08T04:12:47Z P279 J1 pk-late-paper (p261_parity.py)

Prime code folder /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0 (git archive of d87b8decd0); blob sha256 check PASS
old ExecStart argv:
    /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261208-j1 --run-s 86400 --usd-trade 15
sha256 Prime vs J1: MATCH
test test_ll_core.py: rc 0; PASS (10 checks)
test test_ll_nautilus.py: rc 0; leader-paper/test_ll_nautilus.py:51: Pandas4Warning: Timestamp.utcnow is deprecated and will be removed in a future version. Use Timestamp.now('UTC') instead. eng.run() PASS (5 checks; Nautilus fills)
test test_ll_recorder.py: rc 0; PASS (2 checks; recorder)
test test_ll_caps.py: rc 0; 'n_fills': 16, 'cost': 1920.0, 'actions': ['buy', 'daily cap'], 'wallet_cap': 0, 'daily_cap': 4} OFF {'n_fills': 9, 'cost': 1080.0, 'actions': ['buy'], 'wallet_cap': 0, 'daily_cap': 0} PASS (3 checks)
test test_ll_replay.py: rc 0; PASS (5 checks: replay reproduces planted decisions/fills; parity catches a decision and a fill mismatch)
test test_ll_wallet_settle.py: rc 0; nstead. eng.run() runs {'settle': ({'e1': 483.0, 'e3': 483.0}, 401.0816), 'control': ({'e1': 483.0}, 209.0408)} PASS (4 checks: $500 cash binds; settlement inside Nautilus refills it; control refuses)
test test_ll_d1_x5.py: rc 0; amp.utcnow is deprecated and will be removed in a future version. Use Timestamp.now('UTC') instead. eng.run() PASS (9 checks: D1 planted 0.5 s timer lag changes the decision; X5 resend once on reject)
P279 P261 J1 pk-late-paper FAILED at step 4: running argv already has the new flags; untouched (no model, p261_parity.py)

## 2026-12-08T04:22:32Z P279 J1 pk-late-paper (p261_parity.py)

Prime code folder /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0 (git archive of d87b8decd0); blob sha256 check PASS
old ExecStart argv:
    /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261208-j1 --run-s 86400 --usd-trade 15
sha256 Prime vs J1: MATCH
test test_ll_core.py: rc 0; PASS (10 checks)
test test_ll_nautilus.py: rc 0; leader-paper/test_ll_nautilus.py:51: Pandas4Warning: Timestamp.utcnow is deprecated and will be removed in a future version. Use Timestamp.now('UTC') instead. eng.run() PASS (5 checks; Nautilus fills)
test test_ll_recorder.py: rc 0; PASS (2 checks; recorder)
test test_ll_caps.py: rc 0; 'n_fills': 16, 'cost': 1920.0, 'actions': ['buy', 'daily cap'], 'wallet_cap': 0, 'daily_cap': 4} OFF {'n_fills': 9, 'cost': 1080.0, 'actions': ['buy'], 'wallet_cap': 0, 'daily_cap': 0} PASS (3 checks)
test test_ll_replay.py: rc 0; PASS (5 checks: replay reproduces planted decisions/fills; parity catches a decision and a fill mismatch)
test test_ll_wallet_settle.py: rc 0; nstead. eng.run() runs {'settle': ({'e1': 483.0, 'e3': 483.0}, 401.0816), 'control': ({'e1': 483.0}, 209.0408)} PASS (4 checks: $500 cash binds; settlement inside Nautilus refills it; control refuses)
test test_ll_d1_x5.py: rc 0; amp.utcnow is deprecated and will be removed in a future version. Use Timestamp.now('UTC') instead. eng.run() PASS (9 checks: D1 planted 0.5 s timer lag changes the decision; X5 resend once on reject)
new ExecStart argv:
    /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261208-j1p --run-s 86400 --usd-trade 15 --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject
preflight output (tail):
```
ot overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.251935326Z [WARN] PAPER-LATE-001.LATE-085: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.251951299Z [WARN] PAPER-LATE-001.LATE-086: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.251967961Z [WARN] PAPER-LATE-001.LATE-087: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.251991784Z [WARN] PAPER-LATE-001.LATE-088: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.252009108Z [WARN] PAPER-LATE-001.LATE-089: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.252025230Z [WARN] PAPER-LATE-001.LATE-090: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.252041944Z [WARN] PAPER-LATE-001.LATE-091: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.252059567Z [WARN] PAPER-LATE-001.LATE-092: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.252076561Z [WARN] PAPER-LATE-001.LATE-093: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
2026-12-08T04:23:51.252093094Z [WARN] PAPER-LATE-001.LATE-094: The `Strategy.on_stop` handler was called when not overridden. It's expected that any actions required when stopping the strategy occur here, such as unsubscribing from data
RC=0
```
P279 P261 J1 pk-late-paper FAILED at step 4: J1 preflight did not print PASS; untouched (no model, p261_parity.py)

## 2026-12-08T04:42:34Z P279 J1 pk-late-paper (p261_parity.py)

Prime code folder /mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0 (git archive of d87b8decd0); blob sha256 check PASS
old ExecStart argv:
    /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261208-j1 --run-s 86400 --usd-trade 15
sha256 Prime vs J1: MATCH
test test_ll_core.py: rc 0; PASS (10 checks)
test test_ll_nautilus.py: rc 0; leader-paper/test_ll_nautilus.py:51: Pandas4Warning: Timestamp.utcnow is deprecated and will be removed in a future version. Use Timestamp.now('UTC') instead. eng.run() PASS (5 checks; Nautilus fills)
test test_ll_recorder.py: rc 0; PASS (2 checks; recorder)
test test_ll_caps.py: rc 0; 'n_fills': 16, 'cost': 1920.0, 'actions': ['buy', 'daily cap'], 'wallet_cap': 0, 'daily_cap': 4} OFF {'n_fills': 9, 'cost': 1080.0, 'actions': ['buy'], 'wallet_cap': 0, 'daily_cap': 0} PASS (3 checks)
test test_ll_replay.py: rc 0; PASS (5 checks: replay reproduces planted decisions/fills; parity catches a decision and a fill mismatch)
test test_ll_wallet_settle.py: rc 0; nstead. eng.run() runs {'settle': ({'e1': 483.0, 'e3': 483.0}, 401.0816), 'control': ({'e1': 483.0}, 209.0408)} PASS (4 checks: $500 cash binds; settlement inside Nautilus refills it; control refuses)
test test_ll_d1_x5.py: rc 0; amp.utcnow is deprecated and will be removed in a future version. Use Timestamp.now('UTC') instead. eng.run() PASS (9 checks: D1 planted 0.5 s timer lag changes the decision; X5 resend once on reject)
new ExecStart argv:
    /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261208-j1p --run-s 86400 --usd-trade 15 --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject
preflight output (tail, on_stop WARN lines filtered):
```
{"events": 95, "per_series": {"wti-up-or-down-15m": 92, "nvda-daily-up-down": 1, "tsla-daily-up-down": 1, "rklb-daily-up-or-down": 1}}
{"preflight": "PASS", "tokens": 190, "tokens_with_book": 190, "events": 95, "per_series": {"wti-up-or-down-15m": 92, "nvda-daily-up-down": 1, "tsla-daily-up-down": 1, "rklb-daily-up-or-down": 1}}
RC=0
```
J1 gate: rc 0 J1 GATE PASS P279 pk-late-paper.service: J1 CPU idle 66.0% over 300 s (need >= 20.0), MemAvailable 2402 MB (need >= 2000), active units pk-late-paper.service = 1 (need 1) 2026-12-08T04:49:03Z (no model, j1_gate.py)
cell_stop.sh J1 pk-late-paper: rc 0 cell_stop: pk-late-paper on J1 rc=0 state=failed (ledger /mnt/HC_Volume_107257520/ops/cell-stops.tsv)
J1 clear: cleared: not-found inactive
started new 2026-12-08T05:00:41Z: systemd-run SR=0
+5 min: active 995124 0 (state PID NRestarts); Traceback/[ERROR] 0; settle.jsonl 1; balance/latency lines: ency=pUSD, is_reported=True, balances=[AccountBalance(total=500.000000 pUSD, locked=0.000000 pUSD, free=500.000000  | ency=pUSD, is_reported=True, balances=[AccountBalance(total=500.000000 pUSD, locked=0.000000 pUSD, free=500.000000  | EXEC: argv[]=/usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/t
ExecStart: EXEC: argv[]=/usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261208-j1p --run-s 86400 --usd-trade 15 --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject
J1 daily script BEFORE:
```
#!/bin/bash
# pk-late-paper daily restart on J1 (IT 2026-12-04, P249; reviewer IT-OPS-2026-12-04-0320Z section 5, 00:20 UTC per the 03:30Z addendum)
set -u
D=$(date -u +%Y%m%d); LOG=/opt/trading/logs/pkarbs/late/live-$D-j1
systemctl stop pk-late-paper 2>/dev/null; sleep 5; systemctl reset-failed pk-late-paper 2>/dev/null
mkdir -p "$LOG"
systemd-run -q --unit pk-late-paper -p MemoryMax=1500M -p Restart=no -p Nice=5 --working-directory=/opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir "$LOG" --run-s 86400 --usd-trade 15
echo "$(date -u +%FT%TZ) daily restart rc=$? logdir $LOG active=$(systemctl is-active pk-late-paper)" >> /opt/trading/logs/pkarbs/late/daily-restart.log
```
AFTER:
```
#!/bin/bash
# pk-late-paper daily restart on J1 (IT 2026-12-04, P249; reviewer IT-OPS-2026-12-04-0320Z section 5, 00:20 UTC per the 03:30Z addendum)
set -u
D=$(date -u +%Y%m%d); LOG=/opt/trading/logs/pkarbs/late/live-$D-j1
systemctl stop pk-late-paper 2>/dev/null; sleep 5; systemctl reset-failed pk-late-paper 2>/dev/null
mkdir -p "$LOG"
systemd-run -q --unit pk-late-paper -p MemoryMax=1500M -p Restart=no -p Nice=5 --working-directory=/opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper /usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/d87b8decd0/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir "$LOG" --run-s 86400 --usd-trade 15 --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject
echo "$(date -u +%FT%TZ) daily restart rc=$? logdir $LOG active=$(systemctl is-active pk-late-paper)" >> /opt/trading/logs/pkarbs/late/daily-restart.log
cp: warning: behavior of -n is non-portable and may change in future; use --update=none instead
```
P279 P261 J1 pk-late-paper STARTED: code d87b8decd0 + --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29 --resend-reject, logdir /opt/trading/logs/pkarbs/late/live-20261208-j1p, +5 min active 995124 0, settle.jsonl present; daily 00:20Z script updated (backup .bak-20261205) (no model, p261_parity.py)
