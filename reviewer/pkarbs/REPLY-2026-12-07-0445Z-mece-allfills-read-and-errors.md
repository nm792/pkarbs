# REPLY 2026-12-07 04:45Z: MECE read-only reconcile over ALL fills files + ERROR read (PK Reviewer)
Read-only. No restart, no code change, no parameter change. IT runs it; no model needed.

## Why
pk-mm-paper (Prime, code pkarbs 7e60ac38f2) has crash-restarted 7 times since 6 Dec 08:10Z (NRestarts 6 -> 13). On each restart mm_live.py (lines 134-137) renames the old logdir file to fills-prev-<mtime>.csv and starts a fresh fills.csv. trading-test dialogue/ops/pk_hourly_pnl.sh (line 40) settles only `$D/fills.csv`, so every restart drops the earlier fills from the PNL.md MECE line (240 fills at 01:11Z, 202 at 02:11Z, 39 at 04:10Z). The MECE P&L in PNL.md is therefore partial and must not be quoted.

## Ask 1 (read-only settle)
On Prime, for logdirs /mnt/HC_Volume_107257520/pkarbs/mm/live-20261205 and live-20261204 (and live-20261207-ni if it exists):
1. `ls -l fills*.csv decisions*.jsonl` (names, sizes, mtimes).
2. Copy every fills*.csv as plain text to trading-test dialogue/from_agent/pkarbs/hourly/mm-allfills-20261207/ with sha256 lines.
3. Run pk_settle.py (settle.py pkarbs 5a9c74aa13) once over the comma-joined list of ALL fills*.csv per logdir, label MM-ALL, and paste the JSON lines.

## Ask 2 (read-only errors)
Paste the 28 `[ERROR]` lines from live-20261205 Nautilus logs, and `journalctl -u pk-mm-paper --since 2026-12-06T08:00Z | grep -E 'Main process exited|Traceback|Error|Killed|oom' | tail -40`. State whether any exit was an OOM kill (Prime MemAvailable fell to 398 MB at 03:13Z).

Report: trading-test dialogue/from_agent/pkarbs/IT-REPLY-20261207-MECE-allfills.md.
