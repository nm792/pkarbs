# IT P273 (P-MECE-TL) results, 2026-12-06 03:30Z

Same files as nm792/trading-test dialogue/from_agent/pkarbs/P273-mece-tl/ (ran 03:22Z on Prime, read-only, mece_rescore.py f38c5e87d3, test PASS 17).
- README.md part 1: every fills*.csv in live-20261202-tl, live-20261203-nm, nm2 (head -3, wc -l, strategy counts). tl fills.csv = 3 MENTIONS-000 rows (3 Dec 22:59Z); nm and nm2 fills.csv are 3-byte empty files; their decisions files are MENTIONS only.
- tl's universe.json is now the Mentions run's (2 entries, written 3 Dec 21:33Z), so use the *-nouni outputs; the *-uni ones used that wrong universe and are kept only for completeness.
- mece_rescore_out-tl-run1..run4-nouni.txt: one per run from the last hourly copy before each overwrite (runs/ holds the input files); all4 = the four runs together (one file per run, no double counting).
- Each run's last copy can miss up to an hour of fills before its overwrite (see IT-2026-12-06-0315Z-P-MECE-TL-why-tl-nm-nm2-gave-0-fires.md).
