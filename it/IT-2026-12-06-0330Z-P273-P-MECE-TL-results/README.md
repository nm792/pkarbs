LINE 1: DONE: logdir fills described; tl rescored from 4 hourly runs (10 outputs)

# P273 P-MECE-TL: fills.csv contents of tl / nm / nm2 and a tl rescore from the hourly copies (read-only, no model, p273_mece_tl.py) 2026-12-06T03:22:41Z

## 1. Logdir files on Prime
### live-20261202-tl
- fills.csv: 2573 B, mtime 2026-12-03T23:01:50Z; rows 3; strategy_ids (all) {'MENTIONS-000': 3}; filled {'MENTIONS-000': 3}; ts_init 2026-12-03 22:59:01 .. 2026-12-03 22:59:01
```
client_order_id,trader_id,strategy_id,instrument_id,venue_order_id,position_id,account_id,last_trade_id,type,side,quantity,price,time_in_force,expire_time_ns,filled_qty,liquidity_side,avg_px,slippage,commissions,status,is_post_only,is_reduce_only,is_quote_quantity,display_qty,emulation_trigger,trigg
O-20261203-225901-001-000-1,PAPER-MM-001,MENTIONS-000,0x01fe5a031e135c9733359c22179c4442f4000000000000000000000000000000-901713244255360844382346606720380102117282177590599278635263933176575164417.POLYMARKET,POLYMARKET-776-001,0x01fe5a031e135c9733359c22179c4442f4000000000000000000000000000000-901713
O-20261203-225901-001-000-2,PAPER-MM-001,MENTIONS-000,0x01fbadb4e4a2e33b9204e9c55d6bc70706000000000000000000000000000000-896990340829246293617097847589607504320838660416005846260683574479912173568.POLYMARKET,POLYMARKET-779-001,0x01fbadb4e4a2e33b9204e9c55d6bc70706000000000000000000000000000000-896990
4
```
- decisions-prev-1796311592.jsonl: 7299 B, strategy prefixes {'MENTIO': 67}
- decisions.jsonl: 8856 B, strategy prefixes {'MENTIO': 73}
- universe.json: 201159 B, mtime 2026-12-03T21:33:15Z, entries 2
### live-20261203-nm
- fills.csv: 3 B, mtime 2026-12-03T15:24:40Z; rows 0; strategy_ids (all) {}; filled {}; ts_init - .. -
```
""
1
```
- decisions.jsonl: 7299 B, strategy prefixes {'MENTIO': 67}
- universe.json: none
### live-20261203-nm2
- fills.csv: 3 B, mtime 2026-12-04T00:20:10Z; rows 0; strategy_ids (all) {}; filled {}; ts_init - .. -
```
""
1
```
- decisions.jsonl: 0 B, strategy prefixes {}
- universe.json: 178762 B, mtime 2026-12-03T23:30:57Z, entries 2

