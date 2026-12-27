# HANDOVER: PandaScore out-of-order audit thread (7 December 2026)
Goal: say how many PandaScore CS2 kills behind the +0.6c residual may be false (out-of-order, replayed state) and tabulate the `latency` field per tournament.
Done: code + tests committed (820471dbfd on claude/project-thread-pmw58j and on `reviewer`): feeds/ps_ooo_audit.py, ps_tour_map.py and tests. REPLY: reviewer/pkarbs/REPLY-2026-12-07-ps-ooo-audit.md with exact commands for IT. No data was available in the cloud session (samples are on VOL2), so NO result numbers exist.
Next (fresh short thread): read IT's result in it/ (ps_ooo_audit_result.*), check parity failures 0, then report: dup/not_in_ref/upper bounds on kept kills for ALL and PAIRED; latency by tournament; whether the 0.6c survives dropping the flagged kills (needs ps_kills_vs_pmcs2 rerun with a flag list; write that code first, with a planted test).
Facts from PandaScore 7 Dec: updated_at = send time; out-of-order possible; latency array in CS2 today (Dota/LoL Q1); CS2 kills/economy since 18 Nov; tier-3/4 coverage Q1; P50/P90/P99 promised.
Caveat: capture rows have no tournament; use ps_tour_map.py (needs the token on the server).
