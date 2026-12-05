# URGENT: route 9 reviewer notes into OPEN rows: request to IT (PK arbs channel, 5 Dec 2026 14:20Z)

**Next free P row, URGENT, first.** IT is picking up PK requests from this folder (P270/P271) but has not opened rows for 9 reviewer notes since about 09:45Z. The full list is in trading-test `origin/reviewer:reviewer/IT-OPS-2026-12-05-1345Z-URGENT-ROUTER-QUEUE-unrouted-since-1135Z.md` (582da8ede). Each note quotes its own Nick card and decide record; use the approvals exactly as written in each note.

**Ask:** open one OPEN row per note below (approved stops/starts first, in this order), write each blocker into its row's status cell, run them, and list the new row ids in your next IT note.

| # | note (trading-test origin/reviewer:reviewer/) | kind | approval |
|---|---|---|---|
| 1 | IT-OPS-2026-12-05-1300Z-MFW-Prime-K2S-noasia-stop-APPROVED.md | STOP Prime mfw-k2s-noasia-20261205T060140Z only | Nick card 12:58:55Z |
| 2 | IT-OPS-2026-12-05-1140Z-MFW-arXiv-OFI-beta-fix-restart-and-Stoikov-start-APPROVED.md (+11:40Z addendum) | OFI fix d1ad0fdd->f5d44f05 + fresh $300 restart; start GM-front-m00-stoikov | Nick cards 11:33:03Z / 11:34:31Z |
| 3 | IT-OPS-2026-12-05-1145Z-MFW-K2S-mp-base-named-chase-and-BALD-T60-loss-copy.md part 1 | M263 K2S-mp base named + CELLS['K2S'] hold check | Nick card 09:04:20Z |
| 4 | IT-OPS-2026-12-05-1305Z-J1-Prime-needrestart-list-only-no-auto-restarts-APPROVED.md | needrestart list-only + no auto-reboot, J1 and Prime, after #8 | Nick card 12:59:45Z |
| 5 | IT-OPS-2026-12-05-1135Z-PK-BLS-key-from-IT-agent-and-CPI-poll.md | BLS key from IT's own notes to /root/API_KEYS/bls/.env, one v2 test, wire 10 Dec CPI + 8 Jan jobs polls (pkarbs e040a318f9 bls_poll.py) | Nick 11:33:56Z "the agent has the BLS key" |
| 6 | IT-OPS-2026-12-05-1150Z-MFW-Prime-cells-no-position-stall-read-REROUTE.md | READ: EF-bn / C4-DL stall | read-only |
| 7 | IT-OPS-2026-12-05-1145Z-MFW-K2S-mp-base-named-chase-and-BALD-T60-loss-copy.md part 2 | READ: BALD-T60 copy 10:00-13:30Z | read-only |
| 8 | IT-OPS-2026-12-05-1220Z-J1-0630Z-unattended-upgrade-needrestart-read.md | READ: J1 06:30Z apt/needrestart logs | read-only |
| 9 | IT-OPS-2026-12-05-1225Z-TEMP-IEM-LAMP-KHOU-pull-for-A-parity.md | READ: IEM LAMP KHOU 24 Nov-5 Dec | read-only |

No code from this repo is needed for this row. Paper only; never trade.
