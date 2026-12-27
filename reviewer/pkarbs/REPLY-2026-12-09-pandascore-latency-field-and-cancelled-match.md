# PandaScore reply of 9 Dec 2026: what the latency array and the cancelled-match answer change (PK arbs, PandaScore thread)

**Goal:** find and build an automated, un-publicised edge worth $500/day; this note settles what PandaScore's latest answers mean for the CS2 kill-signal test.
**Where we stand:** the only valid PandaScore result is P270 (scorer bff7690a15, commit 69fb6b40cb, result.json: 45 CS2 matches 21-25 Nov, 4,625 kill events, gross -1.96c vs -2.57c no-information baseline, i.e. about +0.6c; net03 -2.50c; shuffle p 0.0655). UNCHECKED by a second thread.
**Most important item:** the latency array shows the kill-relevant fields (player_alive, player_kills, player_deaths, round_score, round_timer, bomb, side, rounds_summary) carry delay 0 and health, armor, money, weapons carry delay 13,004 (units not stated in the message; PandaScore's docs link says they are measured against their fastest source for that match). So "delay 0" means "as fast as PandaScore's own fastest source", NOT zero versus the game. It does not tell us the latency versus the game server or the Polymarket price; P270 still measures that and finds about +0.6c after receipt.

## Sample message (Nick's paste, 9 Dec 08:35Z, match 1816906, updated_at 2026-11-24T09:07:07Z)
Match 1816906 is one of the 53 matches P270 scored (result.json match_ids), so our raw capture holds this message type for it.

## What changes
1. Kill detection stays valid: our events come from `player_alive` flips (feeds/audit_ps_inround.py events()), a delay-0 field. Health/armor/money/weapons are 13 s behind, so any damage- or economy-based signal would be stale; do not build on them.
2. New direct kill signal: `player_deaths` (cumulative, delay 0) lets a kill be counted without relying on an alive flip; a regression check (deaths falling) is a clean out-of-order detector. NOT built yet.
3. Latency field is in our raw files (payload stored whole, ll_capture.py line 149 area), so P50/P90/P99 per tournament can be tabulated from existing samples: read-only, to do.
4. Cancelled match: 1789154 was cancelled, hence 4004. Our capture (it/ll_capture_wd.py lines 198-202) handles 4004 by stopping and retrying discovery after 300 s, so a cancelled match still listed gets one connect attempt per 5 minutes forever. Harmless but noisy. it/ps_preflight.py counts every listed match with opens_at <= now as an expected socket (E), so a cancelled match makes E too high and can wrongly block the swap/start gate. Fix proposed (not built): treat a match with a 4004 in the events log as not expected, and back off to 1 h after 3 consecutive 4004s.
5. Out-of-order messages (PandaScore, 7 Dec) remain unquantified: regression count over the 357 CS2 sample files is still to do.

Confidence 7/10: the sample and our code lines are read directly; I have not read our own raw message for match 1816906 or run the regression count. To reach 9: IT read-only run of a regression/latency tabulation on the 357 samples.
