# Cutting Comment — skills

Personal Claude skills for Ed Grimshaw (cuttingcomment.com, @mindmodeller).

## `skills/x-amplification`

Operationalises the *Cutting Comment Growth & Conversion Strategy* (ref. CC-GS-2608,
18 August 2026) into a repeatable workflow: turns finished articles into X launch
packs, and tracks whether it is working.

The strategy report was analysis. This is the machinery that runs it, now also tracking
Ed's 5,000-follower target:

- **Launch** — flagship post, link reply, seed reply, quotable line, quote-card
- **React** — reactive post plus the mandatory in-thread follow-up
- **Spot** — evaluate a high-view/low-reply post Ed's found and draft a reply worth
  posting under it (the fastest lever for follower growth specifically)
- **Log** — post, citation, sign-up, and follower-count logs (`scripts/tracker.py`)
- **Review** — reply-to-view ratios read against per-format benchmarks, plus follower
  count and pace toward 5,000

Install by copying to `~/.claude/skills/`.

## `skills/defensible-analysis`

Run a quantitative comparison on observational data and write it up so it survives
hostile expert review. Built from a post-mortem on the September 2026 female-vs-male
jockeys note (`references/worked-example.md` records its eight failures and the
corrected figures).

Seven stages, in order:

- **Identify** — state what the design can and cannot prove *before* computing.
  The recurring trap: an actual/expected ratio tests the benchmark's calibration,
  not the groups' quality
- **Pre-specify** — estimand, primary outcome, equivalence margin, falsification
  criterion, all before seeing a result
- **Audit** — recompute every derived column; check normalisation and overround
- **Analyse** — `scripts/stratified.py` does CIs on differences, TOST equivalence,
  clustering design effects, direct standardisation, inverse-variance pooling with
  I², Holm, and directional sign tests
- **Register confounds** — with a mandatory direction-of-bias column
- **Verify citations** — against the source, in the paper's own units
- **Red-team, then write** — steelman the opposite conclusion first

`assets/commissioning-prompt.md` is the ready-to-use prompt for handing this
standard to another model or analyst.

Install by copying to `~/.claude/skills/`.
