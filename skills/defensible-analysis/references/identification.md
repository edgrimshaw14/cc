# Identification: what a design can and cannot prove

Estimation is easy. Identification is the hard part, and it is where analytical
notes get destroyed by readers who know the field.

## The question to ask first

Not "what does the data show" but: **if the effect I am looking for did not
exist, what else would produce this exact pattern?** Enumerate those
alternatives before you compute anything. If the design cannot rule them out,
that is the finding, and it belongs in the summary.

## The benchmark trap

The single most common identification failure in market-benchmarked work.

You compare group A against group B using actual outcomes divided by
benchmark-implied expected outcomes. The ratios are identical. The tempting
conclusion is "no difference between the groups".

That conclusion does not follow. The ratio tests **whether the benchmark was
well calibrated**, not whether the groups are equally good. Three worlds
produce identical ratios:

| World | Real group difference | What the benchmark does | A/E |
|---|---|---|---|
| 1 | None | Prices them the same | Equal |
| 2 | Real and material | Prices it in correctly | Equal |
| 3 | None | Prices a difference that is not there | **Unequal** |

The design *can* rule out world 3 — that is a genuine and useful finding, and
worth saying plainly: the benchmark is not mispricing these groups. It cannot
separate world 1 from world 2, because both have a correctly calibrated
benchmark by construction.

This generalises well beyond racing. Any "risk-adjusted return versus
benchmark", "expected goals against actual", "predicted versus observed
mortality", "model-implied versus realised" comparison has the same structure.
If the benchmark already saw what you are testing for, you are measuring the
benchmark.

**The escape routes**, in ascending order of strength:

1. **Condition on the benchmark itself, not just on your control variable.**
   If A/E is equal but group A's units sit at systematically different
   benchmark values, stratify by the benchmark value and compare inside those
   strata. Often the highest-value re-cut available from existing data.
2. **Find a segment where the benchmark cannot have adjusted** — a period
   before the characteristic was observable, a market with no information on
   it, an outcome not priced.
3. **Within-unit designs.** The same horse under both conditions; the same
   patient before and after; the same fund under two managers. Removes unit
   quality entirely. Usually needs unit identifiers, which pre-aggregated
   exports never carry.
4. **Fixed effects on the allocating agent** — trainer, employer, referrer.
   Tests whether the pattern survives holding constant whoever made the
   assignment decision, which is the only way to reach an allocation
   hypothesis with observational data.

## Endogenous controls

A control variable that is itself an output of past performance is
contaminated by the treatment you are studying.

An official handicap rating is set from past runs — runs that were themselves
ridden by jockeys. If a jockey effect exists, horses ridden by weaker jockeys
are systematically under-rated, which feeds straight into the control. The
control absorbs part of the effect and biases it toward zero.

Ask of every control: **was this measured before the treatment, or after, and
partly because of it?** If after, say so and note the direction.

## Post-treatment conditioning

Conditioning on something caused by the treatment opens a collider path and
can manufacture an association from nothing. Controlling for "was the horse
fancied on the day" when jockey booking influences fanciedness is an example.
Controls must be pre-treatment or the analysis is not doing what it claims.

## The composition confound

The most-missed confound in any group comparison. **Is the group label partly a
proxy for something else about who is in the group?**

GB Flat jockeys: the female cohort is heavily weighted toward apprentices,
amateur riders and low-volume licences; the male cohort contains the entire
senior professional elite riding thousands of times a year. A raw female–male
comparison is substantially an experience comparison wearing a sex label.

Same shape elsewhere: a gender pay gap that is partly a tenure gap; a fund
family comparison that is partly a vintage comparison; a regional health
comparison that is partly an age comparison.

**The fix is matching, not noting.** Compare like career stage with like:
match on career rides, claim, licence type, or restrict to a common band. If
matching is impossible, the analysis is about cohorts, not about the label,
and the title should say so.

## The confound register

Build this table. It is the single highest-value artefact in the whole note,
because it converts unknown unknowns into stated knowns and lets the reader
audit your reasoning instead of guessing at it.

| Confound | Controlled? | Direction of bias | Evidence / how handled |
|---|---|---|---|
| Mount quality | Partly (OR band) | Against group A | OR is coarse and lagged; residual quality shows in price |
| Jockey experience | **No** | Against group A | Female cohort skews apprentice/amateur — needs matching |
| Race class | **No** | Unknown | Handicap vs maiden vs conditions not separated |
| Field size / overround | **No** | Against group A | Bigger books depress A/E; group A likely in larger fields |
| Favourite–longshot bias | **No** | Against group A | A/E falls at longer prices; group A rides longer prices |
| Claim allowance | **No** | For group A | Apprentice claims relieve weight; market prices it in |
| Era | **No** | Unknown | Participation and quality both rose over the period |
| Course / going / trip | **No** | Unknown | Assumed absorbed by price; unverified |

Two properties make it work:

- **"No" in the controlled column is not a confession, it is the deliverable.**
  A reader who sees eight honest "no"s trusts the two "yes"es.
- **The direction column earns its keep when confounds run against you.** Four
  uncontrolled confounds all biasing toward the conclusion you did *not* reach
  means your finding is a lower bound. That is a much stronger claim than a
  bare null, and it is nearly impossible to argue with.

## The wording test

Write the conclusion. Then ask: **could a competent opponent accept every
number in this note and still reject this sentence?** If yes, the sentence
outruns the evidence. Rewrite it until the answer is no.

Specific tells:

- "The most likely explanation is…" — needs a discriminating test, not a
  plausibility ranking.
- "This shows that X does not differ" — needs an equivalence margin.
- "Consistent with the literature" — consistency is weak. A pre-stated
  prediction that held is strong. Say which one you have.
