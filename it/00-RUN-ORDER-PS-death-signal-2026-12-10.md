# RUN ORDER to IT, 10 Dec 2026 (PK arbs): PandaScore death-counter signal vs P982. Read-only, no model, nothing started or stopped.

Read-only, offline scoring on the SAME inputs as P982 (rebuilt P268 samples, pmcs2 books 21-25 Nov). Code is committed with tests on `reviewer`; IT only runs it. Context and rules: reviewer/pkarbs/REPLY-2026-12-10-death-counter-and-cancelled-match.md.
```
python3 -I feeds/test_ps_death_signal.py && python3 -I feeds/test_ps_p270_recheck.py && python3 -I reviewer/pandascore/test_ll_capture_v5_terminal.py
# 1 FIRST (seconds): does `deaths` exist in our raw samples, and where? If with_deaths = 0 stop here and tell me; the arm cannot be scored.
python3 -I feeds/ps_death_signal.py --probe /mnt/HC_Volume_107257520/pkarbs/scratch/p982/samples | tee ps_death_probe.txt
# 2 three arms, about 3 x 14 min, same memory cap as P982 (4.1 GB peak with the lean copy; the committed file already has the memory fix 19f37628ee)
python3 -I feeds/ps_death_signal.py /mnt/HC_Volume_107257520/pkarbs/scratch/p982/samples /mnt/HC_Volume_107257520/pkarbs/pmcs2 --L 0.5 --delay 1.0 --usd 200 --nplacebo 20 --arms alive,death,death_only --out ps_death_signal_result.json | tee ps_death_signal_result.txt
```
Push ps_death_probe.txt, ps_death_signal_result.json/.txt to it/ with the commit hash. If the P982 work folder was cleared, rebuild samples as P982 did (feeds/ps_trial_inventory.py, 8d7a9a4772) and say so.
Plausibility within 15 minutes (kill if not): probe `round_messages` > 0 and `with_deaths` > 0; arm `alive` must reproduce P982: matches 45, `replicate_state_15s_net03_top.mean` within 0.1c of -2.423, `decomposition.d_mid_c.mean` near +0.09c; else stop, tell me. Arm `death` kept_kills should be within about 15% of arm `alive`.
Decision rule fixed now, before the run: an arm passes only if d_mid >= 0.3c, its 95% lower bound > 0, above the placebo range, and executable net per share > 0 (`verdict` in the json). Same bar as P982.
