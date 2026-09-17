# Commissioning prompt

The prompt to hand to a model or an analyst when the output has to survive
hostile expert review. Below: the jockey-sex version, ready to use, then the
generic template.

Two rules for using it. **Do not delete the sections that constrain you** —
the pre-specification, the confound register and the falsification statement
are the parts that make the output defensible, and they are the parts a model
will quietly drop if allowed. And **answer the scoping questions first**; a
prompt run against unstated assumptions produces a confident answer to the
wrong question.

---

## Part 1 — Scoping questions to answer before running it

1. **Period and codes.** Exact date range. Turf, all-weather or both? Are
   amateur and lady riders' races in or out?
2. **Granularity available.** Pre-aggregated bands, or runner-level rows with
   horse, jockey, trainer and race identifiers? This determines which of the
   four identification strategies are open.
3. **Outcome columns.** Win only, or placed/finishing position/beaten lengths?
   Finishing position carries far more information per observation than a
   binary win.
4. **Price fields.** SP only, or BSP, forecast price, in-running? Is there a
   field-size column, so the overround can be normalised?
5. **Rider metadata.** Claim, licence type, career ride count, apprentice or
   amateur status? Without this the largest confound cannot be touched.
6. **Equivalence margin.** What size of difference would actually change what
   someone does? Answer before seeing any results.
7. **Audience.** A betting-data vendor, a racing publication, a regulator and a
   blog readership need different amounts of statistical scaffolding.

---

## Part 2 — The prompt

> You are producing an analytical note on whether female and male jockeys
> differ in riding performance on the GB Flat, for a professional racing-data
> audience. It will be read by people who know both the statistics and the
> sport, and some of them will want it to be wrong. Write it so that a hostile
> expert reader cannot find a hole you have not already found and disclosed.
>
> **Standard of proof.** Not "well argued" — *unfalsified after a serious
> attempt at falsification*. Where the data cannot settle something, say so in
> the summary rather than in a limitations section the reader reaches after
> forming a view.
>
> ### 1. Identification first
>
> Before any computation, state in writing: given this design, the pattern I
> expect to observe is consistent with which explanations, and which of them
> can this design separate?
>
> Address specifically: an actual-over-expected ratio benchmarked against
> market prices tests whether the **market was well calibrated**, not whether
> the groups are equally good. If the market correctly anticipates a real
> difference and prices it in, A/E parity is exactly what appears. Parity
> therefore rules out market *mispricing* by rider sex — a genuine finding,
> state it plainly — but cannot distinguish "no difference" from "a real
> difference, correctly priced". Do not let the summary blur this.
>
> ### 2. Pre-specify, then declare any deviation
>
> Commit in writing before analysing:
> - the estimand in plain words (population, period, comparison, outcome);
> - the single primary outcome;
> - the equivalence margin — the smallest difference that would matter
>   practically — stated *before* you see a result;
> - the stratification and the sensitivity checks you will run regardless of
>   what the primary result shows;
> - what result would falsify your expected conclusion.
>
> If you later run something the data prompted, label it exploratory. Do not
> present a post-hoc analysis as though it were planned.
>
> ### 3. Audit the data
>
> - Recompute every derived column from its own inputs; report agreement to a
>   stated tolerance.
> - Determine whether expected wins is normalised. An overall A/E near 0.85
>   implies a ~17% overround sitting in an un-normalised Σ(1/SP). Say which it
>   is. If un-normalised, check whether the groups sit in different field
>   sizes, because overround scales with runners and would depress one group's
>   A/E by arithmetic alone.
> - Establish that the expectation is built from each group's own rides, not a
>   pooled model.
> - State exactly what each column counts: runners or races, wins or placings.
> - State the date range. If it spans more than five years, split by era and
>   show the trend — participation and quality have both moved.
>
> Exclude anything that fails the audit, and explain the exclusion.
>
> ### 4. Analysis — required elements
>
> 1. Confidence intervals on **differences**, never two intervals side by side.
> 2. Equivalence testing (TOST) for every null claim, against the pre-stated
>    margin. Report nulls as bounds: "the data rule out any difference larger
>    than X", not "not significant".
> 3. A clustering correction. Rides share jockeys, trainers, horses and races,
>    and within a race exactly one runner wins, so outcomes are negatively
>    correlated by construction. Use cluster-robust standard errors, or a
>    design-effect multiplier if the data are pre-aggregated, and present
>    results at design effect 1.0 and 2.0.
> 4. Direct standardisation of any aggregate where the groups have different
>    stratum mixes. Name the reference mix. Do it in both directions.
> 5. **Pool across strata rather than counting significant ones.** Report an
>    inverse-variance pooled estimate with a CI and I², plus a sign test on
>    directional consistency. If you also report per-stratum tests, apply
>    Holm-Bonferroni and give raw and adjusted counts together.
> 6. Effect sizes in decision units — absolute, relative, and translated
>    ("about N fewer winners per thousand rides").
> 7. **Never quote the arithmetic mean of odds.** Report the mean of implied
>    probabilities. The two differ by more than a factor of two on this data.
>
> **The highest-value re-cut available: stratify by starting price, not only by
> Official Rating.** OR is coarse, lagged and set by a handicapper; price is
> the market's live continuous assessment. Comparing A/E within price decile
> simultaneously tightens the ability control, handles the favourite–longshot
> bias and exposes the overround problem. Run it if the data allow, and say so
> if they do not.
>
> Also run, where the data allow: stratification by race class, field size,
> era, and surface; and the analysis restricted to riders matched on career
> rides or claim.
>
> ### 5. Confound register
>
> Produce a table: confound | controlled? | **direction of bias** | how
> handled. The direction column is mandatory.
>
> Include at minimum: mount quality; rider career stage and experience; claim
> allowance; race class; field size and overround; favourite–longshot bias;
> era; course, going and trip; confined amateur or lady riders' races.
>
> **Career stage is likely the largest uncontrolled confound and must be
> addressed explicitly.** The GB Flat female cohort skews heavily toward
> apprentices, amateurs and low-volume licences; the male cohort contains the
> entire senior professional elite. A raw comparison is substantially an
> experience comparison wearing a sex label, and that alone can generate a
> within-band win-rate gap without either allocation bias or a sex difference.
> Match on career rides or claim if the data allow. If not, say the analysis
> compares cohorts, not sexes, and title it accordingly.
>
> Where a confound biases *against* your conclusion, say so explicitly — it
> converts the finding into a lower bound, which is the strongest claim
> observational data can support.
>
> ### 6. Literature
>
> Verify every citation against the actual abstract or paper. For each record:
> sample size, population, country, code, period, design, and the headline
> number **in the paper's own units**. Flag anything you could not verify.
>
> Check specifically that the study is *about* what you are citing it for — a
> large number in an abstract may belong to a brief secondary analysis inside a
> much narrower study.
>
> Search for work published since the most recent citation you hold. A
> literature section that misses a recent paper on precisely this question,
> especially one using a design the note calls hypothetical, is an avoidable
> weakness.
>
> Distinguish throughout: studies testing *performance once mounted* versus
> studies testing *access to mounts*. They answer different questions and the
> findings differ by racing code and jurisdiction. Note where a result is
> segment-specific rather than general, and do not let a post-hoc "consistent
> with" do the work of a pre-stated prediction that held.
>
> ### 7. Adversarial pass, before writing
>
> Answer in the note:
> 1. **Steelman the opposite conclusion using this same data.** The strongest
>    version: *the market is efficient, has observed these riders for two
>    decades, and prices female-ridden runners longer because they genuinely
>    convert less often; A/E parity is exactly what an efficient market pricing
>    a real difference looks like.* Engage that argument. Either produce a test
>    that discriminates, or state that both readings survive.
> 2. Which single sentence in your draft outruns the evidence? Rewrite it.
> 3. What would a racing professional say you clearly do not know about the
>    sport? Name those things in the sport's own vocabulary.
> 4. Which number, if wrong, changes the conclusion? State your confidence.
>
> ### 8. Write-up
>
> Structure: question as estimand → what this design can and cannot establish →
> headline findings with CIs on differences and nulls as bounds → data and
> audit → analysis (pooled first, then strata, then sensitivity) → confound
> register → steelmanned alternatives → what would settle it, specified
> precisely enough to be commissioned → verified literature → falsification
> statement → reproducibility appendix.
>
> **Hard constraint: the summary may contain no claim stronger than the
> analysis section supports.** Read the summary in isolation and check every
> sentence against the body.
>
> Do not rank explanations the design cannot rank. If three mechanisms fit
> equally, say three fit and say what would separate them. "The most likely
> explanation is…" requires a discriminating test, not a plausibility
> judgement.
>
> UK English throughout — realise, analyse, programme. Plain enough for a
> racing professional without a statistics degree; tight enough that a
> statistician finds nothing to correct. Show your working for any figure a
> reader might want to reproduce.

