# Market- and model-implied baselines

Anything of the form "actual outcome divided by what the benchmark expected".
A/E in racing; risk-adjusted return versus benchmark in funds; expected goals;
observed-over-expected mortality. Same structure, same traps.

## What A/E is, and the one thing it is not

A/E = actual wins ÷ Σ(implied probability) across the qualifying runs. It
separates performance from opportunity: a raw strike rate conflates how good
the rider was with how good the horse was, whereas A/E asks only whether the
result beat what the price implied.

**It is not a skill measure.** It is a *calibration* measure. It tells you
whether the market's price was right, given the horse *and* the rider it
actually had. If the market prices the rider correctly, A/E is flat by
construction regardless of how much rider skill varies. See
`identification.md`, "the benchmark trap".

## Checks to run before quoting any A/E

**1. Recompute it.** Wins ÷ ExpWins against the reported figure, every stratum,
and state the tolerance. Non-negotiable.

**2. Check normalisation via the overround.** An efficient, normalised market
gives A/E ≈ 1.00 overall. Anything near 0.85 means expected wins is an
un-normalised Σ(1/SP), carrying the bookmakers' overround:

```
1 / 0.854 = 1.171  ->  a ~17% book, which is exactly typical of UK SP
```

Harmless for a like-for-like comparison where both groups get the same
treatment. **Not** harmless when the groups sit in different field sizes,
because the overround scales with the number of runners. If group A rides in
larger fields, its A/E is depressed by arithmetic before any horse runs.

Test it: compute A/E by field-size band. If the gradient is steep, normalise
(divide each race's implied probabilities by the book) and re-run.

**3. Check whose baseline it is.** Confirm the expectation is built from the
group's own runs and not a pooled model. If pooled, a group comparison is
partly circular.

**4. Watch the favourite–longshot bias.** UK win markets systematically
under-price short shots and over-price long ones, so A/E falls as price
lengthens. Any group riding longer-priced horses has a depressed A/E *from the
bias alone*.

This is directional and therefore useful. Female jockeys' mounts average 10.6%
implied win chance against 12.6% for male — meaningfully longer-priced. The FLB
predicts a lower female A/E. The observed A/E is equal or marginally higher.
**The confound runs against the finding, so the finding is a lower bound.**
That is a much stronger claim than parity on its own.

**5. Stratify by price, not only by the control variable.** This is usually the
single highest-value re-cut available from existing data. Official ratings are
coarse, lagged and set by a handicapper; price is the market's live, continuous
assessment. Comparing A/E within price decile is a far tighter control than
comparing within rating band, and it addresses the FLB and the overround at the
same time.

**6. Do not dismiss the Betfair figure too fast.** A BSP-derived A/E of exactly
1.00 for both groups may be a construction artefact — or it may be a
commission-adjusted exchange market, which has no overround in the bookmaker
sense and *should* calibrate to 1.00. If so it is the stronger result, not the
weaker one. Establish which by checking how the provider builds expected wins
before discarding it.

## Sample-definition traps specific to racing

- **Amateur and lady riders' races.** Confined races have no male comparator by
  definition and a distinct quality profile. Include or exclude deliberately
  and say which.
- **The claim allowance.** Apprentices claim 3, 5 or 7lb. If one group claims
  disproportionately, its mounts carry less weight — the market prices this,
  but rating-band matching does not.
- **Race class.** Handicaps, maidens, novices, sellers, claimers, conditions
  and Group races have very different A/E profiles. A rating band is not a
  substitute for class.
- **All-weather versus turf**, and course. Ride distributions are not random
  across either.
- **Non-runners and withdrawals**, which change the book after prices are set.
- **Era.** Participation, quality and market sophistication have all moved
  substantially over any twenty-year window. Pooling hides trends and a
  reviewer will ask for the split.

## The same traps outside racing

| Racing | Finance | Sport | Health |
|---|---|---|---|
| A/E vs SP | Return vs benchmark | Goals vs xG | Observed vs expected mortality |
| Overround | Fees and spread | Model calibration | Case-mix adjustment |
| Favourite–longshot bias | Low-beta anomaly | Shot-quality model bias | Coding intensity |
| Ratings are lagged | Style drift | Ratings lag form | Severity coded after admission |
| Composition by class | Survivorship in fund universes | Fixture strength | Referral patterns |

The finance parallel is worth holding onto: a fund matching its benchmark's
risk-adjusted return does not tell you the manager has no skill. It tells you
the benchmark was appropriate. If the benchmark already embeds the manager's
style, you have measured the benchmark.

## Getting from A/E to an allocation question

A/E cannot test how units were assigned to groups in the first place — that
happens before any price is struck. To reach the allocation question you need,
in ascending order of strength:

1. **Price-conditioned comparison** — does the gap survive at equal price?
2. **Trainer fixed effects** — does it survive within the same yard?
3. **Booking-type markers** — stable first-choice versus substitute versus
   claiming booking.
4. **Same-unit comparison** — the identical horse under both conditions.

All four need runner-level data with identifiers. Pre-aggregated band exports
cannot support any of them, and no amount of analysis will change that. Say so
and specify the pull you would need.
