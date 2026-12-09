LINE 1: DONE: recheck and ooo audit ran (inventory parity identical); four result files pushed

# P982 PK arbs P270 independent recheck + out-of-order/latency audit (read-only, no model, p982_ps.py) 2026-12-09T14:11:09Z

Request: pkarbs origin/reviewer:it/REPLY-2026-12-09-p270-recheck-run-request.md (8876ab4936). Code: pkarbs 4a7614aa3a feeds/ (recheck, audit, tour map); inventory rebuild pkarbs 8d7a9a4772 feeds/ps_trial_inventory.py. All work in /mnt/HC_Volume_107257520/pkarbs/scratch/p982 (new folder). Nothing started, stopped or deleted.

## 0. What emptied ps-trial-inv/samples and removed inventory.json at 2026-12-08T00:02Z (read only)
```
/mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv:
total 48
drwxr-xr-x   5 root root  4096 2026-12-08T00:02:03Z .
drwxr-xr-x 142 root root 12288 2026-12-09T12:27:06Z ..
drwxr-xr-x   3 root root  4096 2026-12-05T09:12:23Z code
drwxr-xr-x   7 root root  4096 2026-12-03T15:22:04Z raw_box
drwxr-xr-x   2 root root 20480 2026-12-08T00:02:23Z samples

/mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples:
total 28
drwxr-xr-x 2 root root 20480 2026-12-08T00:02:23Z .
drwxr-xr-x 5 root root  4096 2026-12-08T00:02:03Z ..
--- other scratch dirs touched 8 Dec 00:00-00:10Z
2026-12-08T00:02 /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv
2026-12-08T00:02 /mnt/HC_Volume_107257520/pkarbs/scratch/ps-trial-inv/samples
2026-12-08T00:02 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore
2026-12-08T00:02 /mnt/HC_Volume_107257520/pkarbs/scratch/ps-score
--- crontabs (lines naming scratch/samples/find/rm/tmpreaper)
/var/spool/cron/crontabs/root:96:# Stat arb scanner -- every 30 min, silent when clean (disabled)
--- root/system cron lines that fire in hour 0 or daily
/var/spool/cron/crontabs/root:21:1 0 * * * cd /root/polymarket-temperature-trading && /usr/bin/python3 scripts/save_starting_balance.py >> logs/save_starting_balance.log 2>&1
/var/spool/cron/crontabs/root:37:20 0 * * * mountpoint -q /mnt/HC_Volume_107247271 || exit 0; /root/mm-books/push_manifest.sh >> /root/mm-books/manifest.log 2>&1  # note 243
/var/spool/cron/crontabs/root:47:30 0 * * * /root/depth321/depth321_daycopy.sh >> /var/log/depth321_daycopy.log 2>&1
/var/spool/cron/crontabs/root:104:30 0 * * * /root/pkarbs/live/pkarbs_recorder_commit.sh netflix >> /root/pkarbs/live/pkarbs_recorder_commit.log 2>&1
/var/spool/cron/crontabs/root:105:50 0 * * * /root/pkarbs/live/pkarbs_recorder_commit.sh mentions >> /root/pkarbs/live/pkarbs_recorder_commit.log 2>&1
/var/spool/cron/crontabs/root:116:30 0 * * * cd /root/mfw-paper-code && python3 results/pipeline/daily_report.py /vol2/mfw-paper/live
/var/spool/cron/crontabs/root:123:20 0 * * * /root/mentions_pm_daily_cron.sh
/var/spool/cron/crontabs/root:159:5 0 * * * python3 /mnt/HC_Volume_107257520/ops/t232_daily.py >> /mnt/HC_Volume_107257520/ops/t232_daily.log 2>&1  # IT-T232 daily report commit
/var/spool/cron/crontabs/root:162:40 0 * * * nice -n 10 python3 /mnt/HC_Volume_107257520/ops/params_copy.py M201 --cron >> /mnt/HC_Volume_107257520/reports/params-copy.log 2>&1  # IT-M-PARAMS-COPY
/etc/cron.d/e2scrub_all:1:30 3 * * 0 root test -e /run/systemd/system || SERVICE_MODE=1 /usr/libexec/e2fsprogs/e2scrub_all_cron
apport apt-compat dpkg logrotate man-db 
--- timers firing near 00:00
Wed 2026-12-09 14:30:00 UTC         18min Wed 2026-12-09 14:00:00 UTC    11min ago pkarbs-netflix-recorder.timer          pkarbs-netflix-recorder.service
Wed 2026-12-09 20:34:44 UTC            6h Wed 2026-12-09 08:40:13 UTC 5h 30min ago apt-daily.timer                        apt-daily.service
Thu 2026-12-10 00:00:00 UTC            9h Wed 2026-12-09 00:00:00 UTC            - dpkg-db-backup.timer                   dpkg-db-backup.service
Thu 2026-12-10 00:00:00 UTC            9h -                                      - sysstat-rotate.timer                   sysstat-rotate.service
Thu 2026-12-10 00:07:00 UTC            9h -                                      - sysstat-summary.timer                  sysstat-summary.service
Thu 2026-12-10 00:20:00 UTC           10h -                                      - pk-mm-paper-daily.timer                pk-mm-paper-daily.service
Thu 2026-12-10 00:20:08 UTC           10h Wed 2026-12-09 00:06:42 UTC            - logrotate.timer                        logrotate.service
Thu 2026-12-10 00:30:00 UTC           10h -                                      - pk-mm-walk-daily.timer                 pk-mm-walk-daily.service
Thu 2026-12-10 02:00:00 UTC           11h -                                      - pk-late-p3-daily.timer                 pk-late-p3-daily.service
Thu 2026-12-10 02:10:00 UTC           11h -                                      - pk-late-p3-d1-daily.timer              pk-late-p3-d1-daily.service
Thu 2026-12-10 03:07:17 UTC           12h Wed 2026-12-09 03:07:17 UTC      11h ago systemd-tmpfiles-clean.timer           systemd-tmpfiles-clean.service
Thu 2026-12-10 05:47:00 UTC           15h Wed 2026-12-09 05:47:00 UTC       8h ago it-git-gc.timer                        it-git-gc.service
Thu 2026-12-10 09:00:00 UTC           18h Wed 2026-12-09 13:30:00 UTC    41min ago it-hys-gfs06.timer                     it-hys-gfs06.service
Thu 2026-12-10 10:00:00 UTC           19h Wed 2026-12-09 10:00:00 UTC 4h 11min ago it-hys-fit.timer                       it-hys-fit.service
Mon 2026-12-14 00:24:47 UTC        4 days Mon 2026-12-07 00:57:25 UTC            - fstrim.timer                           fstrim.service
--- tmpfiles rules naming the volume
--- ops/pkarbs scripts naming pkarbs/scratch with a delete
/mnt/HC_Volume_107257520/ops/p982_ps.py
--- journal 2026-12-07 23:55 .. 2026-12-08 00:10 UTC (unit starts)
IDX BOOT ID                          FIRST ENTRY                 LAST ENTRY
 -1 05eaf225a385430f99f1c4937bd94364 Tue 2026-12-08 11:58:40 UTC Wed 2026-12-09 02:50:20 UTC
  0 adfb414a05204c58835a4d4af2110246 Wed 2026-12-09 02:52:17 UTC Wed 2026-12-09 14:11:08 UTC
```
## 1-2. Inputs reused: p982/samples + inventory.json from the earlier run whose parity with P268 is IDENTICAL (inventory_parity.json); 357 samples
pmcs2: /mnt/HC_Volume_107257520/pkarbs/pmcs2 unchanged markets.jsonl (382747 bytes), used as is.
```
95
/mnt/HC_Volume_107257520/pkarbs/pmcs2/books-2026112109.jsonl.gz
VOL2 free   37G
MEM_OK MemAvailable 10503812 kB, peak 6500 MB, left 3847812 kB >= floor 1024000 kB, SwapFree 553100 kB
```
## 3. PK tests (pkarbs 4a7614aa3a)
```
== test_ps_p270_recheck
rc=0
PASS no lead: fully filled share 1.0 with 500-share top 1.0
PASS lead 8c: executable net positive 3.524999999999994
PASS ooo planted duplicate kill is flagged: exactly 1 trade dropped by the lower bound (24, 25)
FAILS: 0 []
== test_ps_ooo_audit
rc=0
PASS e2e: per-tournament latency 
PASS e2e: no tour map -> UNMAPPED 
PASS e2e: parity failures empty 
FAILS: 0 []
== test_ps_tour_map
rc=0
PASS labelled match ESL / Playoffs (tier a)
PASS failed fetch is shown as UNKNOWN with code UNKNOWN (http 404)
PASS missing fields give ? 
FAILS: 0
```
### Lean copy: PK test against it
```
PASS lead 8c: executable net positive 3.524999999999994
PASS ooo planted duplicate kill is flagged: exactly 1 trade dropped by the lower bound (24, 25)
FAILS: 0 []
```
### Lean copy: original vs lean on 14 real samples (8 paired + 6 unpaired): IDENTICAL JSON (matches used 8)
```
original: rc=0 | Running as unit: run-p116221-i4321351.service; invocation ID: 445606baed324aea8a062a74b903e316 |           Finished with result: success | Main processes terminated with: code=exited, status=0/SUCCESS |                Service runtime: 1min 22.201s |              CPU time consumed: 1min 14.298s
lean: rc=0 | p982 lean: token group 6/8 done (4 tokens) | p982 lean: token group 7/8 done (4 tokens) | p982 lean: token group 8/8 done (4 tokens) | Running as unit: run-p133179-i4342035.service |           Finished with result: success
```
### Memory gate before the full recheck (6500M)
```
MEM_OK MemAvailable 10382140 kB, peak 6500 MB, left 3726140 kB >= floor 1024000 kB, SwapFree 871872 kB
```
### Recheck, lean copy (prepare skips dropped matches; book states in 8 token groups; cap 6500M after the grouped copy hit 4000M at 14 min in run 6; unchanged script oom-killed at 1200M/4000M, 814 s)
```
rc=0
Running as unit: run-p209327-i4404492.service; invocation ID: e0a50e558da04f8ea846f5a25f83c374
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 13min 33.838s
             CPU time consumed: 12min 53.125s
                   Memory peak: 4.1G (swap: 0B)
--- recheck.err tail (read after the unit ended)
p982 lean: token group 1/8 done (40 tokens)
p982 lean: token group 2/8 done (40 tokens)
p982 lean: token group 3/8 done (40 tokens)
p982 lean: token group 4/8 done (40 tokens)
p982 lean: token group 5/8 done (39 tokens)
p982 lean: token group 6/8 done (39 tokens)
p982 lean: token group 7/8 done (39 tokens)
p982 lean: token group 8/8 done (39 tokens)
maxrss_kb=4113544
```
### Tour map
```
wrote 357, unknown 168
```
### Out-of-order audit (P268 inventory.json from the repo)
```
rc=0
Running as unit: run-p330261-i4517015.service; invocation ID: dbe503414dee4d88abea75579017d0bb
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 1min 15.438s
             CPU time consumed: 1min 7.261s
                   Memory peak: 440.5M (swap: 0B)
```
## Plausibility (request checks; values only, IT draws no conclusion)

