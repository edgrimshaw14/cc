# Report structure

Order matters because readers form a view in the first three hundred words and
spend the rest of the document defending it. Limitations placed at the end are
read as caveats to a conclusion already accepted; the same limitations placed
early are read as the shape of the finding.

## The structure

**1. The question, in estimand form.** Precisely what is being compared, in
which population, over what period. One paragraph. A reader must be able to
tell whether the conclusion answers this question or a different one.

**2. What this design can and cannot establish.** Before any numbers. Two or
three sentences naming the explanations the data can separate and those it
cannot. This is the stage that makes the note hard to attack, because every
subsequent objection has already been conceded and bounded.

**3. Headline findings.** Each with: the effect size, the confidence interval
on the *difference*, and a decision-unit translation. Nulls stated as bounds,
with the margin. No claim here that section 5 does not support.

**4. Data and audit.** Source, period, exclusions, the derived-column
recomputation and its tolerance, the normalisation check.

**5. Analysis.** Pooled estimate first, then stratum detail, then sensitivity.
Not the reverse — a reader should meet the robust number before the fragile
ones.

**6. Confound register.** The table, with the direction column. Uncontrolled
confounds that bias *against* the conclusion are an asset; put them in bold.

**7. Alternative explanations, steelmanned.** The strongest version of the
opposing reading, and either the test that discriminates or an explicit
statement that the data cannot.

**8. What would settle it.** The specific data pull or design, named precisely
enough to be commissioned. Not a wish-list — a specification.

**9. Literature.** With sample, design and period for each study, in the
paper's own units. Flag anything you could not verify.

**10. Falsification statement.** What result would have changed the conclusion.

**11. Reproducibility appendix.** Source files, date range, exclusions, code.

## Writing rules

- **The summary cannot be stronger than section 5.** Test it: read the summary
  alone and ask whether every sentence is supported. This is where most notes
  fail — a properly hedged body and a summary that picks a winner.
- **Name the mechanism you cannot test, as untested.** "Consistent with
  allocation bias, which this data cannot test directly" is unattackable.
  "The most likely explanation is allocation bias" is an invitation.
- **Nulls as bounds.** "Rules out anything larger than X" rather than "no
  significant difference".
- **Quantify every comparative.** "Materially unchanged" means nothing; give
  the before and after.
- **Confounds in the direction they cut.** A confound working against your
  conclusion makes the result a lower bound. Say so explicitly — it is the
  strongest sentence available to an observational analysis.
- **UK English, and plain.** "Realise", "analyse", "programme". A finance or
  racing professional should follow it without a statistics degree; a
  statistician should find nothing to correct.

## Sentence patterns that survive review

| Instead of | Write |
|---|---|
| "No significant difference" | "The data rule out any difference larger than 2.3% in relative terms" |
| "The most likely explanation is X" | "Three explanations fit; separating them requires Y" |
| "Consistent with the literature" | "Matches Brown & Yang's prediction for high-participation segments — a prediction their model makes in advance, not a post-hoc fit" |
| "A/E shows no gender effect" | "A/E shows the market is not mispricing by rider sex; it cannot show whether a real difference exists that the market prices correctly" |
| "Average odds were 20.9 vs 16.5" | "Mounts carried a mean implied win chance of 10.6% against 12.6%" |
| "Significant in 9 of 14 bands" | "Male-higher in 15 of 17 bands (sign test p=0.002); pooled difference 1.7pp, CI [1.5, 1.9]" |
| "Further data would help" | "Settling this needs a runner-level pull carrying trainer ID and a stable-jockey flag" |
