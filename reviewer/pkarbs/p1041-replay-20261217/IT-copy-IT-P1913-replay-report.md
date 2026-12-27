# P1041 replay P1913 (IT, no model) 2026-12-17T07:37:57Z

RESULT: OK

Code: pkarbs reviewer commit 6fd84e4091. Units: trades = count, per $ = % of $ staked, per trade = $; books = rows.

- 2026-12-17T05:59:17Z memory: MemAvailable 7697 MB (need 3072)
- 2026-12-17T05:59:19Z files at 6fd84e4091: it/earnings_beat_replay.py it/mentions_pm_ws_paper.py it/mentions_pm_ws_paper_run.sh it/test_earnings_beat_replay.py
- 2026-12-17T05:59:21Z test rc 0: 11 of 11 pass / ok   cut mode: first qualifying row at/after end-0.03h (108 s) = t1180, not the earlier row 1060 / ok   pre_report refused (G1) / ok   first mode unchanged
- 2026-12-17T05:59:27Z books /mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper/earnings_beat/books.jsonl: 400367806 B; rows / min t / max t / distinct cond = 911076 1795512358 1797487159 47
- 2026-12-17T05:59:27Z outcomes fetch rc 0: outcomes file exists, fetch skipped (resume)
- 2026-12-17T05:59:27Z outcomes file: 46 top-level entries (type dict), 8330 B
- 2026-12-17T05:59:27Z entry=first hold=0 min: result file exists, reused (resume)
- 2026-12-17T05:59:27Z run entry=first hold=0 min rc 0, 20 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_first_h0.txt
- 2026-12-17T05:59:27Z entry=first hold=60 min: result file exists, reused (resume)
- 2026-12-17T05:59:27Z run entry=first hold=60 min rc 0, 19 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_first_h60.txt
- 2026-12-17T05:59:27Z entry=cut24 hold=0 min: result file exists, reused (resume)
- 2026-12-17T05:59:27Z run entry=cut24 hold=0 min rc 0, 11 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut24_h0.txt
- 2026-12-17T05:59:27Z entry=cut24 hold=60 min: result file exists, reused (resume)
- 2026-12-17T05:59:27Z run entry=cut24 hold=60 min rc 0, 10 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut24_h60.txt
- 2026-12-17T05:59:27Z entry=cut16 hold=0 min: result file exists, reused (resume)
- 2026-12-17T05:59:27Z run entry=cut16 hold=0 min rc 0, 10 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut16_h0.txt
- 2026-12-17T06:32:41Z run entry=cut16 hold=60 min rc 0, 9 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut16_h60.txt
- 2026-12-17T07:06:17Z run entry=cut4 hold=0 min rc 0, 10 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut4_h0.txt
- 2026-12-17T07:37:57Z run entry=cut4 hold=60 min rc 0, 9 lines -> /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut4_h60.txt

