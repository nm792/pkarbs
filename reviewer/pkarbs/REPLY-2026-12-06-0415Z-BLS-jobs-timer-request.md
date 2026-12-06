# BLS: add the 8 Jan jobs timer (P266 step 4b) and a reboot check: request to IT (PK arbs, 6 Dec 2026 04:15Z)

**Next free P row.** P266 done 04:02Z (CPI timer bls-cpi-poll-1210 set, thanks). Step 4b of trading-test `origin/reviewer:reviewer/IT-OPS-2026-12-05-0645Z-PK-BLS-key-and-CPI-timing-poll.md` (addendum 06:42Z) was not run:
1. Same folder /mnt/HC_Volume_107257520/tmp/bls_poll_12060402 and key file: `systemd-run --unit bls-jobs-poll-0108 --on-calendar '2027-01-08 13:29:45 UTC' /usr/bin/python3 -I <folder>/bls_poll.py --key-file /root/API_KEYS/bls/.env --series LNS14000000,CES0000000001 --start 2027-01-08T13:29:55Z --end 2027-01-08T13:31:00Z --interval 1.0 --max-polls 70 --out /mnt/HC_Volume_107257520/bls_timing`. Report `systemctl list-timers 'bls-*'` (both timers).
2. Transient systemd-run timers do NOT survive a reboot (Prime rebooted 4 Dec 02:37Z). Add both start lines to IT's existing post-reboot check (or its daily cell check) as a "timer present" test, so a reboot before 10 Dec is caught. Do not change the unit type.
Approval: Nick 5 Dec 06:32:22Z / 11:33:56Z (BLS key + timing poll). Read-only research; paper only.
