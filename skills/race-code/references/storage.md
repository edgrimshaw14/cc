# Where Race Code data persists

`race-code-data/` (extracted cards, settled rows, ledger, reports) holds RaceMetrics ratings and RMP,
licensed for private use only. It must never be committed to the public `edgrimshaw14/cc` repo.

**Status (8 Dec 2026): no private store chosen yet.** Until Ed picks one, data lives only in the
session that made it; say so at the end of each run.

Candidates, for Ed to choose:
1. A private GitHub repo (e.g. `race-code-data`) cloned beside this one; commit and push the folder there.
2. A private claude.ai artifact holding the ledger and settled rows as JSON files.
