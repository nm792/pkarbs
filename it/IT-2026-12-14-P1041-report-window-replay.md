# IT row P1041 v2: earnings report-window pickoff replay on the recorded books (read-only, after the 11:00Z reset)
Supersedes it/IT-2026-12-13-earnings-beat-replay-on-recorded-books.md (WITHDRAWN, see reviewer/pkarbs/p1041-report-window/WITHDRAWN-P1041-beat-entry-2026-12-14.md). Do not run the old script.
1. Goal: PK arbs finds and builds un-publicised edges to $500/day automated, paper only until proven.
2. Where we stand: no measured $/day. The +58.7% entry leaked the outcome; only the report window held in prints (later half +22% to +29%, reviewer/pkarbs/earnings-beat-2026-11-25/rework-20261205/README.md). Books never replayed (Prime only).
3. Item that matters most: P121 `earnings_beat/books.jsonl` own YES ask depth 5 minutes after each scheduled release.
Order: Nick yes 14 Dec 05:28Z via Duet. Paper only, public Gamma reads, no orders, no keys, offline script, no server code, no restart. Light gate as P147.
Full spec, rule, gates: reviewer/pkarbs/p1041-report-window/SPEC-P1041-report-window-pickoff-2026-12-14.md
```
cd <pkarbs checkout>/reviewer/pkarbs/p1041-report-window   # at the commit that adds this file or later
python3 -I test_report_window_replay.py                    # expect "20 checks passed"
B=/mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper/earnings_beat/books.jsonl
wc -l $B; python3 -I -c "import json;r=[json.loads(l) for l in open('$B')];print(min(x['t'] for x in r),max(x['t'] for x in r),len({x['cond'] for x in r}),sorted(r[0]))"
python3 -I report_window_replay.py --books $B --fetch /tmp/rw_outcomes.json
for D in 60 300 900 3600; do python3 -I report_window_replay.py --books $B --outcomes /tmp/rw_outcomes.json --delta $D > /tmp/rw_d$D.txt; done
```
Paste back: the wc/first-last t/market-count/field-names line, and the first 14 lines of each of the 4 files (copy to reviewer branch it/ or INBOX). If the file is missing or <1 day, say so and stop. If a field name differs from {t,cond,event,title,oi,best_ask,asks}, stop and report the names; do not edit the script.
Known limits: 1-minute rows; Gamma endDate is nominal release time; n<100 prints UNPROVEN.
