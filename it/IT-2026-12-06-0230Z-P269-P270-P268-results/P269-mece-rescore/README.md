LINE 1: DONE: 9/9 logdirs re-scored for variants A/B, 0 with variant C (books); files pushed

# P269 P-MECE-RESCORE pre-game vs in-play (read-only, no model, p268_pk.py mece) 2026-12-05T10:03:30Z

Code: pkarbs f38c5e87d3 reviewer/pkarbs/paper-score (git archive into /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/code). Nothing started, stopped or deleted.

## Test
```
PASS (17 checks)
```
## MECE logdirs (fills.csv present)
```
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261129
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261201
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261201b
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261202
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261202-tl
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261203-nm
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261203-nm2
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261204
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261205
```
### live-20261129
fills: 1 file(s); decisions: 1; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 12983 Dec  5 10:03 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261129-AB.txt
Running as unit: run-p3510540-i183836051.service; invocation ID: ff602f6cecb94bf49f5c266e6a37ccd8
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 5.915s
             CPU time consumed: 377ms
                   Memory peak: 16.2M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3511111-i183839317.service; invocation ID: 53a79a79619740f8b389d31e70b99937
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 29.252s
             CPU time consumed: 10.061s
                   Memory peak: 1.8G (swap: 0B)
```
### live-20261201
fills: 1 file(s); decisions: 1; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 1939 Dec  5 10:04 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261201-AB.txt
Running as unit: run-p3514358-i183841640.service; invocation ID: 2828f4c7e0764b789f92eef4679ba162
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 1.059s
             CPU time consumed: 168ms
                   Memory peak: 19.3M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3514649-i183849679.service; invocation ID: 8cbe3bc1eb9c41ba940044328afd438f
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 26.385s
             CPU time consumed: 10.680s
                   Memory peak: 1.9G (swap: 0B)
```
### live-20261201b
fills: 1 file(s); decisions: 1; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 1464 Dec  5 10:04 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261201b-AB.txt
Running as unit: run-p3522297-i183851914.service; invocation ID: 1e2096c2e7f24adfbd1c9bc565a3aa2e
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 2.154s
             CPU time consumed: 216ms
                   Memory peak: 23.3M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3522725-i183852017.service; invocation ID: ab58d224a8284641a9dbed52a7a20550
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 22.060s
             CPU time consumed: 10.041s
                   Memory peak: 1.9G (swap: 0B)
```
### live-20261202
fills: 1 file(s); decisions: 1; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 1945 Dec  5 10:05 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261202-AB.txt
Running as unit: run-p3527672-i183861883.service; invocation ID: 28d24915b5a2404fbda19efc60d11f43
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 2.992s
             CPU time consumed: 264ms
                   Memory peak: 17.3M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3528176-i183865542.service; invocation ID: c591491d66394d4ba9048f00e3f2acb1
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 32.131s
             CPU time consumed: 10.836s
                   Memory peak: 1.9G (swap: 0B)
```
### live-20261202-tl
fills: 1 file(s); decisions: 2; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 920 Dec  5 10:05 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261202-tl-AB.txt
Running as unit: run-p3530508-i183862884.service; invocation ID: dc4370509da545e48c4a4d811c050888
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 750ms
             CPU time consumed: 132ms
                   Memory peak: 21.6M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3530542-i183866158.service; invocation ID: 9ee10bd2e4374b1b95ddfb03c364ecd2
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 30.635s
             CPU time consumed: 10.206s
                   Memory peak: 1.8G (swap: 0B)
```
### live-20261203-nm
fills: 1 file(s); decisions: 1; universe: no; books: no (variant C not possible)
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 920 Dec  5 10:06 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261203-nm-AB.txt
Running as unit: run-p3534203-i183867338.service; invocation ID: d9c4b3fc24804b91a71665c9da310da0
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 558ms
             CPU time consumed: 136ms
                   Memory peak: 21.6M (swap: 0B)
```
### live-20261203-nm2
fills: 1 file(s); decisions: 1; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 920 Dec  5 10:06 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261203-nm2-AB.txt
Running as unit: run-p3534514-i183864196.service
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 117ms
             CPU time consumed: 95ms
                   Memory peak: 13.5M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3534590-i183843112.service; invocation ID: b9ea4ebd0ff14205aec73d3045b535d5
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 25.145s
             CPU time consumed: 11.516s
                   Memory peak: 2G (swap: 0B)
```
### live-20261204
fills: 2 file(s); decisions: 2; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 9697 Dec  5 10:06 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261204-AB.txt
Running as unit: run-p3536915-i183865024.service; invocation ID: 8240358c6db54827b3534150cb20e0ff
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 6.227s
             CPU time consumed: 359ms
                   Memory peak: 22.6M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3536940-i183870403.service; invocation ID: 2125372858ec44d6814e745043bca602
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 17.842s
             CPU time consumed: 10.094s
                   Memory peak: 2G (swap: 0B)
```
### live-20261205
fills: 2 file(s); decisions: 2; universe: yes; books: yes
pass AB (--books none, 1500M):
```
rc=0
-rw-r--r-- 1 root root 2797 Dec  5 10:07 /mnt/HC_Volume_107257520/pkarbs/scratch/mece-rescore/mece_rescore_out-live-20261205-AB.txt
Running as unit: run-p3536968-i183867904.service; invocation ID: 6e0e6eae1f024a2f87c3f9c5fb7d33c1
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 2.053s
             CPU time consumed: 223ms
                   Memory peak: 22.7M (swap: 0B)
```
pass ABC (--books given, 3000M):
```
Running as unit: run-p3537004-i183867907.service; invocation ID: 364569fd35dd4c38ba87da61791a6843
          Finished with result: oom-kill
Main processes terminated with: code=killed, status=15/TERM
               Service runtime: 35.796s
             CPU time consumed: 10.165s
                   Memory peak: 1.9G (swap: 0B)
```
