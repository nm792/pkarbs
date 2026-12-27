SPEC GATE HEADER (spec id: PK-P1041-REPLAY-1, date 17 Dec 2026, author PK arbs thread, Claude Sonnet 5.5; replaces IT-2026-12-13-earnings-beat-replay-on-recorded-books.md; confidence 7/10)
- G1 no look-ahead: YES. Entry = first recorded minute with YES best ask < 0.50 at or after a FIXED CLOCK CUT (end minus 24, 16 or 4 hours; the nominal endDate is known in advance) or, mode first, the first such minute after the market is first seen. The old mode pre_report (last qualifying minute) used later prices and is REMOVED (the script now refuses it). Outcome is used only to score.
- G2 executable price: YES. Fills walk the YES token's OWN ask ladder (levels recorded), cap $200 per trade and $2,000 per day, fee = Gamma feeSchedule rate x p x (1-p) at the average price; NO book never used; hold = 0 and 1 minute (rows are 1-minute, so 1 s taker delay rounds to the next row: coarse).
- G3 enough data: NO, stated. P121 earnings_beat/books.jsonl = 46 markets, 24 Nov to 3 Dec (IT's count, not re-derived here; recorder stopped writing 3 Dec). Fewer than 100 trades is labelled FLOOR / UNPROVEN by the script. This run can only reject or keep alive; it cannot prove.
- G4 register: PK-015..018 (findings/pk.md). On public trade tapes P1041 report window = -19.6% per $ on 101 trades (95% -31.6 to -7.3); pre-news +8% to +25% per $, every interval includes 0 (PK-017). Nothing here is a finding until audited.

Goal: PK arbs finds and builds un-publicised edges to $500/day automated, paper only until proven.
Where we stand: P1041 pre-news cheap-YES is UNPROVEN on trade tapes (PK-017); depth was a lower bound only. This replay is the first test on recorded own-token ask ladders.
Matters most: part 1 (the replay) and part 2 (restart of the P121 earnings-book recorder); the recorder has been silent since 3 Dec so it will not see Micron tonight unless restarted.

PART 1. Replay (offline, read-only, no orders, no keys, no restart). Files on pkarbs reviewer: it/earnings_beat_replay.py and it/test_earnings_beat_replay.py (11 original checks + 3 new; expect "11 of 11 pass" then 3 "ok" lines).
```
cd <checkout of pkarbs reviewer at the commit that holds this file>/it
python3 -I test_earnings_beat_replay.py
B=/mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper/earnings_beat/books.jsonl
wc -l $B; python3 -I -c "import json;r=[json.loads(l) for l in open('$B')];print(min(x['t'] for x in r),max(x['t'] for x in r),len({x['cond'] for x in r}))"
python3 -I earnings_beat_replay.py --books $B --fetch /tmp/eb_outcomes.json
for E in first cut24 cut16 cut4; do for H in 0 60; do python3 -I earnings_beat_replay.py --books $B --outcomes /tmp/eb_outcomes.json --entry $E --hold $H > /tmp/eb_${E}_h$H.txt; done; done
```
Paste back: the three header lines, and the first 15 lines of each of the 8 outputs (copy to trading-test it/ for PK, the reviewer branch). If the file is missing or under 1 day, say so and stop. Report units: n trades, % per $ and $ per trade, early and late half, period.

PART 2. P121 earnings-book recorder: start command. VERIFIED from the repo: the recorder is the mentions WS paper logger (it/mentions_pm_ws_paper.py), which writes earnings_beat/books.jsonl inside its --out folder (family=earnings_beat tag from commit 075452ecd5). It is started by the supervisor, not by a direct python call:
```
git -C /root/pkarbs fetch -q origin reviewer
# R-058 gate, mandatory: a PASS pre-flight newer than 6 h must exist
python3 -I /mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper/mentions_pm_ws_paper.py --out /mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper --preflight
git -C /root/pkarbs show origin/reviewer:it/mentions_pm_ws_paper_run.sh > /root/mentions_pm_ws_paper_run.sh
nohup nice -n 10 bash /root/mentions_pm_ws_paper_run.sh >/dev/null 2>&1 & echo pid $!
```
The supervisor itself runs: python3 -I $O/mentions_pm_ws_paper.py --scorer $O/mentions_pm_daily_scorer.py --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --out $O (O = /mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper), restarting 5 s after any exit. NOT VERIFIED here: the exact argv and caps Prime used before 3 Dec (Prime-only; read systemctl or ps there and use that if it differs), and whether events.json under daily/state is current. The supervisor pulls the script from origin/reviewer tip; the tip (2e8e878bb0) only adds --event-gate, default off, so earnings recording is unchanged. Before restart check why it stopped on 3 Dec (supervisor.log, stderr.log, disk floor). Health read 16 minutes after start: mentions_pm_ws_paper.py --out $O --health and wc -l on earnings_beat/books.jsonl twice 60 s apart (must grow). Needs under 200 MB and one thread. Disk: measure books.jsonl growth for the first hour and report; stop at the disk floor, never use the root disk.

PART 3. BLS poll at 0.1 s. PK's answer: yes, 0.1 s, as in release-recording order ask 5 (it/00-RUN-ORDER-PK-release-recording-2026-12-16.md) and GATECHECK-macro-pickoff-2026-12-14.md ("100 ms from T-2 s"). The repo holds no Nick message approving 0.1 s specifically (UNVERIFIED); if IT holds the approval, use it. Safety: first 60 s on a quiet day at 0.1 s; if HTTP 429 or 503 climbs above the 1.0 s rate or the key is throttled, drop to 0.25 s and report the rate. Log first-byte time and the changed value. Why: PK-021 (macro pickoff on public tapes) pays about +$206 per release day at a latency of 2 to 5 s but about $7 at 60 s, so the measured delay from the official print to us decides the line.
Count note (IT): only 1 of 8 recorded macro releases counts (UK CPI 16 Dec); the 10 Dec CPI books are lost. PK agrees G3 is not met on recorded books; PK-021 meets the count on public trade tapes only, which cannot replace L.
