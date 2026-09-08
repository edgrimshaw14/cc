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

## `skills/trainer-deep-dive`

A repeatable, evidence-based deep dive on any UK/Irish racehorse trainer, run from
Ed's Proform and Racehorse Base subscription exports (uploaded as files — Claude
cannot log into either platform). Interrogates whatever column layout the export
actually has rather than assuming a fixed schema, then computes:

- Strike rate & ROI trend by year, with sample-size-aware confidence throughout
- Course / going / distance / class splits (win %, Impact Value, A/E index)
- Market value (A/E index, ROI at SP) — the core betting-relevant read
- Seasonal & fitness angles (first-time-out, days-since-run bands)
- Jockey & owner relationships
- Race-type and big-race/festival specialism, ranked by prize money
- Equipment-change and market-move signals
- Yard trajectory (string-size proxy, prize-money trend, succession)

Delivers a long-form "analyst dossier" report as both a `.docx` and a published
Artifact dashboard, covering up to the trainer's full 20-year record. Empirical-Bayes
shrinkage (`scripts/compute_metrics.py`) keeps small-sample subgroups from being
over-read — see `references/statistical-rigour.md` for the reasoning.

Install by copying to `~/.claude/skills/`.
