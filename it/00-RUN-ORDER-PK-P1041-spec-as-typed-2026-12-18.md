SPEC GATE HEADER (spec id: PK-P1041-REPLAY-2, date 18 Dec 2026, author PK arbs thread, Claude Sonnet 5.5; REPLACES the 17 Dec order PK-P1041-REPLAY-1, which named the WRONG script; confidence 8/10)
- G1 no look-ahead: YES. R from Gamma endDate (or --release), entry = first YES row at or after R+300 s (at most 120 s late), outcome used only to score (spec test).
- G2 executable: YES. Own YES ask ladder in [0.03, 0.50), $200 cap, $2,000/day cap, per-market secondsDelay, fee rate x p x (1-p) per level.
- G3 enough data: NO, stated: P121 books 46 to 47 markets, 24 Nov to 17 Dec. Public tape at the same band gave 13 trades (PK-017), so n is expected under 20. The run can only reject or keep alive.
- G4 register: PK-017, PK-027 (corrected), PK-030.

Goal: find and build automated, un-publicised edges to $500/day, paper only until proven.
Where we stand: P1041 report-window has NOT been replayed as specified on recorded books. The 17 Dec run (P1913) used it/earnings_beat_replay.py, which buys the first minute with ask under 0.50 (no 0.03 floor, no R+300 s). That was my error in order PK-P1041-REPLAY-1. Its -77.4% per $ on 13 trades is not P1041.
Matters most: run the right script, and paste back EVERY trade line and the full header of each output.

Spec as typed (reviewer/pkarbs/p1041-report-window/SPEC-P1041-report-window-pickoff-2026-12-14.md, script commit 989a533c4c): buy YES at the first recorded row at or after R+300 s if the YES ask is in [0.03, 0.50). Parameters: scope P121 books, resolved markets: as typed. Entry R+300 s, band [0.03,0.50): as typed. Cap $200, day cap $2,000, paper/live 1.4: as typed. Sweep delta 60, 300, 900, 3600: as typed. Control R-86,400 s: as typed.

```
cd <checkout of pkarbs reviewer at the commit holding this file>/reviewer/pkarbs/p1041-report-window
python3 -I test_report_window_replay.py        # expect "20 checks passed"
B=/mnt/HC_Volume_107257520/pkarbs/mentions/ws-paper/earnings_beat/books.jsonl
wc -l $B; python3 -I -c "import json;r=[json.loads(l) for l in open('$B')];print(min(x['t'] for x in r),max(x['t'] for x in r),len({x['cond'] for x in r}))"
python3 -I report_window_replay.py --books $B --fetch /tmp/rw_outcomes.json
for D in 60 300 900 3600; do python3 -I report_window_replay.py --books $B --outcomes /tmp/rw_outcomes.json --delta $D > /tmp/rw_d$D.txt; done
```
Paste back into it/ on the reviewer branch: the COMPLETE four files (all header lines and every trade line, not the first 14), plus the wc and min/max lines. Also paste, from the old run, the complete eb_first_h0.txt (13 trade lines) and tell me whether eb_first_h0, eb_first_h60 and eb_cut24_h0 were reused from an earlier run on a shorter books file (their span is 8.9 days, the others 22.8). Units: n trades, % per $ and $ per trade, early and late half, period.