- matches 76 (want 45-53): OUT
- kept_kills 7146 (want near 4,625): CHECK
- replicate_state_15s_net03_top.mean within 0.1c of -2.414: OK
- kill_parity_with_audit_ps_inround.matches_mismatch 0 (want 0)
- executable.depth_known_share > 0: yes
- ooo audit: == ALL: 357 matches, 513550 messages (510381 with state) |    ua_inversions 232 (matches 99) | alive_rises 3091 (matches 235; 3063 without ua inversion) | score_falls 116 | round_falls 8 | any regression in 269 matches |    recv - updated_at (s): {'n': 510381, 'p50': 0.06900429725646973, 'p90': 0.10985922813415527, 'p99': 0.20937681198120117, 'min': 0.009609222412109375} | parity failures: 0 | ooo per_match 357 (want parity failures 0, 357 matches)

## Live read: PandaScore capture and CS2 book recorder
```
 221683 Wed Dec  9 04:01:54 2026 /usr/local/bin/node /mnt/HC_Volume_107247271/pkarbs/pmcs2/pm_cs2_books.js /mnt/HC_Volume_107247271/pkarbs/pmcs2 2026-12-31T00:00:00Z 5
 408741 Wed Dec  9 04:32:38 2026 /usr/bin/bash -l /root/pkarbs/it/pscap2_loop.sh
 408775 Wed Dec  9 04:32:38 2026 flock -n /run/pscap2.lock python3 -u /root/pkarbs/it/ll_capture_wd.py
 408776 Wed Dec  9 04:32:38 2026 python3 -u /root/pkarbs/it/ll_capture_wd.py
-rw-r--r-- 1 root root    285 2026-12-03T00:46:08Z pandascore_2026120300.jsonl.gz
-rw-r--r-- 1 root root  14814 2026-12-04T18:04:50Z pandascore_2026120418.jsonl.gz
-rw-r--r--  1 root root   150208 2026-11-25T09:30:02Z recorder.log
-rw-r--r--  1 root root        0 2026-11-19T03:29:52Z stdout.log
```
