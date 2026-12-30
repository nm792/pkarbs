# IT-REPLY PK-REC-5JAN (row T9562 / T9562c), 2026-12-30T04:05Z

**Done.** One recorder is armed for the 5 Jan 2027 ISM Manufacturing PMI and JOLTS prints; the two placeholder timers are retired.

- New unit: `pkmacro-20270105t1500-e-30.timer` / `.service`. Timer enabled, **next elapse Tue 2027-01-05 14:20:00 UTC**. Release 15:00:00Z (10:00 US Eastern, UTC-5), recording window 14:30:00Z to 15:30:00Z.
- Events loaded: ISM Manufacturing PMI event 1495787 (10 open markets, 20 tokens) and JOLTS event 1495798 (8 open markets, 16 tokens). Total 18 markets, 36 tokens (2 per market; token = Yes/No outcome token).
- BOOK_LEVELS 999, DEEP_MS 0, MemoryMax 300M, free-disk floor 2 GB, 0.5 GB cap. Output folder `/mnt/HC_Volume_107257520/pk-macro/20270105T1500Z-E-ism-manufacturing-pmi-december-2026`. Read-only book logger, no key, no orders.
- Retired: `pkmacro-20270105t0600-x-30` (05:20Z) and `pkmacro-20270105t0800-x-30` (07:20Z): timers disabled, unit files removed, data folders untouched, neither was running.
- Probe Part C is this recorder; no second writer. Nothing else is writing that folder.
- First attempt (T9562, 03:15Z) armed nothing because pk_cal_arm's running check matched its own shell; fixed in dialogue 7adc0365 and rerun as T9562c (done 03:57Z).
- Still to come: Mon 4 Jan 12:00Z timer re-check; Tue 5 Jan live reads at 14:35Z and 15:05Z; recording to `dialogue/from_agent/pkarbs/PK-REC-5JAN-20270105/` by 15:45Z.

Full Prime output (timer list, unit text) below, source `dialogue/from_agent/it/PK-REC-5JAN-20261230.md` on trading-test `dialogue`.

---

# PK-REC-5JAN T9562c 2026-12-30T03:47:21Z (UTC)

Row T9562 PK-REC-5JAN: ISM Manufacturing and JOLTS both 10:00 US Eastern on 5 Jan 2027 (EST, UTC-5) = 15:00:00Z. Window 14:30..15:30Z.

- Events: ism-manufacturing-pmi-december-2026 event 1495787, 10 open markets, 20 tokens; jolts-job-openings-november-2026 event 1495798, 8 open markets, 16 tokens. Total 18 markets, 36 tokens (2 per market).
- New unit: pkmacro-20270105t1500-e-30.timer / pkmacro-20270105t1500-e-30.service. BOOK_LEVELS 999, DEEP_MS 0, floor 2 GB, cap 0.5 GB, MemoryMax 300M.
- Timer state: ActiveState=active ; UnitFileState=enabled ; NextElapseUSecRealtime=Tue 2027-01-05 14:20:00 UTC
- Retired placeholders: pkmacro-20270105t0600-x-30: timer disabled, unit files removed, data folders untouched ; pkmacro-20270105t0800-x-30: timer disabled, unit files removed, data folders untouched
- Placeholder unit files still on disk (should be none): ls: cannot access '/etc/systemd/system/pkmacro-20270105t0[68]00-x-30.*': No such file or directory
- Recorder already running for these slugs now: 3934534 bash -c pgrep -af pm_event_books.js | grep -E 'ism-manufacturing|jolts-job' | cut -c1-160

