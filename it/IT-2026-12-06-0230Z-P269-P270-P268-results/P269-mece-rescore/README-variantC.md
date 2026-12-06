LINE 1: DONE: variant C (with A/B) for 8/8 logdirs with books; files mece_rescore_out-<logdir>-ABC.txt

# P269 P-MECE-RESCORE variant C, streamed books (read-only, no model, p268_pk.py mecec) 2026-12-05T12:12:19Z

Code: pkarbs f38c5e87d3 reviewer/pkarbs/paper-score unchanged; wrapper dialogue/ops/mece_c_stream.py replaces load_books with a streamed, exact
reduction (per asset, only the latest book row before each decision time that depth_at reads). Nothing started, stopped or deleted.

## Tests (PK test as is; wrapper selftest full vs streamed; PK test with books through the streamed path)
```
PASS (17 checks)
SELFTEST PASS: 3600 depth_at calls, 0 differ; full rows 4000, kept 724
mece_c_stream: {'queries': 9, 'dead_zones': [], 'book_lines': 9, 'kept_rows': 9, 'assets': 6, 'fires_in_dead_zone': 0}
PASS (17 checks)
```
## MECE logdirs with fills.csv and books
```
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261129
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261201
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261201b
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261202
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261202-tl
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261203-nm2
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261204
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261205
```
### live-20261129 (books 2521960787 bytes gz, 317 s)
```
rc=0
mece_c_stream: {'fires_past_universe': 6, 'universe_len': 80, 'queries': 134, 'dead_zones': [], 'book_lines': 62443405, 'kept_rows': 93, 'assets': 47, 'fires_in_dead_zone': 0}
maxrss_kb=31244
Running as unit: run-p3925521-i184253619.service; invocation ID: d505fb5941184f89a808d5d3b6a1de65
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 5min 17.235s
             CPU time consumed: 3min 32.990s
                   Memory peak: 600.4M (swap: 0B)
```
### live-20261201 (books 1252055734 bytes gz, 125 s)
```
rc=0
mece_c_stream: {'queries': 12, 'dead_zones': [], 'book_lines': 24758546, 'kept_rows': 5, 'assets': 3, 'fires_in_dead_zone': 0}
maxrss_kb=30692
Running as unit: run-p3937352-i184268802.service; invocation ID: a2e38e8b00cb4f74b4f6ca5c697e55be
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 2min 5.161s
             CPU time consumed: 1min 17.759s
                   Memory peak: 359.8M (swap: 0B)
```
### live-20261201b (books 2599305106 bytes gz, 240 s)
```
rc=0
mece_c_stream: {'queries': 6, 'truncated_files': ['books-2026120119.jsonl.gz: cut after 36754578 book lines in total (error: Error -3 while decompressing data: invalid block type)', "books-2026120121.jsonl.gz: cut after 41261058 book lines in total (ValueError: could not convert string to float: '17320..')"], 'dead_zones': [(1796153753.0, 1796155200.0), (173208756.2, 1796162400.0)], 'book_lines': 
maxrss_kb=30836
Running as unit: run-p3942658-i184270635.service; invocation ID: c16c54dfb0424194b53a62ad70ca7688
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 4min 183ms
             CPU time consumed: 2min 27.711s
                   Memory peak: 624.2M (swap: 0B)
```
### live-20261202 (books 662911729 bytes gz, 58 s)
```
rc=0
mece_c_stream: {'queries': 12, 'dead_zones': [], 'book_lines': 11577593, 'kept_rows': 12, 'assets': 9, 'fires_in_dead_zone': 0}
maxrss_kb=30392
Running as unit: run-p3956047-i184288613.service; invocation ID: 429dce8d155144f4979c7d35393b4001
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 57.820s
             CPU time consumed: 36.995s
                   Memory peak: 535.1M (swap: 0B)
```
### live-20261202-tl (books 5314157599 bytes gz, 579 s)
```
rc=0
mece_c_stream: {'queries': 0, 'truncated_files': ['books-2026120215.jsonl.gz: cut after 21179398 book lines in total (error: Error -3 while decompressing data: invalid stored block leng)', 'books-2026120219.jsonl.gz: cut after 30919126 book lines in total (error: Error -3 while decompressing data: invalid stored block leng)', 'books-2026120306.jsonl.gz: cut after 55276023 book lines in total (erro
maxrss_kb=28420
Running as unit: run-p3957355-i184291812.service; invocation ID: 557b7bde55c0425e889a737b30072821
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 9min 39.041s
             CPU time consumed: 5min 35.367s
                   Memory peak: 468.3M (swap: 0B)
```
### live-20261203-nm2 (books 59696090 bytes gz, 6 s)
```
rc=0
mece_c_stream: {'queries': 0, 'dead_zones': [], 'book_lines': 1679470, 'kept_rows': 0, 'assets': 0, 'fires_in_dead_zone': 0}
maxrss_kb=25492
Running as unit: run-p3991994-i184318505.service; invocation ID: c7eed6d3ce5740a9abfbc3a70146c17b
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 5.628s
             CPU time consumed: 4.803s
                   Memory peak: 70.9M (swap: 0B)
```
### live-20261204 (books 1474033492 bytes gz, 187 s)
```
rc=0
mece_c_stream: {'queries': 122, 'truncated_files': ['books-2026120420.jsonl.gz: cut after 39130584 book lines in total (error: Error -3 while decompressing data: invalid stored block leng)'], 'dead_zones': [(1796414806.5, 1796418000.0)], 'book_lines': 40735319, 'kept_rows': 46, 'assets': 23, 'fires_in_dead_zone': 2}
maxrss_kb=30912
Running as unit: run-p3992014-i184318507.service; invocation ID: 310facf807c54d138d623c3b6b2864d4
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 3min 7.379s
             CPU time consumed: 2min 2.176s
                   Memory peak: 444.7M (swap: 0B)
```
### live-20261205 (books 547953847 bytes gz, 107 s)
```
rc=0
mece_c_stream: {'queries': 30, 'truncated_files': ['books-2026120506.jsonl.gz: cut after 10351691 book lines in total (error: Error -3 while decompressing data: invalid block type)', 'books-2026120512.jsonl.gz: cut after 16806266 book lines in total (EOFError: Compressed file ended before the end-of-stream marker was re)'], 'dead_zones': [(1796451887.0, 1796454000.0), (1796474357.3, 'end')], 'book
maxrss_kb=30052
Running as unit: run-p3999213-i184333728.service; invocation ID: feca8b90148e4c91baccee683c89dc48
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 1min 47.395s
             CPU time consumed: 54.917s
                   Memory peak: 144.6M (swap: 0B)
```
