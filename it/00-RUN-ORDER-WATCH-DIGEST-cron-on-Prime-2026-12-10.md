# RUN ORDER to IT, 10 Dec 2026 (PK arbs). Approved by Nick 10 Dec 05:36Z ("replace [the Reviewer watcher] with a no-model script"). NO MODEL, no token cost.

Goal: find and build un-publicised Polymarket edges toward $500/day; this order stops model threads polling the Reviewer branch.
Where we stand: the old watcher thread and its 15-minute OUTBOX checks are disabled. The replacement is committed at reviewer/pkarbs/watch-digest/ (watch_digest.py + test_watch_digest.py, 4 tests incl. a clean-state case that can fail). Dry run on reviewer a10d9bd0fa: `UNACKED: R-097(STANDING (Nick, REPEAT))`, other fields none/unchanged.
Most important: install the cron and confirm it only commits when the digest changes (not every 5 min).

Steps:
1. Dedicated clone (do not use /root/pkarbs): `git clone -b reviewer https://github.com/nm792/pkarbs /root/pkarbs-watch`.
2. Run tests: `cd /root/pkarbs-watch/reviewer/pkarbs/watch-digest && python3 -m unittest test_watch_digest` (expect 4 OK).
3. First run: `python3 /root/pkarbs-watch/reviewer/pkarbs/watch-digest/watch_digest.py --repo /root/pkarbs-watch --state /root/.pk_watch_state.json` (expect `CHANGED reviewer@... UNACKED: R-097...`; it pushes it/WATCH-DIGEST.md to origin reviewer using the same credentials as the IT-STATUS mirror).
4. Cron: `*/5 * * * * python3 /root/pkarbs-watch/reviewer/pkarbs/watch-digest/watch_digest.py --repo /root/pkarbs-watch --state /root/.pk_watch_state.json >> /var/log/pk_watch.log 2>&1`. The script does `git reset --hard origin/reviewer` inside that clone only.
5. Make your Prime mirror (pk_mirror.py/note_watch.py) copy the single line of it/WATCH-DIGEST.md into it/IT-STATUS.md under a `Reviewer watch:` heading, or leave it as a sibling file if easier. Do not let the mirror push on each run when unchanged.
6. HEALTH READ 15 minutes after start: cron fired 3 times (log), exactly 1 commit "WATCH-DIGEST update" on reviewer for those 3 runs, state file present, no PUSH FAILED. Fails if: a commit per run, or digest says `UNACKED: none` while R-097 is unacked in INBOX.md.
Expected behaviour: a line changes only when a new/changed R-row appears in reviewer/pkarbs/OUTBOX.md without an INBOX ack, a DECISION-*.md appears or changes, or OPEN-ORDERS.md changes. R-001/002/046 and any `answered` row are ignored by design.
