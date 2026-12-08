# Where Race Code data persists

`race-code-data/` (extracted cards, settled rows, ledger, reports) holds RaceMetrics ratings and RMP,
licensed for private use only. It must never be committed to the public `edgrimshaw14/cc` repo
(it is gitignored there).

**Store: the private claude.ai artifact "Race Code Data"** (chosen by Ed, 8 Dec 2026)
- slug `9d8900fd-f358-4633-93bc-23c5e1cb8100`
- It stays private to Ed. Never share it, and never copy its files anywhere public.
- Its `index.html` is a ledger view for Ed; republish it only if the page itself needs changing.

| Path in the artifact | Content |
|---|---|
| `ledger.csv` | one row per settled day |
| `settled/YYYY-MM-DD.csv` | runner-level settled rows |
| `cards/YYYY-MM-DD.json` | extracted card (predictions, audit, track record), ~250-350 KB each |
| `reports/YYYY-MM-DD-review.md`, `reports/index.json` | weekly reports and their list |

## Pull at the start of a run

1. `list_files` on the slug: note the `version` (you need it to publish) and the paths.
2. `read_file` with `paths` for what the run needs (32 paths and 4 MiB per call at most):
   - always `ledger.csv`, `reports/index.json`, and every `settled/*.csv`;
   - a `cards/*.json` only for a day you are about to settle or re-audit. Do not pull every card.
3. The reply names each saved file. Copy each into `race-code-data/<its path>` under the repo.

## Push at the end of a run

`publish_files` with `slug`, `base_version` (the version from step 1), the default patch mode, and
only the files you created or changed, each with its `as` path. After a new report, regenerate
`reports/index.json`:

```bash
cd race-code-data && python3 -c "import json,os; json.dump(sorted('reports/'+f for f in os.listdir('reports') if f.endswith('.md')), open('reports/index.json','w'))"
```

On a version conflict, pull `ledger.csv` again, re-run `rc.py settle` for your day (it replaces that
day's ledger row rather than appending a duplicate), and publish again with the new version.
