# Worked example — the GB Flat jockey-sex note

The analysis this skill was built from: *Female vs Male Jockeys on the Flat: An
Objective Performance Comparison* (Ed Grimshaw Consultancy, 16 September 2026,
for Proform/RaceMetrics). Horse Race Base exports, GB Flat only, female and male
jockeys broken down by Official Rating band.

Keep it as calibration. It is a genuinely good note — it audits its own derived
columns, it stratifies rather than pools, it runs a sensitivity test and reports
the negative result honestly, and it separates bettor-level bias from
allocation-level bias, which is a real insight. It still has eight failures, and
every one of them is a pattern that recurs.

All corrected figures below are reproducible with
`scripts/stratified.py --demo`. They are reconstructed from the note's published
summary table (A/E to two decimals, win% to two), so the low-order digits are
approximate.

## The eight failures

### 1. The summary outran the analysis

The body correctly flagged that A/E parity is consistent with both "no real
difference" and "a real difference the market already prices in". The summary
then said female and male jockeys "perform statistically indistinguishably at
every level of horse quality that can be tested".

The second claim does not follow from the first. This is the benchmark trap
(`identification.md`), and the note found it and then wrote past it.

### 2. A null reported as an absence, not a bound

"A/E differs significantly in none of the 17 bands" invites the reviewer's
standard reply: *no power calculation, uninterpretable*.

The aggregate is in fact a strong result, and saying so properly makes it far
harder to attack:

```
A/E difference = +0.0013, 95% CI [-0.018, +0.021]
  -> rules out any market-adjusted difference larger than ~2.3% relative
  -> with a design effect of 2.0 for clustering: ~3.2%
TOST against a 0.05 margin: equivalent within margin
```

### 3. Counting significant bands

"Significant in 9 of 14 workable bands" is fragile. Correct it and it collapses:

| Treatment | Bands significant |
|---|---|
| Raw, as published | 9 of 17 |
| Holm-Bonferroni | **4 of 17** |
| Holm + design effect 2.0 | **1 of 17** |

The conclusion survives anyway, by a route the note did not use: the gap runs
male-higher in **15 of 17 bands**, sign test **p = 0.0023**, which does not move
under any of the corrections above. Right answer, fragile method.

### 4. No clustering correction anywhere

Every p-value assumes rides are independent. They share jockeys, trainers,
horses and races — and within a race exactly one runner wins, so outcomes are
negatively correlated by construction. Nothing in the note acknowledges this.
The aggregate z=16.2 survives easily; the band-level p=.043 and p=.005 results
do not.

### 5. The odds gap rests on a tail-dominated statistic

The note's central *surviving* finding is that female jockeys ride longer-priced
horses within the same rating band, quantified as mean odds of 20.9 against
16.5. The arithmetic mean of a right-skewed odds distribution is dominated by
its tail.

```
implied by mean odds:        4.6%  vs  5.7%
actual mean implied prob:   10.6%  vs 12.6%   <- more than double
```

The finding holds, but the number was wrong by a factor of two, and the better
version is cleaner:

> Female-ridden runners carry a mean implied win chance of 10.57% against
> 12.61% — a ratio of 0.838, against a raw win-rate ratio of 0.839. The
> market's prior assessment of the mounts accounts for essentially the whole
> raw win gap.

### 6. The aggregate was never standardised

A/E rises with rating band (0.73 at the bottom to ~0.95 at the top) and female
rides concentrate in the low bands. Composition therefore *predicts* a lower
female aggregate. Observed aggregates are identical — so within-band, female
A/E must be running slightly ahead.

```
unadjusted difference:                    +0.0013
standardised onto male ride distribution: +0.0095
standardised onto female ride distribution: +0.0082
inverse-variance pool over 17 bands:      +0.0075, 95% CI [-0.012, +0.027], I2 = 0%
```

Every version is inside the confidence interval, so this is not a claim that
female jockeys outperform. It is a claim that "identical to three decimal
places" is a coincidence of composition rather than a fact about performance,
and the note should have said so. The I²=0% is a finding in its own right: no
evidence the effect varies by rating band at all.

### 7. Confounds were listed but not directed

The "what it can't show" section is honest but omits the direction of bias,
which is where the value is. Two uncontrolled confounds run *against* the
conclusion:

- **Favourite–longshot bias.** A/E falls as price lengthens. The female group
  rides at longer prices. The FLB alone predicts a lower female A/E.
- **Overround.** A/E of 0.854 implies a ~17% book, so expected wins is
  un-normalised Σ(1/SP). Overround scales with field size. If female rides sit
  in larger fields, their A/E is depressed by arithmetic.

Both cut the same way, so **the observed parity is a lower bound on female
performance**. That is a far stronger sentence than parity alone, and it was
available from the data already in hand.

Two more confounds are missing entirely:

- **Career stage.** The GB Flat female cohort skews heavily toward apprentices,
  amateurs and low-volume licences; the male cohort contains the whole senior
  professional elite. "Female vs male" is substantially "less experienced vs
  more experienced". This is the largest uncontrolled confound in the note and
  it is not mentioned. It also supplies an explanation for the within-band win%
  gap that requires neither allocation bias nor a sex difference.
- **Era.** No date range is stated anywhere. Female participation and quality
  have moved enormously over any twenty-year window, and Cashmore et al. found
  the effect *trending*. Pooling hides it.

### 8. Citations not verified, and not current

Two problems, both checkable in minutes.

**Mischaracterised.** Schrurs et al. (2022) is described as "52,464 UK &
Australian races: similar chance of a top-3 finish". According to PubMed, it is
an equine *physiology* study — 530 Thoroughbreds in **one Australian yard**,
3,568 training sessions, measuring heart rate and stride length under male and
female work riders. The 52,464 race results are a brief secondary analysis with
no stated control for mount quality. Citing it as a large market-benchmarked
racing-outcomes study, in a table whose header claims all five studies
"benchmark the raw result against a market- or model-implied expectation", is
wrong on both counts and is the cheapest available way to discredit the whole
section. ([DOI](https://doi.org/10.1371/journal.pone.0273310))

**Numbers not in the paper's own units.** Cashmore et al. (2022) leads with
female jockeys having a **0.7% higher win probability than their odds imply**
(p<0.001). The note reports only a finishing-position restatement and
attributes a 0.3% figure to Brown & Yang, unverified.

**Out of date.** A 2025/26 paper in *JRSS Series A*, "Putting female jockeys in
their place", uses roughly 16,964 horse-and-rider combinations across 8,534
horses and 372 jockeys. That is close to the within-horse design the note
describes as a hypothetical next step that "isn't a live option". Missing it
weakens both the literature section and the recommendations.
*(Secondary sources only — the full text was unreachable from this environment,
so verify the sample figures directly before citing.)*

## What the note got right, and should be copied

- **Recomputing A/E from its own inputs** across all 251 bands, with a stated
  tolerance, rather than trusting the vendor column.
- **Excluding the Races/Race% column** for a clearly-stated reason.
- **Band-for-band rather than pooled**, correctly anticipating composition
  effects.
- **Reporting a sensitivity test that failed to change anything** — the
  10-point to 5-point band re-run — instead of quietly dropping it.
- **Separating bettor-level mispricing from allocation-level bias.** This is
  the note's best idea and it is genuinely sharp: A/E parity does rule out one
  specific kind of bias while leaving another untouched.
- **Specifying the data needed** rather than gesturing at "more data".

## The one-line lesson

The note's failures are not arithmetic. Every one is a gap between what the
design could establish and what the prose claimed, or a presentational choice
that a specialist reader would take apart. That gap is what this skill closes.
