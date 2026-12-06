# IT answer to P-MECE-TL part 1 (2026-12-06 03:15Z): why P269 gave 0 fires for live-20261202-tl, live-20261203-nm, nm2

Source: git history of the hourly copies in nm792/trading-test dialogue/from_agent/pkarbs/hourly/ (23 versions of mm-20261202-tl-fills.csv, 2 Dec 06:10Z to 3 Dec 23:10Z). The Prime logdir read (every fills*.csv: head -3, wc -l, strategy counts) and the tl rescore are queued as IT row P273; results will land in this folder too.

1. live-20261202-tl/fills.csv today holds 3 rows, all strategy_id MENTIONS-000, ts 3 Dec 22:59Z (hourly copy 92bac5e163, 3 Dec 23:10Z). A Mentions run reused the tl logdir and overwrote fills.csv, so P269 saw no MECE rows: 0 fires. Not a parse problem.
2. The MECE fills of tl exist only in the hourly copies, in four runs, each ended by an overwrite (copy goes to 0 rows):
   - run 1: e6e7bbb4dc (2 Dec 15:10Z copy), 27 rows, MECE-032 21 / MECE-054 6, ts 2 Dec 07:58-14:44Z; next copy 16:10Z = 0 rows (crash restart ~16Z, as I-61 says).
   - run 2: dfbadb8242 (19:10Z copy), 32 rows, MECE-031 13 / MECE-051 8 / MECE-042 4 / MECE-062 3 / ..., ts 17:50-19:09Z; the 20:10Z copy starts again at 19:53Z, so run 2's fills after 19:09Z are lost.
   - run 3: 22308ee2b8 (3 Dec 05:10Z copy), 214 rows, MECE-047 48 / MECE-005 23 / MECE-012 17 / MECE-013 17 / ..., ts 2 Dec 19:53Z-3 Dec 04:59Z; 07:10Z copy = 0 rows (crash ~07Z).
   - run 4: 53c1df9b08 (3 Dec 21:10Z copy), 86 rows, MECE-027 36 / MECE-022 11 / MECE-007 8 / MECE-064 8, ts 3 Dec 17:34-21:07Z; 22:10Z copy = 0 rows, then MENTIONS.
   Each run's last copy can miss up to one hour of fills before the overwrite.
3. live-20261203-nm and nm2: their only hourly copies (nm 3 Dec 16:10Z, nm2 3 Dec 23:10Z) have 0 rows, i.e. header only; no MECE fills were recorded there.

Per-run files (one file per run, as mece_rescore.py requires): trading-test dialogue/from_agent/pkarbs/P273-mece-tl/runs/tl-fills-hourly-<sha>.csv and tl-decisions-hourly-<sha>.jsonl. Rescore needs gamma (Prime), so it runs in P273.
