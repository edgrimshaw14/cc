# The statistical machinery, and what a critic does without it

Each section: the mistake, the fix, and the sentence a reviewer writes when it
is missing.

## 1. Overlapping confidence intervals are not a test

**Mistake.** "Every confidence interval overlaps, so there is no difference."

Two 95% intervals can overlap substantially while the difference between them
is significant at p<.05. The correct object is a confidence interval on the
*difference*.

**Reviewer writes:** "The author appears to test for a difference by eyeballing
overlap between separate intervals, which is not a valid test and is biased
toward accepting the null."

## 2. "Not significant" is not "no difference"

**Mistake.** Reporting a null and treating it as a finding of equivalence. With
small subgroups this is almost always a statement about power, not about the
world.

**Fix — equivalence testing (TOST).** Declare a margin *δ* before looking: the
smallest difference that would matter practically. Then test whether the
interval sits wholly inside ±δ. This turns an absence into a positive,
quantified claim.

Report it as a bound:

> The difference in A/E was +0.0013, 95% CI [−0.018, +0.021] — the data rule
> out any market-adjusted difference larger than about 2.3% in relative terms.

That sentence is very hard to argue with. "Not significant (p=0.89)" is easy to
argue with, because it is compatible with a large effect the sample was too
small to see.

**Choosing the margin** is the one genuinely subjective step. Justify it in
decision terms — what difference would change what someone does — and state it
before the result. Post-hoc margin selection is unfalsifiable and reviewers
know the tell.

**Reviewer writes:** "No power calculation and no equivalence margin. The null
result is uninterpretable."

## 3. Observations are not independent

**Mistake.** Binomial or Poisson standard errors on data where units share a
jockey, trainer, horse, race, household, school or firm.

Three distinct dependencies in racing data alone:

- **Clustering by jockey and trainer** — repeated units from the same source
  carry correlated skill.
- **Within-race negative correlation** — exactly one runner wins, so outcomes
  in a race are mutually exclusive by construction.
- **Repeated horses** — the same animal appears many times.

The effect is large. Naive standard errors can be 30–50% too narrow, which
moves borderline findings across the threshold in exactly the direction that
flatters the analyst.

**Fix.** Cluster-robust standard errors or a random-effects model at the level
of the strongest clustering. When the data are pre-aggregated and you cannot,
apply a design-effect multiplier (start at 2.0 for ride-level racing data),
state the assumption explicitly, and show the result both ways.

**Reviewer writes:** "Standard errors assume independence across rides, which
is untenable; the marginal p-values will not survive clustering."

## 4. Counting significant strata is not a finding

**Mistake.** "The difference was significant in 9 of 14 bands."

That count is a property of your stratum width, your sample split and your
multiplicity correction — not of the world. Narrow the bands and it falls;
widen them and it rises. It also invites the reader to treat 17 tests as 17
independent confirmations when at α=.05 you expect roughly one false positive
by chance alone.

**Fix — three things instead:**

1. **Directional consistency.** How many strata point the same way? A sign
   test on 15 of 17 in one direction gives p≈0.002 and is robust to everything
   above. This is usually the strongest evidence in the whole analysis.
2. **Inverse-variance pooling.** A single estimate, a CI, and an I² for
   heterogeneity. I² near zero is itself a finding: the effect does not vary
   across strata.
3. **Holm-Bonferroni** on the per-stratum tests if you report them at all, with
   raw and adjusted counts side by side.

Worked demonstration: on the GB Flat jockey data, the within-band win-rate gap
is significant in 9 of 17 bands raw, **4 of 17** after Holm, and **1 of 17**
after Holm with a design effect of 2. The count collapses. But the *direction*
is male-higher in 15 of 17 bands, sign test p=0.0023, which does not move at
all. The finding is real; the method of demonstrating it was fragile.

**Reviewer writes:** "Significance counts across strata without multiplicity
correction. Nine of fourteen is what one would expect from a modest consistent
effect and tells us nothing the pooled estimate would not tell us better."

## 5. Aggregates carry their own composition

**Mistake.** Comparing two aggregate ratios computed over groups with different
stratum mixes.

If the ratio varies systematically across strata — and it usually does — then
each group's aggregate is weighted by its own distribution. Two groups can show
an identical aggregate while differing within every stratum, and vice versa.
This is Simpson's paradox and it is not rare.

**Fix — direct standardisation.** Recompute each group's ratio using the
other's stratum weights, and quote the standardised figure with the reference
mix named. Do it in both directions as a consistency check.

Worked demonstration: aggregate A/E is 0.855 female, 0.854 male — apparent
parity. But A/E rises with rating band (0.73 at the bottom to ~0.95 at the
top), and female rides are concentrated in the low bands. Composition therefore
predicts a *lower* female aggregate. Standardised onto the male ride
distribution, female A/E is 0.864 against male 0.854. The point estimate moves
from +0.001 to +0.009 — still inside the confidence interval, so not a claim
about the world, but it establishes that the "identical to three decimal
places" headline is a coincidence of composition, not a fact about performance.

**Reviewer writes:** "The aggregate comparison is not standardised despite very
different stratum distributions, so the headline number is uninterpretable."

## 6. Never quote the arithmetic mean of odds

**Mistake.** "Average odds of 20.9 versus 16.5."

Odds distributions are heavily right-skewed. A handful of 100/1 shots drags the
arithmetic mean far above anything typical. By Jensen's inequality the implied
probability of the mean odds is not the mean implied probability, and for
racing data the gap is enormous.

Worked demonstration: mean odds of 20.9 and 16.5 imply win probabilities of
4.6% and 5.7%. The actual mean implied probabilities are **10.6% and 12.6%** —
more than double. An argument resting on the odds gap is resting on the tail of
the distribution.

**Fix.** Report the mean of implied probabilities (Σ(1/odds)/n), or the median
odds, or the geometric mean. Say which.

A clean by-product: female mounts average 10.57% implied win chance against
12.61% for male — a ratio of 0.838, against a raw win-rate ratio of 0.839. The
market's prior assessment of the mounts accounts for essentially the entire raw
win gap. That is a far better sentence than any statement about average odds.

**Reviewer writes:** "Mean odds is a tail-dominated statistic and should not
carry an argument."

## 7. Report effect sizes people can act on

With a million observations everything is significant. A p-value tells the
reader that an effect exists, not whether it matters.

Give three things: the absolute difference, the relative difference, and a
decision-unit translation. "1.73 percentage points; 16% in relative terms;
about 17 fewer winners per thousand rides."

## 8. Sensitivity analyses that can actually fail

A sensitivity check only counts if a plausible result would have overturned the
conclusion. Halving a stratum width is weak — it removes a small slice of
within-stratum variance, so a null result was likely regardless.

Rank by strength: hold-out period > alternative control variable from a
different source > alternative outcome measure > alternative model
specification > finer stratification.

**Reviewer writes:** "The robustness check could not have failed."

## 9. Quick reference

| Situation | Do this | Not this |
|---|---|---|
| Two groups, one rate | CI on the difference | Two CIs |
| Null result | TOST with pre-stated margin | "p > .05" |
| Clustered data | Cluster-robust SE or design effect | Naive binomial |
| Many strata | Pool + sign test + I² | Count significant strata |
| Different mixes | Direct standardisation | Raw aggregates |
| Skewed odds | Mean implied probability | Mean odds |
| Large n | Effect size in decision units | p-value |
| Robustness | A check that could fail | A check that could not |