## 2. tl rescore from the hourly copies (one file per run)
- run1 e6e7bbb4dc: rows 27; strategy_ids (all) {'MECE-032': 21, 'MECE-054': 6}; filled {'MECE-032': 21, 'MECE-054': 6}; ts_init 2026-12-02 07:58:09 .. 2026-12-02 14:44:52
- run2 dfbadb8242: rows 32; strategy_ids (all) {'MECE-031': 13, 'MECE-051': 8, 'MECE-042': 4, 'MECE-062': 3, 'MECE-008': 3, 'MECE-025': 1}; filled {'MECE-031': 13, 'MECE-051': 8, 'MECE-042': 4, 'MECE-062': 3, 'MECE-008': 3, 'MECE-025': 1}; ts_init 2026-12-02 17:50:09 .. 2026-12-02 19:09:29
- run3 22308ee2b8: rows 214; strategy_ids (all) {'MECE-047': 48, 'MECE-005': 23, 'MECE-012': 17, 'MECE-013': 17, 'MECE-008': 16, 'MECE-010': 12, 'MECE-007': 12, 'MECE-069': 11}; filled {'MECE-047': 48, 'MECE-005': 23, 'MECE-012': 17, 'MECE-013': 17, 'MECE-008': 16, 'MECE-010': 12, 'MECE-007': 12, 'MECE-069': 11}; ts_init 2026-12-02 19:53:54 .. 2026-12-03 04:59:02
- run4 53c1df9b08: rows 86; strategy_ids (all) {'MECE-027': 36, 'MECE-022': 11, 'MECE-007': 8, 'MECE-064': 8, 'MECE-048': 7, 'MECE-050': 6, 'MECE-029': 4, 'MECE-060': 3}; filled {'MECE-027': 36, 'MECE-022': 11, 'MECE-007': 8, 'MECE-064': 8, 'MECE-048': 7, 'MECE-050': 6, 'MECE-029': 4, 'MECE-060': 3}; ts_init 2026-12-03 17:34:57 .. 2026-12-03 21:07:16
test:
```
PASS (17 checks)
```
### run1 (nouni)
```
rc=0
Running as unit: run-p2609211-i187129414.service; invocation ID: b131dc2b7e344c3abf0b14b24a6a8e08
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 1.683s
             CPU time consumed: 183ms
                   Memory peak: 14.6M (swap: 0B)
```
summary lines:
```
  "fires": 4,
  "fires": 0,
  "fires": 2,
  "fires": 2,
  "fires": 0,
  "fires": 3,
```
### run1 (uni)
```
rc=0
Running as unit: run-p2609547-i187135352.service; invocation ID: 0906b4b527464cccbe25b9afe9f8c714
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 964ms
             CPU time consumed: 179ms
                   Memory peak: 14.7M (swap: 0B)
```
summary lines:
```
  "fires": 4,
  "fires": 0,
  "fires": 2,
  "fires": 2,
  "fires": 0,
  "fires": 3,
```
### run2 (nouni)
```
rc=0
Running as unit: run-p2609737-i187132344.service; invocation ID: f4717b22ae3247a68427d76084fd3cba
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 2.170s
             CPU time consumed: 197ms
                   Memory peak: 14.7M (swap: 0B)
```
summary lines:
```
  "fires": 10,
  "fires": 0,
  "fires": 10,
  "fires": 0,
  "fires": 0,
  "fires": 10,
```
### run2 (uni)
```
rc=0
Running as unit: run-p2610246-i187101084.service; invocation ID: bd834442fe9244af9123a38353000b5f
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 1.104s
             CPU time consumed: 194ms
                   Memory peak: 15.2M (swap: 0B)
```
summary lines:
```
  "fires": 10,
  "fires": 0,
  "fires": 10,
  "fires": 0,
  "fires": 0,
  "fires": 10,
```
### run3 (nouni)
```
rc=0
Running as unit: run-p2610401-i187129768.service
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 6.024s
             CPU time consumed: 418ms
                   Memory peak: 15.6M (swap: 0B)
```
summary lines:
```
  "fires": 61,
  "fires": 0,
  "fires": 61,
  "fires": 0,
  "fires": 0,
  "fires": 56,
```
### run3 (uni)
```
rc=0
Running as unit: run-p2610445-i187129785.service
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 3.605s
             CPU time consumed: 391ms
                   Memory peak: 16M (swap: 0B)
```
summary lines:
```
  "fires": 61,
  "fires": 0,
  "fires": 61,
  "fires": 0,
  "fires": 0,
  "fires": 56,
```
### run4 (nouni)
```
rc=0
Running as unit: run-p2610469-i187129792.service; invocation ID: 5f07036d59ae4f8abc0b1dce54428904
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 3.272s
             CPU time consumed: 255ms
                   Memory peak: 15.1M (swap: 0B)
```
summary lines:
```
  "fires": 26,
  "fires": 0,
  "fires": 26,
  "fires": 0,
  "fires": 0,
  "fires": 25,
```
### run4 (uni)
```
rc=0
Running as unit: run-p2610490-i187132634.service
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 1.839s
             CPU time consumed: 246ms
                   Memory peak: 15.7M (swap: 0B)
```
summary lines:
```
  "fires": 26,
  "fires": 0,
  "fires": 26,
  "fires": 0,
  "fires": 0,
  "fires": 25,
```
### all4 (nouni)
```
rc=0
Running as unit: run-p2610508-i187135652.service; invocation ID: 37d56923bbf34ff29e60b73a1cb0547d
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 2.934s
             CPU time consumed: 664ms
                   Memory peak: 17.1M (swap: 0B)
```
summary lines:
```
  "fires": 101,
  "fires": 0,
  "fires": 99,
  "fires": 2,
  "fires": 0,
  "fires": 94,
```
### all4 (uni)
```
rc=0
Running as unit: run-p2610531-i187132650.service; invocation ID: d87a49435e4f4cf38b1c5266ab9b1c02
          Finished with result: success
Main processes terminated with: code=exited, status=0/SUCCESS
               Service runtime: 2.994s
             CPU time consumed: 664ms
                   Memory peak: 17.7M (swap: 0B)
```
summary lines:
```
  "fires": 101,
  "fires": 0,
  "fires": 99,
  "fires": 2,
  "fires": 0,
  "fires": 94,
```