### entry first, hold 0 min (rc 0; 20 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_first_h0.txt)
```
markets recorded: 46; traded: 13; skipped: {'no YES ask < 0.50': 27, 'unresolved': 6}; book span 8.9 days; entry=first hold=0s cap=$200
ALL   {'n': 13, 'wins': 4, 'cost': 305.61, 'net': -236.39, 'per_dollar': -0.7735, 'top3_net': 40.05}
EARLY {'n': 6, 'wins': 2, 'cost': 64.33, 'net': -49.71, 'per_dollar': -0.7728, 'top3_net': 7.41}
LATE  {'n': 7, 'wins': 2, 'cost': 241.28, 'net': -186.67, 'per_dollar': -0.7737, 'top3_net': 32.78}
CAPPED($2000/day) {'n': 13, 'wins': 4, 'cost': 305.61, 'net': -236.39, 'per_dollar': -0.7735, 'top3_net': 40.05}
MC2 placebo p (all) = 0.8064
$/day = -26.71 over 8.9 days (-13.35% of $200); n=13 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x377019568375ee489c1c7c210d0c0ab13651b8893119992bf5f2666d476ebd7e", "event": "1459767", "title": "Will Build-A-Bear (BBW) beat quarterly earnings?", "t": 1795635592, "ask": 0.38, "avg": 0.38, "shares": 21.0, "cost": 7.98, "fee": 0.0495, "net": -8.0295, "win": false}
{"cond": "0x33f487d06115233b8d88d9d670a59f1daed9edfc19a4ddc0b561785006ec2bc2", "event": "1459768", "title": "Will Academy Sports (ASO) beat quarterly earnings?", "t": 1795637217, "ask": 0.4, "avg": 0.4, "shares": 100.0, "cost": 40.0, "fee": 0.24, "net": -40.24, "win": false}
{"cond": "0xe39127f2cab271cb94f965b4abfe7d848676ba86645544b63262832ac16858d3", "event": "1459771", "title": "Will AutoZone (AZO) beat quarterly earnings?", "t": 1795641857, "ask": 0.49, "avg": 0.49, "shares": 5.0, "cost": 2.45, "fee": 0.0125, "net": 2.5375, "win": true}
{"cond": "0x76df30ba9b87cf3ccf0965e7c648c2b119920e7436a7f4e49c1ddfa4e232a3bc", "event": "1459748", "title": "Will Cracker Barrel (CBRL) beat quarterly earnings?", "t": 1795645167, "ask": 0.4, "avg": 0.425, "shares": 10.0, "cost": 4.25, "fee": 0.0244, "net": 5.7256, "win": true}
{"cond": "0x96e145941a17a647ae3bc468587044763f03b37dc1bd29f16fa54f5a0ee4f391", "event": "1434884", "title": "Will Marvell (MRVL) beat quarterly earnings?", "t": 1795655590, "ask": 0.44, "avg": 0.44, "shares": 20.0, "cost": 8.8, "fee": 0.0493, "net": -8.8493, "win": false}
{"cond": "0x9de1bade16687463cc4426dd3eb83bb76b2a25201995b46f57334ea7adb4efde", "event": "1459782", "title": "Will Vail Resorts (MTN) beat quarterly earnings?", "t": 1795656494, "ask": 0.17, "avg": 0.17, "shares": 5.0, "cost": 0.85, "fee": 0.0071, "net": -0.8571, "win": false}
{"cond": "0x055b17b3fb0045bc4079fb49a54525c1e2e599b1cd36e36cfd25ae33aac5ee58", "event": "1459784", "title": "Will RH (RH) beat quarterly earnings?", "t": 1795656914, "ask": 0.49, "avg": 0.49, "shares": 5.0, "cost": 2.45, "fee": 0.0125, "net": -2.4625, "win": false}
{"cond": "0x0ea16397159f428f5c84776c9609b81608911e09175875bbae1f0d05c3bafdf1", "event": "1459770", "title": "Will Dave & Buster's (PLAY) beat quarterly earnings?", "t": 1795693853, "ask": 0.34, "avg": 0.34, "shares": 40.0, "cost": 13.6, "fee": 0.0898, "net": -13.6898, "win": false}
```
### entry first, hold 60 min (rc 0; 19 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_first_h60.txt)
```
markets recorded: 46; traded: 12; skipped: {'no YES ask < 0.50': 28, 'unresolved': 6}; book span 8.9 days; entry=first hold=60s cap=$200
ALL   {'n': 12, 'wins': 3, 'cost': 364.87, 'net': -200.03, 'per_dollar': -0.5482, 'top3_net': 107.4}
EARLY {'n': 6, 'wins': 1, 'cost': 86.63, 'net': -72.13, 'per_dollar': -0.8326, 'top3_net': -5.92}
LATE  {'n': 6, 'wins': 2, 'cost': 278.24, 'net': -127.9, 'per_dollar': -0.4597, 'top3_net': 95.88}
CAPPED($2000/day) {'n': 12, 'wins': 3, 'cost': 364.87, 'net': -200.03, 'per_dollar': -0.5482, 'top3_net': 107.4}
MC2 placebo p (all) = 0.68875
$/day = -22.60 over 8.9 days (-11.30% of $200); n=12 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x377019568375ee489c1c7c210d0c0ab13651b8893119992bf5f2666d476ebd7e", "event": "1459767", "title": "Will Build-A-Bear (BBW) beat quarterly earnings?", "t": 1795635652, "ask": 0.38, "avg": 0.38, "shares": 21.0, "cost": 7.98, "fee": 0.0495, "net": -8.0295, "win": false}
{"cond": "0x33f487d06115233b8d88d9d670a59f1daed9edfc19a4ddc0b561785006ec2bc2", "event": "1459768", "title": "Will Academy Sports (ASO) beat quarterly earnings?", "t": 1795637278, "ask": 0.45, "avg": 0.45, "shares": 100.0, "cost": 45.0, "fee": 0.2475, "net": -45.2475, "win": false}
{"cond": "0x76df30ba9b87cf3ccf0965e7c648c2b119920e7436a7f4e49c1ddfa4e232a3bc", "event": "1459748", "title": "Will Cracker Barrel (CBRL) beat quarterly earnings?", "t": 1795645227, "ask": 0.35, "avg": 0.4, "shares": 15.0, "cost": 6.0, "fee": 0.036, "net": 8.964, "win": true}
{"cond": "0x96e145941a17a647ae3bc468587044763f03b37dc1bd29f16fa54f5a0ee4f391", "event": "1434884", "title": "Will Marvell (MRVL) beat quarterly earnings?", "t": 1795655650, "ask": 0.44, "avg": 0.44, "shares": 20.0, "cost": 8.8, "fee": 0.0493, "net": -8.8493, "win": false}
{"cond": "0x9de1bade16687463cc4426dd3eb83bb76b2a25201995b46f57334ea7adb4efde", "event": "1459782", "title": "Will Vail Resorts (MTN) beat quarterly earnings?", "t": 1795656554, "ask": 0.17, "avg": 0.17, "shares": 40.0, "cost": 6.8, "fee": 0.0564, "net": -6.8564, "win": false}
{"cond": "0x055b17b3fb0045bc4079fb49a54525c1e2e599b1cd36e36cfd25ae33aac5ee58", "event": "1459784", "title": "Will RH (RH) beat quarterly earnings?", "t": 1795656974, "ask": 0.48, "avg": 0.482, "shares": 25.0, "cost": 12.05, "fee": 0.0624, "net": -12.1124, "win": false}
{"cond": "0x0ea16397159f428f5c84776c9609b81608911e09175875bbae1f0d05c3bafdf1", "event": "1459770", "title": "Will Dave & Buster's (PLAY) beat quarterly earnings?", "t": 1795693913, "ask": 0.34, "avg": 0.34, "shares": 40.0, "cost": 13.6, "fee": 0.0898, "net": -13.6898, "win": false}
{"cond": "0xcce89a5c8f7dab27b5ce96c50286541560246cb3c0de982cef5c8599583845ed", "event": "1459769", "title": "Will GameStop (GME) beat quarterly earnings?", "t": 1795910755, "ask": 0.43, "avg": 0.4402, "shares": 454.3478, "cost": 200.0, "fee": 1.1196, "net": -201.1196, "win": false}
```
### entry cut24, hold 0 min (rc 0; 11 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut24_h0.txt)
```
markets recorded: 46; traded: 4; skipped: {'no YES ask < 0.50': 36, 'unresolved': 6}; book span 8.9 days; entry=cut24 hold=0s cap=$200
ALL   {'n': 4, 'wins': 1, 'cost': 63.3, 'net': -58.82, 'per_dollar': -0.9293, 'top3_net': -0.39}
EARLY {'n': 2, 'wins': 0, 'cost': 60.11, 'net': -60.61, 'per_dollar': -1.0083, 'top3_net': -60.61}
LATE  {'n': 2, 'wins': 1, 'cost': 3.18, 'net': 1.79, 'per_dollar': 0.5626, 'top3_net': 1.79}
CAPPED($2000/day) {'n': 4, 'wins': 1, 'cost': 63.3, 'net': -58.82, 'per_dollar': -0.9293, 'top3_net': -0.39}
MC2 placebo p (all) = 0.4534
$/day = -6.65 over 8.9 days (-3.32% of $200); n=4 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x96e145941a17a647ae3bc468587044763f03b37dc1bd29f16fa54f5a0ee4f391", "event": "1434884", "title": "Will Marvell (MRVL) beat quarterly earnings?", "t": 1796159166, "ask": 0.01, "avg": 0.1729, "shares": 335.24, "cost": 57.9524, "fee": 0.4793, "net": -58.4317, "win": false}
{"cond": "0x4d0d5a659e1b9ae29ae16dd5965ff9d27c6996f6cb13b46bb66829562820508a", "event": "1459754", "title": "Will Sprinklr (CXM) beat quarterly earnings?", "t": 1796213132, "ask": 0.01, "avg": 0.01, "shares": 216.0, "cost": 2.16, "fee": 0.0214, "net": -2.1814, "win": false}
{"cond": "0xe4d7522c5d06e423967c0a29682ed1afe2c5af54fd37e0f199d86072fd34c45d", "event": "1459747", "title": "Will American Eagle (AEO) beat quarterly earnings?", "t": 1796245527, "ask": 0.01, "avg": 0.01, "shares": 153.3, "cost": 1.533, "fee": 0.0152, "net": -1.5482, "win": false}
{"cond": "0xdede5795a9fcf12b18fef88c5561bc21c7f7688091b0bdc19b4f072b9ee08297", "event": "1459766", "title": "Will Smith & Wesson (SWBI) beat quarterly earnings?", "t": 1796253342, "ask": 0.33, "avg": 0.33, "shares": 5.0, "cost": 1.65, "fee": 0.0111, "net": 3.3389, "win": true}
```
### entry cut24, hold 60 min (rc 0; 10 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut24_h60.txt)
```
markets recorded: 47; traded: 3; skipped: {'no YES ask < 0.50': 37, 'unresolved': 6, 'no outcome': 1}; book span 22.8 days; entry=cut24 hold=60s cap=$200
ALL   {'n': 3, 'wins': 1, 'cost': 44.75, 'net': 55.92, 'per_dollar': 1.2497, 'top3_net': 55.92}
EARLY {'n': 1, 'wins': 0, 'cost': 8.88, 'net': -8.97, 'per_dollar': -1.0096, 'top3_net': -8.97}
LATE  {'n': 2, 'wins': 1, 'cost': 35.86, 'net': 64.89, 'per_dollar': 1.8093, 'top3_net': 64.89}
CAPPED($2000/day) {'n': 3, 'wins': 1, 'cost': 44.75, 'net': 55.92, 'per_dollar': 1.2497, 'top3_net': 55.92}
MC2 placebo p (all) = 0.3582
$/day = 2.45 over 22.8 days (1.23% of $200); n=3 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x4d0d5a659e1b9ae29ae16dd5965ff9d27c6996f6cb13b46bb66829562820508a", "event": "1459754", "title": "Will Sprinklr (CXM) beat quarterly earnings?", "t": 1796213192, "ask": 0.01, "avg": 0.0387, "shares": 229.72, "cost": 8.8828, "fee": 0.0854, "net": -8.9682, "win": false}
{"cond": "0xe4d7522c5d06e423967c0a29682ed1afe2c5af54fd37e0f199d86072fd34c45d", "event": "1459747", "title": "Will American Eagle (AEO) beat quarterly earnings?", "t": 1796245587, "ask": 0.01, "avg": 0.01, "shares": 253.3, "cost": 2.533, "fee": 0.0251, "net": -2.5581, "win": false}
{"cond": "0xdede5795a9fcf12b18fef88c5561bc21c7f7688091b0bdc19b4f072b9ee08297", "event": "1459766", "title": "Will Smith & Wesson (SWBI) beat quarterly earnings?", "t": 1796253402, "ask": 0.33, "avg": 0.33, "shares": 101.0, "cost": 33.33, "fee": 0.2233, "net": 67.4467, "win": true}
```
### entry cut16, hold 0 min (rc 0; 10 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut16_h0.txt)
```
markets recorded: 47; traded: 3; skipped: {'no YES ask < 0.50': 37, 'unresolved': 6, 'no outcome': 1}; book span 22.8 days; entry=cut16 hold=0s cap=$200
ALL   {'n': 3, 'wins': 0, 'cost': 61.65, 'net': -62.16, 'per_dollar': -1.0084, 'top3_net': -62.16}
EARLY {'n': 1, 'wins': 0, 'cost': 57.95, 'net': -58.43, 'per_dollar': -1.0083, 'top3_net': -58.43}
LATE  {'n': 2, 'wins': 0, 'cost': 3.69, 'net': -3.73, 'per_dollar': -1.0099, 'top3_net': -3.73}
CAPPED($2000/day) {'n': 3, 'wins': 0, 'cost': 61.65, 'net': -62.16, 'per_dollar': -1.0084, 'top3_net': -62.16}
MC2 placebo p (all) = 1.0
$/day = -2.73 over 22.8 days (-1.36% of $200); n=3 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x96e145941a17a647ae3bc468587044763f03b37dc1bd29f16fa54f5a0ee4f391", "event": "1434884", "title": "Will Marvell (MRVL) beat quarterly earnings?", "t": 1796159166, "ask": 0.01, "avg": 0.1729, "shares": 335.24, "cost": 57.9524, "fee": 0.4793, "net": -58.4317, "win": false}
{"cond": "0x4d0d5a659e1b9ae29ae16dd5965ff9d27c6996f6cb13b46bb66829562820508a", "event": "1459754", "title": "Will Sprinklr (CXM) beat quarterly earnings?", "t": 1796213132, "ask": 0.01, "avg": 0.01, "shares": 216.0, "cost": 2.16, "fee": 0.0214, "net": -2.1814, "win": false}
{"cond": "0xe4d7522c5d06e423967c0a29682ed1afe2c5af54fd37e0f199d86072fd34c45d", "event": "1459747", "title": "Will American Eagle (AEO) beat quarterly earnings?", "t": 1796245527, "ask": 0.01, "avg": 0.01, "shares": 153.3, "cost": 1.533, "fee": 0.0152, "net": -1.5482, "win": false}
```
### entry cut16, hold 60 min (rc 0; 9 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut16_h60.txt)
```
markets recorded: 47; traded: 2; skipped: {'no YES ask < 0.50': 38, 'unresolved': 6, 'no outcome': 1}; book span 22.9 days; entry=cut16 hold=60s cap=$200
ALL   {'n': 2, 'wins': 0, 'cost': 11.42, 'net': -11.53, 'per_dollar': -1.0097, 'top3_net': -11.53}
EARLY {'n': 1, 'wins': 0, 'cost': 8.88, 'net': -8.97, 'per_dollar': -1.0096, 'top3_net': -8.97}
LATE  {'n': 1, 'wins': 0, 'cost': 2.53, 'net': -2.56, 'per_dollar': -1.0099, 'top3_net': -2.56}
CAPPED($2000/day) {'n': 2, 'wins': 0, 'cost': 11.42, 'net': -11.53, 'per_dollar': -1.0097, 'top3_net': -11.53}
MC2 placebo p (all) = 1.0
$/day = -0.50 over 22.9 days (-0.25% of $200); n=2 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x4d0d5a659e1b9ae29ae16dd5965ff9d27c6996f6cb13b46bb66829562820508a", "event": "1459754", "title": "Will Sprinklr (CXM) beat quarterly earnings?", "t": 1796213192, "ask": 0.01, "avg": 0.0387, "shares": 229.72, "cost": 8.8828, "fee": 0.0854, "net": -8.9682, "win": false}
{"cond": "0xe4d7522c5d06e423967c0a29682ed1afe2c5af54fd37e0f199d86072fd34c45d", "event": "1459747", "title": "Will American Eagle (AEO) beat quarterly earnings?", "t": 1796245587, "ask": 0.01, "avg": 0.01, "shares": 253.3, "cost": 2.533, "fee": 0.0251, "net": -2.5581, "win": false}
```
### entry cut4, hold 0 min (rc 0; 10 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut4_h0.txt)
```
markets recorded: 47; traded: 3; skipped: {'no YES ask < 0.50': 37, 'unresolved': 6, 'no outcome': 1}; book span 22.9 days; entry=cut4 hold=0s cap=$200
ALL   {'n': 3, 'wins': 0, 'cost': 61.65, 'net': -62.16, 'per_dollar': -1.0084, 'top3_net': -62.16}
EARLY {'n': 1, 'wins': 0, 'cost': 57.95, 'net': -58.43, 'per_dollar': -1.0083, 'top3_net': -58.43}
LATE  {'n': 2, 'wins': 0, 'cost': 3.69, 'net': -3.73, 'per_dollar': -1.0099, 'top3_net': -3.73}
CAPPED($2000/day) {'n': 3, 'wins': 0, 'cost': 61.65, 'net': -62.16, 'per_dollar': -1.0084, 'top3_net': -62.16}
MC2 placebo p (all) = 1.0
$/day = -2.72 over 22.9 days (-1.36% of $200); n=3 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x96e145941a17a647ae3bc468587044763f03b37dc1bd29f16fa54f5a0ee4f391", "event": "1434884", "title": "Will Marvell (MRVL) beat quarterly earnings?", "t": 1796159166, "ask": 0.01, "avg": 0.1729, "shares": 335.24, "cost": 57.9524, "fee": 0.4793, "net": -58.4317, "win": false}
{"cond": "0x4d0d5a659e1b9ae29ae16dd5965ff9d27c6996f6cb13b46bb66829562820508a", "event": "1459754", "title": "Will Sprinklr (CXM) beat quarterly earnings?", "t": 1796213132, "ask": 0.01, "avg": 0.01, "shares": 216.0, "cost": 2.16, "fee": 0.0214, "net": -2.1814, "win": false}
{"cond": "0xe4d7522c5d06e423967c0a29682ed1afe2c5af54fd37e0f199d86072fd34c45d", "event": "1459747", "title": "Will American Eagle (AEO) beat quarterly earnings?", "t": 1796245527, "ask": 0.01, "avg": 0.01, "shares": 153.3, "cost": 1.533, "fee": 0.0152, "net": -1.5482, "win": false}
```
### entry cut4, hold 60 min (rc 0; 9 lines, full file /mnt/HC_Volume_107257520/pkarbs/p1041-replay-20261217/eb_cut4_h60.txt)
```
markets recorded: 47; traded: 2; skipped: {'no YES ask < 0.50': 38, 'unresolved': 6, 'no outcome': 1}; book span 22.9 days; entry=cut4 hold=60s cap=$200
ALL   {'n': 2, 'wins': 0, 'cost': 11.42, 'net': -11.53, 'per_dollar': -1.0097, 'top3_net': -11.53}
EARLY {'n': 1, 'wins': 0, 'cost': 8.88, 'net': -8.97, 'per_dollar': -1.0096, 'top3_net': -8.97}
LATE  {'n': 1, 'wins': 0, 'cost': 2.53, 'net': -2.56, 'per_dollar': -1.0099, 'top3_net': -2.56}
CAPPED($2000/day) {'n': 2, 'wins': 0, 'cost': 11.42, 'net': -11.53, 'per_dollar': -1.0097, 'top3_net': -11.53}
MC2 placebo p (all) = 1.0
$/day = -0.50 over 22.9 days (-0.25% of $200); n=2 FLOOR/UNPROVEN (<100 trades)
{"cond": "0x4d0d5a659e1b9ae29ae16dd5965ff9d27c6996f6cb13b46bb66829562820508a", "event": "1459754", "title": "Will Sprinklr (CXM) beat quarterly earnings?", "t": 1796213192, "ask": 0.01, "avg": 0.0387, "shares": 229.72, "cost": 8.8828, "fee": 0.0854, "net": -8.9682, "win": false}
{"cond": "0xe4d7522c5d06e423967c0a29682ed1afe2c5af54fd37e0f199d86072fd34c45d", "event": "1459747", "title": "Will American Eagle (AEO) beat quarterly earnings?", "t": 1796245587, "ask": 0.01, "avg": 0.01, "shares": 253.3, "cost": 2.533, "fee": 0.0251, "net": -2.5581, "win": false}
```