## systemctl list-timers --all pkmacro-*
```
NEXT                                    LEFT LAST                                    PASSED UNIT                               ACTIVATES
Wed 2026-12-30 22:49:00 UTC              18h -                                            - pkmacro-20261231t1659-w-1080.timer pkmacro-20261231t1659-w-1080.service
Thu 2026-12-31 15:19:00 UTC        1 day 11h -                                            - pkmacro-20261231t1559-x-30.timer   pkmacro-20261231t1559-x-30.service
Thu 2026-12-31 17:19:00 UTC        1 day 13h -                                            - pkmacro-20261231t1759-x-30.timer   pkmacro-20261231t1759-x-30.service
Fri 2027-01-01 23:50:00 UTC           2 days -                                            - pkmacro-20270102t0030-e-30.timer   pkmacro-20270102t0030-e-30.service
Tue 2027-01-05 14:20:00 UTC           6 days -                                            - pkmacro-20270105t1500-e-30.timer   pkmacro-20270105t1500-e-30.service
Thu 2027-01-07 14:20:00 UTC     1 week 1 day -                                            - pkmacro-20270107t1500-x-30.timer   pkmacro-20270107t1500-x-30.service
Thu 2027-01-07 17:50:00 UTC     1 week 1 day -                                            - pkmacro-20270108t1200-e-1080.timer pkmacro-20270108t1200-e-1080.service
Thu 2027-01-07 22:49:00 UTC     1 week 1 day -                                            - pkmacro-20270108t1659-w-1080.timer pkmacro-20270108t1659-w-1080.service
Fri 2027-01-08 00:50:00 UTC     1 week 1 day -                                            - pkmacro-20270108t0130-x-30.timer   pkmacro-20270108t0130-x-30.service
Fri 2027-01-08 12:50:00 UTC    1 week 2 days -                                            - pkmacro-20270108t1330-e-30.timer   pkmacro-20270108t1330-e-30.service
Fri 2027-01-08 12:50:00 UTC    1 week 2 days -                                            - pkmacro-20270108t1330-x-30.timer   pkmacro-20270108t1330-x-30.service
Sat 2027-01-09 22:49:00 UTC    1 week 3 days -                                            - pkmacro-20270110t1659-w-1080.timer pkmacro-20270110t1659-w-1080.service
Mon 2027-01-11 22:49:00 UTC    1 week 5 days -                                            - pkmacro-20270112t1659-w-1080.timer pkmacro-20270112t1659-w-1080.service
Tue 2027-01-12 22:20:00 UTC    1 week 6 days -                                            - pkmacro-20270112t2300-x-30.timer   pkmacro-20270112t2300-x-30.service
Wed 2027-01-13 12:50:00 UTC   2 weeks 0 days -                                            - pkmacro-20270113t1330-e-30.timer   pkmacro-20270113t1330-e-30.service
Wed 2027-01-13 17:50:00 UTC   2 weeks 0 days -                                            - pkmacro-20270114t1200-w-1080.timer pkmacro-20270114t1200-w-1080.service
Wed 2027-01-13 22:49:00 UTC   2 weeks 0 days -                                            - pkmacro-20270114t1659-w-1080.timer pkmacro-20270114t1659-w-1080.service
Thu 2027-01-14 18:20:00 UTC    2 weeks 1 day -                                            - pkmacro-20270114t1900-x-30.timer   pkmacro-20270114t1900-x-30.service
Sun 2027-01-17 17:50:00 UTC   2 weeks 4 days -                                            - pkmacro-20270118t1200-e-1080.timer pkmacro-20270118t1200-e-1080.service
Sun 2027-01-17 17:50:00 UTC   2 weeks 4 days -                                            - pkmacro-20270118t1200-w-1080.timer pkmacro-20270118t1200-w-1080.service
Sun 2027-01-17 22:49:00 UTC   2 weeks 4 days -                                            - pkmacro-20270118t1659-w-1080.timer pkmacro-20270118t1659-w-1080.service
Mon 2027-01-18 22:49:00 UTC   2 weeks 5 days -                                            - pkmacro-20270119t1659-w-1080.timer pkmacro-20270119t1659-w-1080.service
Tue 2027-01-19 17:50:00 UTC   2 weeks 6 days -                                            - pkmacro-20270120t1200-e-1080.timer pkmacro-20270120t1200-e-1080.service
Tue 2027-01-19 22:49:00 UTC   2 weeks 6 days -                                            - pkmacro-20270120t1659-w-1080.timer pkmacro-20270120t1659-w-1080.service
Wed 2027-01-20 05:50:00 UTC   3 weeks 0 days -                                            - pkmacro-20270121t0000-w-1080.timer pkmacro-20270121t0000-w-1080.service
Tue 2027-01-26 17:49:00 UTC   3 weeks 6 days -                                            - pkmacro-20270127t1159-w-1080.timer pkmacro-20270127t1159-w-1080.service
Tue 2027-01-26 22:49:00 UTC   3 weeks 6 days -                                            - pkmacro-20270127t1659-w-1080.timer pkmacro-20270127t1659-w-1080.service
Wed 2027-01-27 17:50:00 UTC   4 weeks 0 days -                                            - pkmacro-20270128t1200-w-1080.timer pkmacro-20270128t1200-w-1080.service
Wed 2027-01-27 22:49:00 UTC   4 weeks 0 days -                                            - pkmacro-20270128t1659-w-1080.timer pkmacro-20270128t1659-w-1080.service
Thu 2027-01-28 05:50:00 UTC    4 weeks 1 day -                                            - pkmacro-20270129t0000-w-1080.timer pkmacro-20270129t0000-w-1080.service
Thu 2027-01-28 12:50:00 UTC    4 weeks 1 day -                                            - pkmacro-20270128t1330-x-30.timer   pkmacro-20270128t1330-x-30.service
Fri 2027-01-29 11:50:00 UTC   4 weeks 2 days -                                            - pkmacro-20270129t1230-x-30.timer   pkmacro-20270129t1230-x-30.service
Fri 2027-01-29 22:49:00 UTC   1 month 0 days -                                            - pkmacro-20270130t1659-w-1080.timer pkmacro-20270130t1659-w-1080.service
Sat 2027-01-30 22:49:00 UTC    1 month 1 day -                                            - pkmacro-20270131t1659-w-1080.timer pkmacro-20270131t1659-w-1080.service
Wed 2027-02-03 17:49:00 UTC   1 month 5 days -                                            - pkmacro-20270204t1159-w-1080.timer pkmacro-20270204t1159-w-1080.service
Wed 2027-02-03 22:20:00 UTC   1 month 5 days -                                            - pkmacro-20270203t2300-x-30.timer   pkmacro-20270203t2300-x-30.service
Fri 2027-02-05 22:20:00 UTC   1 month 7 days -                                            - pkmacro-20270205t2300-x-30.timer   pkmacro-20270205t2300-x-30.service
Wed 2027-02-10 17:49:00 UTC  1 month 12 days -                                            - pkmacro-20270211t1159-w-1080.timer pkmacro-20270211t1159-w-1080.service
Wed 2027-02-10 17:50:00 UTC  1 month 12 days -                                            - pkmacro-20270211t1200-w-1080.timer pkmacro-20270211t1200-w-1080.service
Thu 2027-02-11 17:49:00 UTC  1 month 13 days -                                            - pkmacro-20270212t1159-w-1080.timer pkmacro-20270212t1159-w-1080.service
Thu 2027-02-11 22:49:00 UTC  1 month 13 days -                                            - pkmacro-20270212t1659-w-1080.timer pkmacro-20270212t1659-w-1080.service
Sun 2027-02-14 22:49:00 UTC  1 month 16 days -                                            - pkmacro-20270215t1659-w-1080.timer pkmacro-20270215t1659-w-1080.service
Thu 2027-02-18 22:20:00 UTC  1 month 20 days -                                            - pkmacro-20270218t2300-x-30.timer   pkmacro-20270218t2300-x-30.service
Wed 2027-02-24 22:49:00 UTC  1 month 26 days -                                            - pkmacro-20270225t1659-w-1080.timer pkmacro-20270225t1659-w-1080.service
Thu 2027-02-25 22:20:00 UTC  1 month 27 days -                                            - pkmacro-20270225t2300-x-30.timer   pkmacro-20270225t2300-x-30.service
Fri 2027-02-26 22:20:00 UTC  1 month 28 days -                                            - pkmacro-20270226t2300-x-30.timer   pkmacro-20270226t2300-x-30.service
Sat 2027-02-27 22:49:00 UTC  1 month 29 days -                                            - pkmacro-20270228t1659-w-1080.timer pkmacro-20270228t1659-w-1080.service
Sun 2027-02-28 17:50:00 UTC  1 month 30 days -                                            - pkmacro-20270301t1200-w-1080.timer pkmacro-20270301t1200-w-1080.service
Wed 2027-03-03 22:20:00 UTC  2 months 2 days -                                            - pkmacro-20270303t2300-x-30.timer   pkmacro-20270303t2300-x-30.service
Tue 2027-03-16 17:49:00 UTC 2 months 15 days -                                            - pkmacro-20270317t1159-w-1080.timer pkmacro-20270317t1159-w-1080.service
Tue 2027-03-16 21:49:00 UTC 2 months 15 days -                                            - pkmacro-20270317t1559-w-1080.timer pkmacro-20270317t1559-w-1080.service
Wed 2027-03-17 17:49:00 UTC 2 months 16 days -                                            - pkmacro-20270318t1159-w-1080.timer pkmacro-20270318t1159-w-1080.service
Thu 2027-03-18 17:49:00 UTC 2 months 17 days -                                            - pkmacro-20270319t1159-w-1080.timer pkmacro-20270319t1159-w-1080.service
Tue 2027-03-30 21:49:00 UTC 2 months 29 days -                                            - pkmacro-20270331t1559-w-1080.timer pkmacro-20270331t1559-w-1080.service
Thu 2027-04-01 22:20:00 UTC   3 months 1 day -                                            - pkmacro-20270401t2300-x-30.timer   pkmacro-20270401t2300-x-30.service
Tue 2027-04-27 17:49:00 UTC 3 months 27 days -                                            - pkmacro-20270428t1159-w-1080.timer pkmacro-20270428t1159-w-1080.service
Wed 2027-04-28 17:49:00 UTC 3 months 28 days -                                            - pkmacro-20270429t1159-w-1080.timer pkmacro-20270429t1159-w-1080.service
Thu 2027-04-29 17:49:00 UTC 3 months 29 days -                                            - pkmacro-20270430t1159-w-1080.timer pkmacro-20270430t1159-w-1080.service
Thu 2027-04-29 21:49:00 UTC 3 months 29 days -                                            - pkmacro-20270430t1559-w-1080.timer pkmacro-20270430t1559-w-1080.service
Wed 2027-05-05 22:20:00 UTC  4 months 5 days -                                            - pkmacro-20270505t2300-x-30.timer   pkmacro-20270505t2300-x-30.service
Fri 2027-05-14 22:20:00 UTC 4 months 14 days -                                            - pkmacro-20270514t2300-x-30.timer   pkmacro-20270514t2300-x-30.service
Tue 2027-06-08 17:49:00 UTC  5 months 8 days -                                            - pkmacro-20270609t1159-w-1080.timer pkmacro-20270609t1159-w-1080.service
Tue 2027-06-29 21:49:00 UTC 5 months 29 days -                                            - pkmacro-20270630t1559-w-1080.timer pkmacro-20270630t1559-w-1080.service
Thu 2027-12-30 22:49:00 UTC  1 year 0 months -                                            - pkmacro-20271231t1659-w-1080.timer pkmacro-20271231t1659-w-1080.service
Fri 2028-02-25 22:20:00 UTC   1 year 1 month -                                            - pkmacro-20280225t2300-x-30.timer   pkmacro-20280225t2300-x-30.service
Thu 2028-03-16 22:20:00 UTC  1 year 2 months -                                            - pkmacro-20280316t2300-x-30.timer   pkmacro-20280316t2300-x-30.service
Thu 2028-03-30 21:49:00 UTC  1 year 3 months -                                            - pkmacro-20280331t1559-w-1080.timer pkmacro-20280331t1559-w-1080.service
Fri 2029-02-23 22:20:00 UTC  2 years 1 month -                                            - pkmacro-20290223t2300-x-30.timer   pkmacro-20290223t2300-x-30.service
-                                          - Tue 2026-12-15 11:20:00 UTC 2 weeks 0 days ago pkmacro-20261215t1330-e-120.timer  pkmacro-20261215t1330-e-120.service
-                                          - Tue 2026-12-15 21:20:00 UTC 2 weeks 0 days ago pkmacro-20261215t2300-e-90.timer   pkmacro-20261215t2300-e-90.service
-                                          - Wed 2026-12-16 05:20:00 UTC  1 week 6 days ago pkmacro-20261216t0700-e-90.timer   pkmacro-20261216t0700-e-90.service
-                                          - Thu 2026-12-17 10:20:00 UTC  1 week 5 days ago pkmacro-20261217t1200-e-90.timer   pkmacro-20261217t1200-e-90.service
-                                          - Thu 2026-12-17 11:35:00 UTC  1 week 5 days ago pkmacro-20261217t1315-e-90.timer   pkmacro-20261217t1315-e-90.service
-                                          - Thu 2026-12-17 17:20:00 UTC  1 week 5 days ago pkmacro-20261217t1900-e-90.timer   pkmacro-20261217t1900-e-90.service
-                                          - Thu 2026-12-17 18:50:00 UTC  1 week 5 days ago pkmacro-20261217t2200-e-180.timer  pkmacro-20261217t2200-e-180.service
-                                          - Fri 2026-12-18 08:50:00 UTC  1 week 4 days ago pkmacro-20261218t1030-e-90.timer   pkmacro-20261218t1030-e-90.service
-                                          - Tue 2026-12-22 17:50:00 UTC  1 week 0 days ago pkmacro-20261223t1200-w-1080.timer pkmacro-20261223t1200-w-1080.service
-                                          - Wed 2026-12-23 11:50:00 UTC         6 days ago pkmacro-20261223t1230-x-30.timer   pkmacro-20261223t1230-x-30.service
-                                          - Wed 2026-12-23 12:50:00 UTC         6 days ago pkmacro-20261223t1330-x-30.timer   pkmacro-20261223t1330-x-30.service
-                                          - Wed 2026-12-23 13:50:00 UTC         6 days ago pkmacro-20261223t1430-x-30.timer   pkmacro-20261223t1430-x-30.service
-                                          - Wed 2026-12-23 22:20:00 UTC         6 days ago pkmacro-20261223t2300-x-30.timer   pkmacro-20261223t2300-x-30.service
-                                          - Wed 2026-12-23 17:50:00 UTC         6 days ago pkmacro-20261224t1200-w-1080.timer pkmacro-20261224t1200-w-1080.service

82 timers listed.
```

