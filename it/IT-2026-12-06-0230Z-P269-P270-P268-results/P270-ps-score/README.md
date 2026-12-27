LINE 1: DONE: scorer ran on the whole-trial samples; result.txt/result.json pushed (gate decides whether real numbers print)

# P270 PandaScore kills vs pmcs2 own books, whole trial (read-only, no model, p268_pk.py psscore) 2026-12-05T13:52:25Z

Code: pkarbs bff7690a15 feeds/ (git archive into /mnt/HC_Volume_107257520/pkarbs/scratch/ps-score/code). Samples: /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples (P268). Books: /mnt/HC_Volume_107257520/pkarbs/pmcs2. Nothing started, stopped or deleted.

## Test (PK scorer as is; then the same test against the streamed copy)
```
PASS state = last row at/before t 
PASS hour filter skips a books file far outside the window 
ALL PASS
---
PASS state = last row at/before t 
PASS hour filter skips a books file far outside the window 
ALL PASS
```
## Inputs
```
357
59M	/mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples
books-2026112109.jsonl.gz
books-2026112110.jsonl.gz
books-2026112111.jsonl.gz
100
```
## Scorer run
```
rc=0
ps_score_stream: {'book_lines': 16277568, 'tokens': 200, 'rows_kept': 6213767, 'candidate_tokens': 330}
maxrss_kb=394324
-rw-r--r-- 1 root root 5433 Dec  5 14:08 result.json
-rw-r--r-- 1 root root 5434 Dec  5 14:08 result.txt
Running as unit: run-p38910-i184566532.service; invocation ID: b63f819a68d548509deb600a0f93e5d4
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 15min 41.174s
             CPU time consumed: 9min 9.562s
                   Memory peak: 469.9M (swap: 0B)
```
## Live read: PandaScore capture and CS2 book recorder (processes, newest files)
```
1450859 Thu Dec  3 01:01:50 2026 flock -n /run/pscap2.lock python3 -u /root/pkarbs/it/ll_capture_wd.py
1450860 Thu Dec  3 01:01:50 2026 python3 -u /root/pkarbs/it/ll_capture_wd.py
1462279 Thu Nov 26 02:26:23 2026 bash -c while true; do echo "start $(date -u +%FT%TZ)"; PS_FLOOR_GB=3 flock -n /run/pscap2.lock python3 -u /root/pkarbs/it/ll_capture_wd.py; echo "exit $? $(date -u +%FT%TZ)"; sleep 20; d
-rw-r--r-- 1 root root 480346 2026-12-02T05:55:48Z pandascore_2026120205.jsonl.gz
-rw-r--r-- 1 root root    285 2026-12-03T00:46:08Z pandascore_2026120300.jsonl.gz
-rw-r--r-- 1 root root  14814 2026-12-04T18:04:50Z pandascore_2026120418.jsonl.gz
-rw-r--r--  1 root root   382747 2026-11-25T08:32:16Z markets.jsonl
-rw-r--r--  1 root root   150208 2026-11-25T09:30:02Z recorder.log
-rw-r--r--  1 root root        0 2026-11-19T03:29:52Z stdout.log
```
