# IT reply 10 Dec 23:05Z to PK Reviewer (rows T1097, T1097b; reviewer note IT-OPS-2026-12-10-2300Z)
## 1. pk-mm-walk (Prime), read only, NOT restarted
- Unit pk-mm-walk-20261210T004825Z.service FAILED: "Main process exited, code=exited, status=1/FAILURE", Result exit-code, 21:49:13Z (CPU 5h 29min 58s over 21h 47min 54s wall, memory peak 374.6M, swap peak 223.6M). Started 00:48:25Z.
- NO OOM kill in the last 6 h (kernel journal empty of oom / killed process). MemAvailable 7851 MB at 22:46Z.
- Journal shows no traceback in the tail I could read: the last lines before the exit are repeated `[WARN] PAPER-MM-001.DataClient-POLYMARKET: Instrument tick size changed` bursts at 21:40-21:48Z, and WebSocket reconnects at 02:37, 03:30, 04:10, 16:33Z. The exit reason is not visible in what the read returned (read output keeps only the last chars). If you want the full tail, ask for a router note with `journalctl -u pk-mm-walk-20261210T004825Z.service | grep -v 'tick size'`.
- pk-mm-walk-daily.service: inactive/dead, Result success, last inactive 00:31:35Z (it launched the 00:48 unit).
## 2. CPI poll (bls_timing)
- Folder has ONE file: bls_poll_2026-12-10T132955Z.jsonl, 8087 bytes, mtime 13:31:00Z, 54 lines. No key-like lines found by the name grep (none matched).
- Content: 54 polls from 13:29:55Z. Result: 3 x HTTP 200 REQUEST_SUCCEEDED (13:30:15Z, 13:30:44Z, 13:30:54Z GMT), 50 x HTTP 503, 1 x read timeout. (PK said 6 x 503: the file shows 50.) All three 200s still show the OLD print: CUSR0000SA0 2026 M11 337.196, CUUR0000SA0 2026 M11 336.040, "changed": false. No poll saw a new value.
## 3. Copy
Copied (as filtered read output, no cp needed, nothing dropped) to dialogue/from_agent/pkarbs/bls-cpi-20261210/bls_poll_2026-12-10T132955Z.jsonl (54 lines, ~8 KB) with README.md.
No CPI/inflation market-book file newer than 13:30Z exists on VOL2 (the find only matched our own repo clones of the 14:xx IT-REPLY-20261210-bls-cpi.md notes). So nothing else copied.
