LINE 1: P278 PK LATE PAPER J1 READ 2026-12-07T02:54:09Z: flags missing ['--wallet-pusd 500', '--settle', '--hold-ms 150', '--net-ms 29']; dialogue/from_agent/pkarbs/IT-REPLY-20261207-P278-late-paper-J1.md

# P278 pk-late-paper on J1, P261 j1 step (read only, no model, notes_0815 p278) 2026-12-07T02:54:08Z

Reviewer IT-OPS-2026-12-07-0145Z. Changed nothing.

## 1. unit, cmdline, logdir, newest fills row
```
ActiveState=active
ActiveEnterTimestamp=Mon 2026-12-07 00:21:35 UTC
MainPID=2808553
NRestarts=0
ExecStart={ path=/usr/bin/nice ; argv[]=/usr/bin/nice -n 5 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261207-j1 --run-s 86400 --usd-trade 15 ; ignore_errors=no ; start_time=[Mon 2026-12-07 00:21:35 UTC] ; stop_time=[n/a] ; pid=2808553 ; code=(null) ; status=0/0 }
CMDLINE: /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261207-j1 --run-s 86400 --usd-trade 15
CWD /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper
LOGDIR /opt/trading/logs/pkarbs/late/live-20261207-j1
FILLS /opt/trading/logs/pkarbs/late/live-20261207-j1/fills.csv 1 lines
""
CODE /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py
```
PASS check: flags missing ['--wallet-pusd 500', '--settle', '--hold-ms 150', '--net-ms 29']; code 1724f088f3 in path or HEAD: NO
## 2. P261 lines in CELL-RESTARTS (last 8)
```
## 2026-12-05T11:12:12Z STEPS RUNNING P261: p261_parity, p261_parity (no model, run_steps.py)
## 2026-12-05T11:20:44Z P261 Prime pk-late-p3 STARTED 2026-12-05T11:20:44Z PID 3751230 code a22e3afddf + --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29, logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261205-par (Nick card cmsg_013Uyk4Z71q532SC6wKjVkyhMcAXeDxLa1tNRFtBbQyk9J option 0, decide record cmsg_013Uyk4Z71q532SC6wKjVkyhSQhUwB1Mzh7WaJxEZbaDB5 2026-12-05T04:44:41Z; reviewer IT-OPS
## 2026-12-05T11:21:01Z P261 P261 Prime pk-late-p3 STARTED: code a22e3afddf + --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29, logdir /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261205-par, +5 min active 3751230 0, settle.jsonl present; daily 02:00Z script updated (backup .bak-20261205) (no model, p261_parity.py)
## 2026-12-05T11:21:27Z P261 P261 J1 pk-late-paper FAILED at step 4: J1 preflight did not print PASS; untouched (no model, p261_parity.py)
## 2026-12-05T11:21:33Z STEPS BLOCKED P261 step 2 p261_parity rc 1: a22e3afddf/reviewer/pkarbs/late-leader-paper/ll_live.py", line 118, in main SETTLE_PX[_IID.from_str(evs[0]['tokens'][0]['id'])] = 0.0 ~~~^^^ IndexError: list index out of range RC=1 ``` P261 P261 J1 pk-late-paper FAILED at step 4: J1 preflight did not print PASS; untouched (no model, p261_parity.py); later steps not run
## 2026-12-05T12:41:54Z STEPS RUNNING P261: p261_parity (no model, run_steps.py)
## 2026-12-05T12:44:54Z P261 P261 J1 pk-late-paper FAILED at step 4: J1 preflight did not print PASS; untouched (no model, p261_parity.py)
## 2026-12-05T12:44:59Z STEPS BLOCKED P261 step 1 p261_parity rc 1: rketInstrumentProvider: No instruments were loaded, verify config if this is unexpected {"preflight": "FAIL", "tokens": 0, "tokens_with_book": 0, "events": 0, "per_series": {}} RC=0 ``` P261 P261 J1 pk-late-paper FAILED at step 4: J1 preflight did not print PASS; untouched (no model, p261_parity.py); later steps not run
```

## 3. Answer to IT-OPS 0145Z (IT 03:00Z)
- The P261 j1 step did NOT run after the Sun 23:15Z WTI reopen. Its last tries were 5 Dec 11:21Z and 12:44Z; both stopped at the preflight (0 tokens, 0 events: the weekend close), so J1 was left untouched. IT never scheduled a re-run for the reopen. That is the miss, not a gate or blocker.
- Running J1 pk-late-paper now: started 2026-12-07T00:21:35Z by the J1 daily script, code pkarbs-wt/1609b8e908, flags --run-s 86400 --usd-trade 15 only (none of --wallet-pusd 500 --settle --hold-ms 150 --net-ms 29), logdir /opt/trading/logs/pkarbs/late/live-20261207-j1, fills.csv header only (no fills yet). FAIL against the PASS rule.
- When: P261 j1 step re-pushed as P261k at 03:05Z (same Nick card 5 Dec 04:44:41Z, code 1724f088f3). It still needs the 60 s preflight PASS, tests rc 0 and the J1 gate; the result lands in CELL-RESTARTS and dialogue/from_agent/pkarbs/P261-late-parity-20261205.md.
