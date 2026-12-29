# IT ROW PK-REC-5JAN (29 Dec 2026 ~15:00Z, PK thread): move the 5 Jan recorder timers to the real print time and confirm probe Part C is live
IT RUNS THIS ROW, LANES SKIP THIS ROW, READ ONLY recorder, no orders, no keys, no model. Authority: Nick 29 Dec 14:49Z via Duet, "Yes, fix timers first" (approves PK plan plans/PLAN-score-next-caught-release-2026-12-29.md, quoted verbatim in it/ copy below).
Goal fit: the only release with a timed print and a full-depth recorder before 8 Jan is 5 Jan 15:00:00Z; the armed units sit at placeholder times and would miss it.

## What is wrong (from dialogue/from_agent/pkarbs/PK-R6-PKMACRO-20261227.txt, read 27 Dec 10:27Z, from git; Prime itself UNVERIFIED)
- pkmacro-20270105t0600-x-30 (timer 05:20Z) and pkmacro-20270105t0800-x-30 (timer 07:20Z) were armed from Gamma endDate (06:00Z ISM, 08:00Z JOLTS). Both releases print at 15:00:00Z by their market rules. These units cover the wrong hour.

## Corrected times (UTC)
| event | id | markets | R | record from | record to |
|---|---|---|---|---|---|
| ISM Manufacturing PMI Dec | 1495787 | 10 | 5 Jan 2027 15:00:00Z | 14:30:00Z | 15:30:00Z |
| JOLTS Job Openings Nov | 1495798 | 8 | 5 Jan 2027 15:00:00Z | 14:30:00Z | 15:30:00Z |
Both tokens (YES and NO) of every market, BOOK_LEVELS=999, DEEP_MS=0, receive time in ms, each market's seconds_delay, as for PCE 23 Dec. Margin: 30 min either side of R (a 15:00Z print can come late; stop only at 15:30Z).

## Steps for IT (read-only)
1. Remove or leave dead the two placeholder timers (do not delete data); create one recorder unit starting 14:20:00Z on 5 Jan for both events (starts 10 min before the window so the first row is on disk by 14:30:00Z). Name it pkmacro-20270105t1500-x-30 or the IT convention.
2. By Wed 30 Dec 12:00Z, write it/IT-REPLY-PK-REC-5JAN.md with: `systemctl list-timers 'pkmacro-*' --no-pager` (full text), the new unit name and its next-elapse time, and the event ids and token count it loaded.
3. Confirm probe Part C (it/PK-LAT-PROBE-2-APPROVED-2026-12-27.md) is this same recorder (not a second one). Part C and this row must not both write the same folder.
4. LIVE READ (so "running" is evidence, not a claim): on Tue 5 Jan at 14:35Z and again at 15:05Z, read and paste: the recorder pid (`pgrep -af` or `systemctl show -p MainPID`), the output folder, `stat` size and mtime of the book file twice, 60 s apart (file must grow), and the newest row's receive time. If it is not growing at 14:35Z, say so in the same hour and restart it; do not wait for 15:05Z.
5. Commit the recording to dialogue from_agent/pkarbs/ by 5 Jan 15:45Z (PK scores within 6 h of it).

## Due
- 30 Dec 12:00Z: step 2 reply. 4 Jan 12:00Z: unit confirmed in list-timers again. 5 Jan 14:35Z and 15:05Z: live reads. 5 Jan 15:45Z: recording committed.
## Not part of this row
Print-to-us poller is row T9415 (R7). Probe Part B (one order) is T9414. Nothing here sends an order.
