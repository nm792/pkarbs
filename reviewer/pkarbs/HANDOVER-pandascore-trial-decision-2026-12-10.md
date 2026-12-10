# HANDOVER: PandaScore trial decision (closed 10 Dec 2026)
Goal: find and build un-publicised Polymarket edges toward $500/day automated. Stand: CS2 kill feed does not beat the Polymarket price; do not extend the trial.
**Matters most:** d_mid +0.09c (95% -0.02..+0.20, below the 0.3c bar) against about 4.3c round-trip cost; every executable cut negative.
## Final result
- Run P982 (IT, 9 Dec 14:39Z, commit a3da5983), files it/IT-2026-12-09-1445Z-P982-p270-recheck/ps_p270_recheck_result.json and ps_ooo_audit_result.json; code 4a7614aa3a (fix 19f37628ee); 45 matches with own books (pmcs2 21-25 Nov), 3,655 kill events, 1 s delay, $200/trade. Net -4.34c/share, -$18.86 per $200 trade. Replication of P270 (-2.414c) passes. Source: reviewer/pkarbs/REPLY-2026-12-09-p270-recheck-verdict.md. Confidence 8/10 there.
- Earlier P268/P270 inventory: 372 hours, 357 CS2, 144 Dota, 13 Nov-4 Dec; plant bug fixed bff7690a15.
- PandaScore kill field P50 latency 2.1-13 s behind their fastest source in most tiers traded, consistent with zero lead.
## Parked
Dota not scored (no paired Dota books for the trial window). Email draft v2 to PandaScore: /mnt/project-files/pandascore/DRAFT-v2-email-pandascore-trial-feedback-2026-12-06.md, not sent (Nick review). One check open: IT reruns committed 19f37628ee unchanged (to lift 8 to 9).
## Next step
None for CS2. Nick decides whether to send or discard the email draft.
