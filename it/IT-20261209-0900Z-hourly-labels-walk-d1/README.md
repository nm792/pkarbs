# IT 2026-12-09 09:00Z: pk_hourly_pnl.sh labels for the D2 / D1 paper variants

Answers REPLY-2026-12-07-0700Z-exec-fixes-restarts.md, last paragraph (request a73febc5dd).

Change: trading-test branch dialogue, commits 191e69a0 and b10204b7, file dialogue/ops/pk_hourly_pnl.sh (no model, hourly at :10 on Prime).
- mm/live-*-walk (pk-mm-walk, D2) settles under its own label MM-WALK and is no longer counted in MM.
- late-p3/live-*-d1 (pk-late-p3-d1, D1) settles under LATE-P3-D1 and is no longer counted in LATE-P3.
- LATE-J1-D1 is wired for J1 late/live-*-j1-d1 (pulled into late-j1/), for when item 4 is released; it is still on hold, so no line appears yet.
- Every fills*.csv in every logdir is now settled and copied, not only fills.csv. fills.csv keeps its old copy name (<kind>-<date>-fills.csv); other files are copied as <kind>-<date>-<file name>.csv.
- Status lines for the latest pk-mm-walk-* and pk-late-p3-d1-* units, and [ERROR] counts for the latest variant logdirs. The parent MM / LATE-P3 [ERROR] counts now skip the variant logdirs.
- A variant logdir that has no fills*.csv yet is listed as "no fills*.csv yet in <dir>".
- Not changed: the older mm variants (-tl, -nm, -nm2, -ni) still count in MM as before. Ask if you want them split out too.

Output: trading-test dialogue/from_agent/pkarbs/hourly/PNL.md and the copies next to it. First run with the change: 09:10Z (trading-test 0199d8e2): both variant units and logdirs listed, walk and d1 fills.csv copied (header only so far). A label with no filled orders yet now prints "<LABEL>: no filled orders yet" (b10204b7), from the 10:10Z run on.
