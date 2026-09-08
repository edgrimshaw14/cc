# Data mapping and the interrogation procedure

Ed has live Proform and Racehorse Base subscriptions, but neither platform's export
layout is documented here — there is no confirmed sample to build against. That is a
constraint to design around, not a gap to paper over with assumed column names.
`scripts/normalize.py` handles this by *interrogating* every file it's given rather
than assuming a fixed schema. This file is the procedure for using it honestly.

## What "interrogate" means in practice

1. **Look at the raw file before running anything.** Read the first ~20 lines (Read
   tool, or `head`). Export tools routinely prepend a title/date-generated line above
   the real header row — confirm what the header row actually is and what a data row
   looks like before trusting any script output.

2. **Run `normalize.py` on every file handed over**, Proform and Racehorse Base
   exports together if both are provided:

   ```
   python3 scripts/normalize.py proform_export.csv racehorsebase_export.csv \
       --out canonical.csv --report mapping_report.json
   ```

   If a file is `.xlsx`, convert it to CSV first (the `xlsx` skill, or the Read tool,
   can do this) — the script only reads CSV, deliberately, so it has no dependency
   requirements beyond the Python standard library.

3. **Read the mapping report before doing anything else.** It states, per file: which
   canonical fields were found and which were not, and which source columns didn't
   map to anything (kept as `extra_*` columns rather than dropped). Do not proceed to
   `compute_metrics.py` without having looked at this.

4. **Relay the gaps to Ed, plainly, before presenting any numbers.** If `sp_raw` is
   missing, say up front that ROI and A/E cannot be computed and the report will be
   silent on market value. If `opening_price_raw` is missing, say the market-move
   angle is skipped. This is not a formality — a dossier that quietly omits an angle
   without saying why reads as more complete than it is, which is the opposite of
   evidence-based.

5. **If a field that matters is missing but might exist under an unrecognised header
   name, ask Ed rather than guessing.** The synonym list in `normalize.py` is a
   reasonable first pass, not exhaustive — Proform and Racehorse Base may use column
   names it doesn't recognise. If several `extra_*` columns look like they should be
   something ("extra_ip", "extra_bhb_rating"), ask what they are before either
   remapping them or leaving them out.

6. **Reconcile overlapping sources rather than double-counting.** If Proform and
   Racehorse Base exports cover overlapping periods for the same trainer, don't just
   concatenate and run metrics on the union — that double-counts every run covered by
   both. Match on `date` + `course` + `horse` to identify duplicates, prefer the
   richer record (more fields populated) per duplicate, and say in the report how
   many duplicates were resolved and how.

## The canonical schema

`normalize.py`'s `CANONICAL_FIELDS` list is the target schema every file gets mapped
onto:

| Field | What it holds |
|---|---|
| `date` | Race date |
| `course`, `country` | Where it was run |
| `race_type` | Flat / Jumps (Hurdle / Chase / NH Flat) |
| `class`, `pattern` | Race class and Pattern/Grade/Group status |
| `distance_raw`, `going` | Trip and ground |
| `runners`, `draw` | Field size and stall/draw |
| `horse`, `age`, `sex` | The runner |
| `trainer`, `jockey`, `owner` | The connections |
| `weight`, `official_rating` | Assigned weight and OR/RPR/Proform rating |
| `sp_raw`, `bsp_raw`, `opening_price_raw` | Starting price, Betfair SP, and an earlier/opening price if available |
| `result_raw`, `beaten_distance` | Finishing position (or DNF code) and margin |
| `prize` | Prize money earned |
| `equipment` | Headgear/tack worn |
| `days_since_run_raw` | Days since the horse's previous run |
| `comment` | Any in-running or analyst comment text |

Anything that doesn't map onto this list is kept, not dropped, as `extra_<name>` —
check those columns before assuming nothing was lost.

## Column-matching logic (for reference, not to be re-derived by hand)

`normalize.py` cleans each header (lowercase, strip punctuation) and matches it
against a synonym list per canonical field (e.g. `sp_raw` matches "sp", "starting
price", "odds", "industry sp", "bookmakers sp"). The longest matching synonym wins
when a header could plausibly match more than one field. If two source columns would
both map to the same canonical field (e.g. both an "SP" and an "Odds" column), only
the first is mapped — the second is kept as `extra_*` so it isn't silently
overwritten. Extend `SYNONYMS` in the script itself if a recurring Proform/Racehorse
Base column name isn't being recognised, rather than hand-patching the output each
time.
