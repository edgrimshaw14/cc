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

## `skills/adversarial-review`

Stress-tests any piece of writing or AI output — an article, report, analysis, code,
argument, or plan — by assembling 3-4 domain experts chosen fresh for that specific
piece, not a fixed panel, and running each one through a genuine Test / Verify /
Falsify pass before combining them into a single accountable verdict:

- **Panel selection** — reasons about who the right adversaries are for this content
  (a practitioner, a methodologist, a skeptic with an adversarial incentive, an
  adjacent-domain challenger), named with why, so the panel can be redirected
- **Test** — checks internal consistency: does the logic, arithmetic, or code actually
  do what it claims on its own terms
- **Verify** — separates sourced/derivable claims from ones merely asserted with
  confidence, checking live against outside sources where tools allow
- **Falsify** — steelmans the strongest opposing case and hunts for the specific fact
  or edge case that would break each load-bearing claim
- **Synthesis** — where the panel agrees it holds up, convergent weaknesses (highest
  confidence), contested points, and a plain robustness verdict
- **Dials** — quick pass vs. deep audit, a nameable domain focus, lens
  priority/exclusion, and an iterate mode that diffs a revision against the prior
  verdict

Install by copying to `~/.claude/skills/`.
