---
name: defensible-analysis
description: Run a quantitative analysis on observational data and write it up so that it survives hostile expert review. Use whenever Ed is comparing two or more groups on real-world data and the conclusion could be contested — jockey or trainer performance splits, betting-market edges, fund or platform comparisons, policy or pay-gap claims, anything benchmarked against a market-implied or model-implied expectation. Trigger on "is X actually better than Y", "does the data support", "make this hard to argue with", "objective comparison", "stress-test this analysis", "A/E", "is this edge real", "review this report's methodology", or a handover of a finished analytical note for critique. Covers the identification question (what the design can and cannot prove), the statistical machinery a competent critic will demand, the confound register, citation verification, adversarial review, and the report structure. Not for writing opinion pieces (clarkson-writer), not for prose fact-checking alone (research-challenge), not for the daily racing model (racecard-model).
license: Personal use for Ed Grimshaw
---

# Defensible analysis

Most analytical notes fail not because the sums are wrong but because they answer
a question the data cannot answer, and a reader who knows the field spots it in a
paragraph. This skill exists to stop that happening.

The standard is not "well argued". The standard is: **a hostile expert reader,
given the same data and a motive to disagree, cannot find a hole that the note
has not already found and disclosed.**

Work through the seven stages in order. Stage 1 is not optional and does not come
after the analysis.

---

## Stage 1 — State the identification problem before touching the data

Write this paragraph before computing anything, and put it near the top of the
finished report:

> Given this design, the observed quantity X is consistent with explanations
> A, B and C. This design can separate A from B; it cannot separate B from C.

This is the whole discipline in one move. It is also the stage everyone skips.

The recurring failure in market-benchmarked work: **a ratio of actual to
expected outcomes tests whether the benchmark was well calibrated, not whether
the groups are equally good.** If a market correctly anticipates that group A
underperforms and prices that in, A/E parity is exactly what you observe. Parity
is consistent with "no difference" *and* with "a real difference, correctly
priced". Nothing in the ratio separates them.

If the analysis cannot separate the explanations, say so in the summary, not
only in a limitations section that the reader reaches after forming a view.

`references/identification.md` has the full treatment, including the four
standard escape routes when the primary design cannot identify the thing.

## Stage 2 — Pre-specify

Before running anything, commit in writing to:

- **The estimand.** In words a non-statistician can check: "the difference in
  win rate between female- and male-ridden runners of the same official rating,
  in GB Flat races, 2005–2025". Not "whether women can ride".
- **The primary outcome**, and that it is one outcome, not whichever of five
  comes out significant.
- **The equivalence margin** — the smallest difference you would call
  practically meaningful — *before* seeing the result. Without this, a null
  finding is unreportable, because "not significant" and "no difference" are
  not the same claim.
- **The stratification**, and the sensitivity checks you will run whatever the
  result shows.
- **What would falsify your expected conclusion.**

Iterating after seeing results is legitimate, but it must be *declared*: say
which analyses were pre-specified and which were prompted by what you found. An
undeclared second pass is the garden of forking paths and a reviewer will treat
it as one.

## Stage 3 — Audit the data before trusting it

Never take a derived column on trust. Recompute it from its own inputs and
report the agreement to a stated tolerance.

Specifically, for anything with an "expected" column:

- **Does the expectation sum to the right thing?** An A/E near 0.85 across
  every group is not a finding about the groups — it is a ~17% bookmaker
  overround sitting in an un-normalised Σ(1/odds). Harmless for a like-for-like
  comparison; not harmless if the groups face different field sizes.
- **Is the baseline group-specific or shared?** If "expected" is computed from
  a pooled model, a group comparison is partly circular.
- **What does each column actually count?** Runners or races. Wins or placings.
  One row per ride or one per race.
- **What is the date range, and has the world changed inside it?** Pooling
  twenty years hides a trend. Split by era and look.

Anything that fails the audit is excluded and the exclusion is explained.

## Stage 4 — Analyse

Run `scripts/stratified.py` for the two-group stratified case; it produces
everything below. `references/statistics.md` explains why each piece is there
and what a critic does when it is missing.

Non-negotiable:

1. **Confidence intervals on the difference**, never two intervals side by side.
   Overlapping intervals are not a test, and a reviewer who knows that will say
   so.
2. **Equivalence testing** for any null claim. Report it as "the data rule out
   any difference larger than X", which is a positive claim, rather than "not
   significant", which is an absence.
3. **A clustering correction.** Observations that share a jockey, a trainer, a
   fund manager or a household are not independent. Naive standard errors are
   too narrow, sometimes by 40% or more. Use a design-effect multiplier at
   minimum and say what you assumed.
