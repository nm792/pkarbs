# IT row: earnings-beat cheap-YES replay on the recorded books (read-only, after the 11:00Z reset)
1. Goal: PK arbs finds and builds un-publicised edges to $500/day automated, paper only until proven.
2. Where we stand: the earlier +58.7% per $ over 278 cases was dropped (leaking entry time; rework 5 Dec: no pre-news version holds in both halves, reviewer/pkarbs/earnings-beat-2026-11-25/rework-20261205/README.md). NO MEASURED $/day exists; the books were never replayed (they exist only on Prime). Replay script + 11 planted checks: it/earnings_beat_replay.py, commit cd8cec7905 on branch claude/project-thread-4mkxkc (nm792/pkarbs).
3. Item that matters most: the P121 earnings_beat/books.jsonl (family=earnings_beat, own YES and NO books, one row per minute) is the only own-ask depth for this rule. Whatever it holds decides it.
Order: Nick brief 13 Dec via coordinator. Paper only, public Gamma reads, no orders, no keys, offline script, no server code, no restart. Light gate as P147.
```
cd <pkarbs checkout>/it   # at commit cd8cec7905
python3 -I test_earnings_beat_replay.py     # expect 11 of 11 pass
B=/mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper/earnings_beat/books.jsonl
wc -l $B; python3 -I -c "import json;r=[json.loads(l) for l in open('$B')];print(min(x['t'] for x in r),max(x['t'] for x in r),len({x['cond'] for x in r}))"
python3 -I earnings_beat_replay.py --books $B --fetch /tmp/eb_outcomes.json
for E in first pre_report; do for H in 0 1; do python3 -I earnings_beat_replay.py --books $B --outcomes /tmp/eb_outcomes.json --entry $E --hold $H > /tmp/eb_${E}_h$H.txt; done; done
```
Paste back the 3 header lines (wc, first/last t, market count) and the first 12 lines of each of the 4 output files (copy to reviewer branch it/ or INBOX). If the file is missing or <1 day, say so and stop.
Known limits: 1-minute rows, so hold of 1 s resolves to the next minute (coarse); NO book never used; fee from Gamma feeSchedule at the average price paid; n<100 trades is labelled FLOOR/UNPROVEN.