## systemctl cat
```
# /etc/systemd/system/pkmacro-20270105t1500-e-30.service
[Unit]
Description=PK-REC-MACRO-1 book recorder 2027-01-05T15:00:00Z kind E (2 events, data only)
[Service]
Type=simple
Nice=15
CPUWeight=10
IOWeight=10
MemoryMax=300M
MemoryHigh=250M
RuntimeMaxSec=5700
WorkingDirectory=/mnt/HC_Volume_107257520/pkarbs/pmevent
Environment=PRE_MIN=30 POST_MIN=30 BOOK_LEVELS=999 DEEP_MS=0
ExecCondition=/mnt/HC_Volume_107257520/pk-macro/memgate.sh pkmacro-20270105t1500-e-30
ExecStartPre=-/bin/sh -c 'mkdir -p /mnt/HC_Volume_107257520/pk-macro/20270105T1500Z-E-ism-manufacturing-pmi-december-2026.pre && /usr/local/bin/node /mnt/HC_Volume_107257520/pkarbs/pmevent/pm_event_books.js /mnt/HC_Volume_107257520/pk-macro/20270105T1500Z-E-ism-manufacturing-pmi-december-2026.pre 2027-01-05T15:00:00Z ism-manufacturing-pmi-december-2026,jolts-job-openings-november-2026 2 0.02 preflight 60 >> /mnt/HC_Volume_107257520/pk-macro/20270105T1500Z-E-ism-manufacturing-pmi-december-2026.pre/preflight.out 2>&1'
ExecStart=/usr/local/bin/node /mnt/HC_Volume_107257520/pkarbs/pmevent/pm_event_books.js /mnt/HC_Volume_107257520/pk-macro/20270105T1500Z-E-ism-manufacturing-pmi-december-2026 2027-01-05T15:00:00Z ism-manufacturing-pmi-december-2026,jolts-job-openings-november-2026 2 0.5

# /etc/systemd/system/pkmacro-20270105t1500-e-30.timer
[Unit]
Description=Start PK-REC-MACRO-1 recorder 2027-01-05T15:00:00Z 10 min before its window
[Timer]
OnCalendar=2027-01-05 14:20:00 UTC
Persistent=true
AccuracySec=5s
[Install]
WantedBy=timers.target
```
