LINE 1: P279 MECE RESTART DONE 2026-12-07T11:01:00Z: pk-mm-paper on d87b8decd0 --no-inplay since 2026-12-07T10:45:51Z, logdir /mnt/HC_Volume_107257520/pkarbs/mm/live-20261207-ni; ActiveState=active MainPID=867089 NRestarts=0 RSS_KB 320800 ERRORS 0 INPLAY_NOBUY 7 DECISIONS 7 FILLS 0; daily script updated

# P279 MECE --no-inplay restart (no model, p275_mece.py restart) 2026-12-07T10:42:49Z

Approval: decide record cmsg_013Uyk4Z71q532SC6wKjVkyhFfq6rkqqr6QkYVCxstEXMT 2026-12-07T00:47:59Z (reviewer IT-OPS-2026-12-07-0100Z).

## old argv
```
/root/nautilus/venv/bin/python
/mnt/HC_Volume_107257520/pkarbs-wt/7e60ac38f2/reviewer/pkarbs/mentions-mece-paper/mm_live.py
--state
/mnt/HC_Volume_107257520/pkarbs/mentions/daily/state
--logdir
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261205
--run-s
86400
--fair-mode
time_left
--no-mentions
```
## new argv
```
/root/nautilus/venv/bin/python
/mnt/HC_Volume_107257520/pkarbs-wt/d87b8decd0/reviewer/pkarbs/mentions-mece-paper/mm_live.py
--state
/mnt/HC_Volume_107257520/pkarbs/mentions/daily/state
--logdir
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261207-ni
--run-s
86400
--fair-mode
time_left
--no-mentions
--no-inplay
--wallet-pusd
500
--hold-ms
150
--net-ms
29
--settle
```
- test_mm_core.py: PASS (13 checks)
- test_mm_flatten.py: PASS (3 checks; flatten leftovers, Nautilus fills)
- test_mm_inplay.py: PASS (4 checks; in-play guard, Nautilus fills)
- test_mm_nautilus.py: PASS (7 checks; Nautilus fills)
- test_mm_timeleft.py: test_mm_timeleft: 9 checks PASS
- test_mm_walk.py: PASS (9 checks; D2 walk rule)
- test_mm_walk_nautilus.py: PASS (2 checks; D2 walk, Nautilus fills)
## pre-flight 60 s into /mnt/HC_Volume_107257520/pkarbs/scratch/p275-preflight-104303 (rc 0)
```
{"mentions_events": 0, "mentions_markets": 0, "mece_sets": 80, "mece_legs": 364}
{"preflight": "PASS", "tokens": 728, "tokens_with_book": 728, "mentions_events": 0, "mece_sets": 80}
Running as unit: run-p862041-i193773318.service; invocation ID: b0cf6de500964b129f2d16b579fd294d
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 1min 17.070s
             CPU time consumed: 32.655s
                   Memory peak: 369.6M (swap: 0B)
```
preflight.json {'preflight': 'PASS', 'tokens': 728, 'tokens_with_book': 728, 'mentions_events': 0, 'mece_sets': 80}; tokens_with_book 100%; universe mece sets ('80', '58') (sets, with start)
stop (cell_stop.sh) rc 0 state failed at 2026-12-07T10:45:51Z; start 2026-12-07T10:45:51Z: Running as unit: pk-mm-paper.service; invocation ID: c9df32348c5646c7ad5f55134799a450
+2 min: ActiveState=active MainPID=867089 NRestarts=0
daily timer script /mnt/HC_Volume_107257520/ops/pk-paper-daily-restart.sh: code -> d87b8decd0, --no-inplay added to the mm command lines (1 lines); backup .bak-p275
## +15 min health
```
ActiveState=active MainPID=867089 NRestarts=0 RSS_KB 320800
ERRORS 0
INPLAY_NOBUY 7
DECISIONS 7
FILLS 0
```
