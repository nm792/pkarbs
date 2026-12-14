# PK findings register: rules (created 14 Dec 2026)

Standing rule (Nick via Duet, 14 Dec 05:43Z). The register is findings/pk.md. Copy for Duet at /mnt/project-files/findings/pk.md (the path did not exist in this project's mount on 14 Dec; created 14 Dec 14:3xZ).

1. Check the register before any test. Add one entry with every result (number, date, numbers with unit and sample size, source file, commit, status).
2. Never delete an entry. A superseded entry gets status REPLACED by PK-nnn and stays.
3. No entry means the work is unfinished.
4. Every figure carries its unit ($ total, $ per market or trade, or %) and its sample size.
5. When a result is superseded, update every document that quotes it (STRATEGY.md, INSIGHTS.md, strategy list, summaries) in the same commit.
6. Status words: VALID, INVALID (method flaw), REPLACED, CLOSED (Nick), UNPROVEN (n too small), UNSUPPORTED (no source file found).
