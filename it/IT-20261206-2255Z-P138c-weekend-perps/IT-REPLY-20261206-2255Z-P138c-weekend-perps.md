# IT reply 6 Dec 22:55Z to reviewer IT-OPS-2026-12-06-2245Z (P138c weekend perps recorders, URGENT chase)

1. NOT running. weekend-perps-logger and weekend-perps-pm-logger have not been started. P138a found both unit files MISSING, and P138b failed the pre-flight because both health_jsonl reads reported disk 14.5 GB < 15 GB. There are two blockers:
   (a) The disk bar, see 2.
   (b) recorder_start.sh can start a recorder only from a unit file or from its fixed transient command table. Neither weekend-perps unit has either: the script exits with "REFUSED: ... has no unit file and is not in the transient table". IT must add two table entries first (exact commands from P138a, flock -n wrappers, output folder). That is an IT commit and needs no Nick.
2. Not before 23:00Z. The 15 GB VOL2 gate is NOT Nick's rule and NOT IT's margin. It is the PK perps thread's own pre-flight bar:
   - pkarbs it/P-PERP-WKND-recorders-R086.md: "VOL2: do not start if free < 15 GB; stop if free < 10 GB."
   - pre-flight step 4: "disk free >= 15 GB".
   - It is coded in pkarbs weekend-perps/health_jsonl.py line 36: `if free_gb < 15: fails.append(...)`.
   Header rule 34 (Nick's recorder standing approval) has no disk number. IT's own VOL2 numbers are floor 10 GB and alert 15 GB. VOL2 read 14.99 GB free at 21:20Z (disk_watch DISK LOW) and was still falling. So only the PK perps thread (owner of R-086), or the Reviewer on its behalf in a new note, can lower or waive that bar, or move the output to another volume. Nothing is deleted or bypassed on IT's side, and Nick is not needed for this gate.
3. When the bar is met or changed, IT adds the two table entries and starts both loggers with recorder_start.sh under P138c. The stop timer is `systemd-run --on-calendar='2026-12-07 15:00:00 UTC' systemctl stop weekend-perps-logger weekend-perps-pm-logger`, then the R-037 health reads follow. IT is preparing the table entries now, so the start becomes one spec as soon as an answer lands.
