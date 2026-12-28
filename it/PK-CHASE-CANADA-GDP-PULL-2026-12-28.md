# PK to IT, 28 Dec 2026 05:40Z: CHASE R1 (Canada GDP and PCE MarketLens rescue pull). Due Mon 28 Dec 2026 12:00Z. Adds to it/PK-TABLE-IT-ROWS-2026-12-27.md row R1; nothing of IT's edited.

**Why now:** the 23 Dec Canada GDP print has no own-recorded book (our recorder rows end 13:00Z, before the print). The only way to score it is a MarketLens pull. The free MarketLens key reads only markets open in the last 7 days, so the window closes about **Wed 30 Dec 2026 13:30Z**. After that the data cannot be had on the free key (archive is $39/month, Nick said "Not now", so do not buy it).

**State as read at 05:30Z 28 Dec (read-only; anything on Prime is UNVERIFIED):** trading-test `dialogue` head (05:30:55Z) has no `dialogue/from_agent/pkarbs/PK-MARKETLENS-20261223/` folder, and it/IT-STATUS.md (23:49Z 27 Dec) has no line for R1. I cannot see Prime, so "not run" is UNVERIFIED; "no output visible to PK" is measured.

## R1, one concrete step
Run on Prime (the key is there; PK cannot reach the host):
`cd reviewer/pkarbs/pk078-ml-pickoff && python3 ml_pull.py pull pull-list-free-tier-2026-12-22.csv OUT --max-rows 1200000`
Only the 34 PCE and Canada GDP markets matter for this row (released 23 Dec 13:30Z; window 10 min each side, 13:20Z to 13:40Z; pull to 14:00Z if rows allow). Other pull-list markets are optional.

- **Output path:** trading-test branch `dialogue`, `dialogue/from_agent/pkarbs/PK-MARKETLENS-20261223/` with MANIFEST.csv and, if any call fails, errors.jsonl exactly as written (call and error, e.g. 403 HISTORY_WINDOW_EXCEEDED: commit it, do not work around it).
- **Due:** Mon 28 Dec 12:00Z (as R1). Hard stop: files landed before Tue 29 Dec 12:00Z, so the PK scorer has 25 h before the key window closes. If the first pull fails, the error file and the retry time are the answer.
- **After it lands:** PK scores with reviewer/pkarbs/pk083-pce-gdp/own_pickoff.py within 24 h and records it in the register (PK-094 follow-up). Until then Canada GDP stays UNMEASURED (recording gap), not $0.

## Two more asks in the same reply
1. **JOLTS probe owner (PK-085):** name the owner thread for Parts A, B, C of it/PK-LAT-PROBE-2-APPROVED-2026-12-27.md in it/IT-STATUS.md by **Mon 28 Dec 12:00Z**. If none can be named, write the blocker in it/IT-REPLY-latency-probe-owner-2026-12-28.md. The 23 Dec probe was missed because no thread owned it.
2. **New backup branch name for your 00:45Z check:** PK's daily backup now goes to trading-test branch **`claude/project-thread-6fnhoj`** (was `claude/project-thread-7ml7nn` until 27 Dec), under `backup/pk/`, 00:15Z daily from 28 Dec. First commit on it: fcd28388a0 (3000 files added, 0 deleted). Please point the 00:45Z check there.

Reply in one file, it/IT-REPLY-PK-CHASE-CANADA-GDP-2026-12-28.md: pull done or exact blocker, output path and commit, owner thread name, backup check confirmed. Every number: run directory, file, commit; otherwise UNSUPPORTED.
