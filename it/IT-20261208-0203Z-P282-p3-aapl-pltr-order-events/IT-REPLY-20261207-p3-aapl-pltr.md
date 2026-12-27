# P282 reply: p3 aapl/pltr order events (no model, read-only, p282_pk.py) 2026-12-08T02:03:22Z

Request: trading-test reviewer IT-OPS-2026-12-07-2245Z-PK-READONLY-p3-aapl-pltr-order-events.md with the 2250Z CORRECTION (exact logdir).
Read-only: nothing started, stopped, restarted, changed or deleted. Commands below are the reviewer steps as run.
Prime memory at start: MemAvailable 1802 MB, swap free 0 of 4095 MB.

## Step 1 (corrected)

`D=/mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261207; test -d $D && echo DIR_OK`

```
DIR_OK
```

## Step 2

`ls -l /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261207 </dev/null | head -30`

```
total 12036
-rw-r--r-- 1 root root   13119 Dec  7 14:00 books-2026120713.jsonl.gz
-rw-r--r-- 1 root root 2471122 Dec  7 15:00 books-2026120714.jsonl.gz
-rw-r--r-- 1 root root 3107175 Dec  7 16:00 books-2026120715.jsonl.gz
-rw-r--r-- 1 root root 3514337 Dec  7 17:00 books-2026120716.jsonl.gz
-rw-r--r-- 1 root root   36775 Dec  7 18:00 books-2026120717.jsonl.gz
-rw-r--r-- 1 root root 1605676 Dec  7 19:00 books-2026120718.jsonl.gz
-rw-r--r-- 1 root root  773143 Dec  7 20:00 books-2026120719.jsonl.gz
-rw-r--r-- 1 root root  710444 Dec  7 21:00 books-2026120720.jsonl.gz
-rw-r--r-- 1 root root    8617 Dec  7 22:00 books-2026120721.jsonl.gz
-rw-r--r-- 1 root root     761 Dec  8 02:00 books-2026120722.jsonl.gz
-rw-r--r-- 1 root root   12601 Dec  8 02:00 decisions.jsonl
-rw-r--r-- 1 root root    2545 Dec  8 02:00 fills.csv
drwxr-xr-x 2 root root    4096 Dec  8 00:00 nautilus
-rw-r--r-- 1 root root       0 Dec  7 02:01 settle.jsonl
-rw-r--r-- 1 root root     682 Dec  7 02:01 slugs.json
-rw-r--r-- 1 root root   13687 Dec  7 02:01 universe.json
```

## Step 3 (order events, all lines)

`grep -hE 'LATE-007|LATE-013|aapl-up-or-down-on-december-7|pltr-up-or-down-on-december-7' /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261207/nautilus/*.log /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261207/*.log </dev/null 2>/dev/null | grep -E 'Submitted|Denied|Rejected|Canceled|Expired|Filled|OrderSubmitted|OrderDenied|OrderRejected|OrderCanceled|OrderExpired|ERROR' | cut -c1-400 | head -60`

```
2026-12-07T18:00:01.131014439Z [WARN] PAPER-LATE-P3.LATE-007: <--[EVT] OrderDenied(instrument_id=0x019e7e241247b50e6789db103c8b4a2870000000000000000000000000000000-732345277341146643038407098796053532463773253019606401945346380478619320320.POLYMARKET, client_order_id=O-20261207-180000-P3-007-1, reason='NOTIONAL_EXCEEDS_FREE_BALANCE: free=26.849360 pUSD, balance_impact=-206.080000 pUSD')
2026-12-07T18:00:01.133440847Z [WARN] PAPER-LATE-P3.LATE-013: <--[EVT] OrderDenied(instrument_id=0x016d804e81de237c993175a6b977d01fc7000000000000000000000000000000-645784718729007663336253862726544603676502475404000652464587413325776683009.POLYMARKET, client_order_id=O-20261207-180001-P3-013-1, reason='NOTIONAL_EXCEEDS_FREE_BALANCE: free=26.849360 pUSD, balance_impact=-204.820000 pUSD')
```

## Step 4 (decision lines)

`grep -hE 'LATE-007|LATE-013' /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261207/decisions*.jsonl /mnt/HC_Volume_107257520/pkarbs/late-p3/live-20261207/*.jsonl </dev/null 2>/dev/null | cut -c1-400 | head -10`

