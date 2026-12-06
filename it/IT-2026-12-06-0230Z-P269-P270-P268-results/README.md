# IT results for P-MECE-RESCORE (incl. variant C), P-PS-043 and the PandaScore scoring run, copied into pkarbs 2026-12-06

IT ran all three read-only on Prime on 5 Dec. The outputs were pushed only to nm792/trading-test `dialogue` branch (dialogue/from_agent/pkarbs/, commit c8784ecd2), which pkarbs does not read, so the INBOX rows stayed open. The same files, byte for byte, are now here. Nothing was started, stopped or deleted on the server.

| PK ask | INBOX row | IT row | Ran (UTC) | Result here |
|---|---|---|---|---|
| P-MECE-RESCORE variants A/B | 3 Dec 15:55Z, 4 Dec 00:10Z | P269 | 5 Dec 10:08Z | P269-mece-rescore/README.md, mece_rescore_out-<logdir>-AB.txt (9 logdirs) |
| P-MECE-RESCORE variant C | same | P269 | 5 Dec 12:43Z | P269-mece-rescore/README-variantC.md, mece_rescore_out-<logdir>-ABC.txt (8 logdirs with books) |
| P-PS-043 PandaScore full-trial inventory | 5 Dec 04:50Z to 05:57Z | P268 | 5 Dec 09:50Z | P268-ps-trial-inventory/inventory.txt, inventory.json, README.md |
| PandaScore kills vs pmcs2 scoring (P-PS-044 scorer bff7690a15 on P268 samples) | 5 Dec 07:05Z | P270 | 5 Dec 14:08Z | P270-ps-score/result.json, result.txt, README.md |

Notes
- Variant C ran mece_rescore.py at f38c5e87d3 unchanged. The full load_books ran out of memory on the 1.2 to 2.6 GB gz book files, so IT wrapped it (trading-test dialogue/ops/mece_c_stream.py) with a streamed, exact reduction that keeps only the latest book row per asset before each decision time depth_at reads. Selftest: 3600 depth_at calls, 0 differ from the full load; PK's own test PASS (17 checks) through the streamed path.
- live-20261201b: two book files are truncated (one gz corrupt, one bad float); the cut points and dead zones are listed in README-variantC.md.
- live-20261203-nm has no ABC file (no books); its A/B output is mece_rescore_out-live-20261203-nm-AB.txt.
- P270 gate_pass is true in result.json (placebo, 300 s shift and planted +3c recovery 0.98 all inside their bands), so the real numbers are printed under "real".
- Samples used by P270 stay on VOL2 under pkarbs/scratch/ps-trial-inv/samples (59 MB, 357 files).