---

## Part 3 — Generic template

Swap the domain specifics; the skeleton transfers to any contested group
comparison on observational data.

> You are producing an analytical note on **[question]** for **[audience]**.
> Some readers will want it to be wrong. Write it so a hostile expert cannot
> find a hole you have not already found and disclosed.
>
> 1. **Identification first.** State which explanations the observed pattern is
>    consistent with, and which this design can separate. If the comparison is
>    benchmarked against a market- or model-implied expectation, state
>    explicitly that this tests the benchmark's calibration, not the groups'
>    underlying quality.
> 2. **Pre-specify** estimand, primary outcome, equivalence margin,
>    stratification, sensitivity checks and falsification criterion. Declare
>    any later deviation as exploratory.
> 3. **Audit** every derived column by recomputation; check normalisation;
>    establish what each column counts; state the period and split by era.
> 4. **Analyse** with: CIs on differences; TOST for nulls; a clustering
>    correction with results at two design effects; direct standardisation;
>    pooled estimates with I² and a directional sign test rather than counts of
>    significant strata; Holm on any per-stratum tests; effect sizes in
>    decision units. Stratify by the benchmark itself, not only by your control
>    variable. Never quote the arithmetic mean of a right-skewed variable.
> 5. **Confound register** with a mandatory direction-of-bias column. Include
>    the composition confound: is the group label partly a proxy for experience,
>    tenure, vintage or age? Name confounds that cut against your conclusion —
>    they make the finding a lower bound.
> 6. **Verify every citation** against the source: sample, population, period,
>    design, headline number in the paper's own units. Search for work published
>    since your most recent citation.
> 7. **Red-team**: steelman the opposite conclusion on this same data; find the
>    one sentence that outruns the evidence; name what a domain expert would say
>    you do not know; identify the load-bearing number.
> 8. **Write** to the structure above. The summary may contain no claim stronger
>    than the analysis supports. Do not rank explanations the design cannot
>    rank. UK English.