```
{"strategy": "LATE-007", "t": 1796666400.9850757, "slug": "aapl-up-or-down-on-december-7-2026", "arm": "D3h", "leader": "Up", "books": {"Up": [0.58, 0.62], "Down": [0.38, 0.42]}, "action": "buy", "shares": 322, "limit": 0.64, "order": "O-20261207-180000-P3-007-1"}
{"strategy": "LATE-007", "t": 1796673600.9821684, "slug": "aapl-up-or-down-on-december-7-2026", "arm": "D1h", "leader": "Up", "books": {"Up": [0.93, 0.97], "Down": [0.03, 0.07]}, "action": "leader bid >= 0.90"}
{"strategy": "LATE-007", "t": 1796675400.9847925, "slug": "aapl-up-or-down-on-december-7-2026", "arm": "D30m", "leader": "Up", "books": {"Up": [0.94, 0.99], "Down": [0.01, 0.06]}, "action": "leader bid >= 0.90"}
{"strategy": "LATE-013", "t": 1796666400.99931, "slug": "pltr-up-or-down-on-december-7-2026", "arm": "D3h", "leader": "Down", "books": {"Up": [0.25, 0.27], "Down": [0.73, 0.75]}, "action": "buy", "shares": 266, "limit": 0.77, "order": "O-20261207-180001-P3-013-1"}
{"strategy": "LATE-013", "t": 1796673600.9834123, "slug": "pltr-up-or-down-on-december-7-2026", "arm": "D1h", "leader": "Down", "books": {"Up": [0.11, 0.19], "Down": [0.81, 0.89]}, "action": "ask too high or spread too wide"}
{"strategy": "LATE-013", "t": 1796675401.001594, "slug": "pltr-up-or-down-on-december-7-2026", "arm": "D30m", "leader": "Down", "books": {"Up": [0.11, 0.18], "Down": [0.82, 0.89]}, "action": "ask too high or spread too wide"}
{"strategy": "LATE-007", "t": 1796666400.9850757, "slug": "aapl-up-or-down-on-december-7-2026", "arm": "D3h", "leader": "Up", "books": {"Up": [0.58, 0.62], "Down": [0.38, 0.42]}, "action": "buy", "shares": 322, "limit": 0.64, "order": "O-20261207-180000-P3-007-1"}
{"strategy": "LATE-007", "t": 1796673600.9821684, "slug": "aapl-up-or-down-on-december-7-2026", "arm": "D1h", "leader": "Up", "books": {"Up": [0.93, 0.97], "Down": [0.03, 0.07]}, "action": "leader bid >= 0.90"}
{"strategy": "LATE-007", "t": 1796675400.9847925, "slug": "aapl-up-or-down-on-december-7-2026", "arm": "D30m", "leader": "Up", "books": {"Up": [0.94, 0.99], "Down": [0.01, 0.06]}, "action": "leader bid >= 0.90"}
{"strategy": "LATE-013", "t": 1796666400.99931, "slug": "pltr-up-or-down-on-december-7-2026", "arm": "D3h", "leader": "Down", "books": {"Up": [0.25, 0.27], "Down": [0.73, 0.75]}, "action": "buy", "shares": 266, "limit": 0.77, "order": "O-20261207-180001-P3-013-1"}
```

## P279 status (read-only, this run)

- Item 1 (MECE restart): done 2026-12-07T11:01Z (IT-REPLY-20261207-exec-fixes-restart.md).
- Item 2 (P3 daily timer on d87b8decd0 + --resend-reject): daily script /mnt/HC_Volume_107257520/ops/pk-late-p3-daily.sh has d87b8decd0: False, --resend-reject: False. pk-late-p3 running since Tue 2026-12-08 02:01:35 UTC with d87b8decd0: False, --resend-reject: False. Timer: NextElapseUSecRealtime=Wed 2026-12-09 02:00:00 UTC LastTriggerUSec=Tue 2026-12-08 02:00:00 UTC. Not started: no IT spec changed the daily script yet (no P279 item 2 line in the repo).
- Items 3-4 (J1 late WTI on d87b8decd0 --resend-reject; D1 --exact-time variant): J1 processes matching late|wti:

```
548728 Tue Dec  8 00:21:34 2026 /opt/trading/venv-mfw/bin/python /opt/trading/code/pkarbs-wt/1609b8e908/reviewer/pkarbs/late-leader-paper/ll_live.py --logdir /opt/trading/logs/pkarbs/late/live-20261208-j1 --run-s 86400 --usd-trade 15
```

  Any J1 process on d87b8decd0: False. Not started: no IT spec has run items 3-4 (no P279 item 3/4 line in the repo).
- Items 5-6 (Prime pk-mm-walk --depth-walk, pk-late-p3-d1 --exact-time): behind the Prime memory gate. Reading now: MemAvailable 1778 MB (gate 1600 MB: passes), swap free 0 MB. Not started.

