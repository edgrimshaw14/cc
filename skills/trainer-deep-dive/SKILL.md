---
name: trainer-deep-dive
description: Build a comprehensive, evidence-based analyst dossier on a named UK or Irish racehorse trainer, covering up to the last 20 years of their career, from Proform and/or Racehorse Base export files Ed uploads. Ingests and auto-maps whatever columns the export actually contains — Proform's and Racehorse Base's exact layouts aren't assumed, the skill interrogates each file rather than relying on a fixed schema. Computes strike rate/ROI trends by year, course/going/distance/class splits, market value (A/E index, impact value, ROI at SP), seasonal and fitness patterns (first-time-out, days-since-run bands, second-season syndrome), jockey and owner relationships, race-type and big-race/festival specialism, equipment-change and market-move signals, and yard trajectory (string size proxy, prize-money trend, succession) — each with sample-size-aware confidence and empirical-Bayes shrinkage so small-sample angles aren't over-read. Delivers a long-form analyst-dossier report as both a .docx and a published Artifact dashboard with charts. Use whenever Ed asks to "analyse trainer X", "build a trainer dossier/profile", "run the 20-year trainer analysis", wants a deep dive on a trainer's record, hands over a Proform or Racehorse Base export for a trainer, or asks for trainer angles/patterns for a blog piece or betting research.
license: Personal use for Ed Grimshaw
---

# Trainer deep-dive

A repeatable, evidence-based deep dive on any UK/Irish racehorse trainer, run from
Ed's Proform and Racehorse Base subscription exports. Same pipeline every time,
whichever trainer or however the export happens to be laid out this time.

## What this is for

Ed wants a highly detailed, rational, objective trainer profile — evidence for a
Cutting Comment piece and for his own betting research at once, not a puff profile
and not a betting tip sheet. The standard this is held to: every rate is stated with
its sample size, every angle that couldn't be computed is said so plainly rather than
silently skipped, and the verdict section says what the evidence actually supports.

**Claude cannot log into Proform or Racehorse Base.** This only works from files Ed
exports and uploads himself. If no file has been provided yet, ask for one rather
than attempting to answer from general racing knowledge.

## The pipeline

Run these phases in order. Don't skip the interrogation step even when a file looks
familiar — Proform and Racehorse Base layouts are not fixed, and a wrong assumption
here silently corrupts every number downstream.

### Phase 1 — Ingest & interrogate

Read `references/data-mapping.md` and follow its procedure in full: preview the raw
file(s), run `scripts/normalize.py`, read the mapping report, and **relay the gaps to
Ed before presenting a single number**. This phase ends with Ed knowing exactly which
of the angles below are fully supported, which are degraded, and which are skipped
— before he's read anything that looks like a finding.

```
python3 scripts/normalize.py proform_export.csv [racehorsebase_export.csv ...] \
    --out canonical.csv --report mapping_report.json
```

If a trainer name needs disambiguating (a common surname, a father/son training
partnership, a yard that changed hands), confirm which one Ed means before filtering.

### Phase 2 — Compute

```
python3 scripts/compute_metrics.py canonical.csv --out metrics.json --trainer "Name"
```

Read the data-quality notes it prints. `metrics.json` now holds every number the
report needs: overall stats, the yearly trend, all the conditions breakdowns,
jockey/owner tables, equipment-change and market-move analysis, and the top-by-prize
highlights. See `references/analytical-framework.md` for what every field in it
means and how to talk about it — don't recompute or eyeball these numbers by hand
from the CSV; the script's the source of truth for arithmetic, your job is the
synthesis.

Adjust `--shrink-k` only if a genuinely different shrinkage strength is warranted for
this trainer's data volume (a trainer with a small string over 20 years has fewer
runs than a big commercial yard) — see `references/statistical-rigour.md` for why the
default is 15 and when to move it.

### Phase 3 — Verify what the data can't tell you

Career facts, succession, festival identification, notable owner relationships —
anything biographical or contextual rather than derived from the runner rows — needs
verifying (web search) before it goes in the report. See the "Verifying
biographical/contextual claims" note in `references/report-structure.md`. Don't
state a career fact from memory with the same confidence as a computed statistic.

### Phase 4 — Synthesise

Write the dossier following `references/report-structure.md`'s twelve sections in
order, in the analyst-dossier register: rational, objective, evidence-led, British
English throughout. Apply `references/statistical-rigour.md` as you write — every
rate carries its `n`, small samples get the shrunk figure and a caveat, and the
verdict section ranks findings by strength of evidence rather than by how
interesting they sound.

### Phase 5 — Deliver

Both formats, from the same `metrics.json`, with consistent headline figures between
them:

- **`.docx`** — invoke the `docx` skill for the written dossier.
- **Artifact dashboard** — load `artifact-design` and `dataviz` before building it;
  publish via the Artifact tool. Year-by-year trend chart, conditions breakdowns,
  executive summary up top.

Send the `.docx` to Ed as a file and give him the Artifact link.

## Handling less than 20 years of data

Many trainers haven't been training 20 years, or a yard changed hands partway
through. Analyse the full period the data actually covers rather than padding or
extrapolating to 20 years — say plainly in the career-overview section how long a
period was actually analysed and why (retirement, recent start, succession).

## Working with other skills

- `docx` — the written dossier.
- `artifact-design` + `dataviz` — the dashboard's visual design and chart choices.
- `xlsx` — convert a `.xlsx` export to CSV before Phase 1 if needed.
- `research-challenge` — run over the draft before it's finalised if it's heading
  toward publication on Cutting Comment, to stress-test any claims pulled from
  outside the export data.
- `racemetrics-system-builder` / `racecard-model` — related racing-analytics skills
  Ed has, but built for testing angles across a race card or building daily win
  models, not for a single trainer's career history. Point Ed there if what he
  actually wants is angle-testing across many trainers/horses rather than one
  trainer's dossier.

## Re-running for a different trainer

The pipeline is trainer-agnostic — `--trainer` on `compute_metrics.py` filters a
canonical CSV that may cover more than one trainer to just the one being profiled.
If Ed's export is already trainer-specific, that flag is redundant but harmless.
Keep `canonical.csv` if Ed is likely to ask for a second trainer from the same export
batch — Phase 1 doesn't need re-running for a trainer already present in it, only
Phase 2 onward with a different `--trainer` value.