4. **Direct standardisation** whenever the groups have different stratum
   mixes. An unadjusted aggregate carries the composition of its own group —
   quote the standardised figure and name the reference mix.
5. **Pool across strata; do not count significant ones.** "Significant in 9 of
   14 bands" is a statistic about your stratum width and your multiplicity
   correction, not about the world. Inverse-variance pooling gives an estimate,
   a CI and an I² for heterogeneity. Directional consistency across strata
   (sign test) is far more robust than any count.
6. **Correct for multiple comparisons** (Holm) on any per-stratum test, and
   report both the raw and adjusted counts.
7. **Report effect sizes in decision units.** "1.7 percentage points, which is
   16% in relative terms, or about 17 fewer winners per thousand rides."

Two presentation rules that catch out good analysts:

- **Never quote the arithmetic mean of odds.** Odds distributions are heavily
  right-skewed and the mean is dominated by the tail. Use the mean of the
  implied probabilities. The two can differ by a factor of two and the
  conclusion can turn on which you used.
- **Ratios of rates beat differences of rates** when the base rates differ.

## Stage 5 — Build the confound register

Tabulate every variable that could produce the observed pattern without the
proposed mechanism being true. For each one: is it controlled, partly
controlled, or uncontrolled — and **which direction does it bias the result**.

The direction column is what makes the register useful. A confound that works
*against* your conclusion strengthens it: "female jockeys ride longer-priced
horses, and the favourite–longshot bias depresses A/E at longer prices, so the
observed parity understates rather than overstates their record."

The register must include the composition confound, which is the one most often
missed: **is the group difference partly a career-stage or experience
difference?** If group A is disproportionately apprentices, novices, junior
staff or new entrants, then "A vs B" is partly "less experienced vs more
experienced" and the label on the analysis is wrong.

`references/identification.md` has the template and a worked register.

## Stage 6 — Verify every external claim

Every cited study gets checked against the actual abstract or paper, not
against memory or a summary. For each, record: sample size, population,
country, period, design, and the headline number **in the paper's own units**.

This is not pedantry. A single mischaracterised citation is the cheapest way
for a critic to discredit an entire evidence section, and it happens easily —
a physiology study of one training yard gets cited as a large racing-outcomes
study because a big number appears in its abstract.

Also check **currency**. A literature section that stops three years short of a
recent paper on precisely the question, using precisely the design the note
calls hypothetical, is a serious and avoidable weakness.

Use `research-challenge` for prose-level fact-checking and
`literature-synthesis` when the evidence base needs a proper matrix.

## Stage 7 — Red-team it, then write it

Before writing, argue the other side properly. `references/red-team.md` has the
protocol; the short version is four questions:

1. What is the strongest version of the opposite conclusion, using **this same
   data**?
2. Which single sentence in the draft outruns the evidence?
3. What would a domain expert say the analyst clearly does not know about the
   field?
4. Which number, if it were wrong, would change the conclusion — and how
   confident are we in it?

Then write to the structure in `references/report-structure.md`. The governing
rule: **the summary must not contain a claim stronger than the analysis
section supports.** Reports fail here more than anywhere else — a properly
hedged body, then a summary that picks a winner among explanations the data
cannot rank.

---

## What this skill will not do

- **Rank explanations the design cannot rank.** If three mechanisms fit equally,
  say three mechanisms fit, and say what would separate them. "The most likely
  explanation is…" needs a discriminating test behind it, not plausibility.
- **Report a null as proof of no effect** without an equivalence margin.
- **Treat a qualitative or interview study as evidence for a quantitative
  mechanism.** It establishes that a phenomenon is recognised, not that it
  operates at the magnitude proposed.
- **Let a wish-list of better data substitute for stating the limitation.**
  "A richer dataset would settle this" is not a finding.

## Output

A defensible note carries, as a matter of course:

- an identification statement in the summary, not just the appendix
- every null expressed as a bound, with its margin
- a confound register with directions of bias
- verified citations with sample and design recorded
- a stated falsification criterion
- a reproducibility appendix: data source, date range, exclusions, code

## Reference index

| File | Read when |
|---|---|
| `references/identification.md` | Stage 1 and 5 — what a design can prove; confound register |
| `references/statistics.md` | Stage 4 — the machinery, and what a critic does without it |
| `references/market-baselines.md` | Any A/E, odds, or benchmark-relative work |
| `references/red-team.md` | Stage 7 — adversarial pass before writing |
| `references/report-structure.md` | Stage 7 — the write-up |
| `references/worked-example.md` | Calibration: a real note, its eight failures, the corrected numbers |
| `assets/commissioning-prompt.md` | Handing the analysis to another model or analyst |
| `scripts/stratified.py` | Stage 4 — run it, don't hand-roll the sums |
