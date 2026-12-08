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

## `skills/race-code` and the `race-code` agent

Race Code is the daily RaceMetrics Card. The `race-code` subagent (`.claude/agents/race-code.md`)
and skill run it as a measured system:

- **Audit** each card before racing (wrong day or race count, missing RMP, invalid prices, rule breaches)
- **Settle** the morning after against Betfair SP (`scripts/rc.py`, stdlib only)
- **Review** weekly: log loss against the market and BSP, A/E, P/L with bootstrap intervals
- **Propose** improvements with evidence (`references/improvement-backlog.md`); nothing in the
  card method changes until Ed approves it (`references/changelog.md`)

Data and reports persist in `race-code-data/`.
