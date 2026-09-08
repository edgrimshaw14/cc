# The analytical framework

Every metric below is computed by `scripts/compute_metrics.py` from the canonical
CSV. This file explains what each one means, how it's calculated, and — as
important — what it doesn't tell you. Read this before writing the narrative so the
report states what the numbers actually support, not more.

## Core metrics (used throughout)

- **Strike rate (win %)** — wins ÷ completed runs. The basic form-book number.
- **Place %** — runs finishing 1st–3rd ÷ completed runs. A blunt each-way proxy;
  real place terms vary by field size and race type, which this doesn't model.
- **ROI % at SP** — level-stakes return from a flat £1 win bet on every run, at the
  recorded starting price: `(total returned − total staked) ÷ total staked × 100`.
  This is *not* what a real bettor would have achieved (no allowance for tax,
  exchange commission, price movement, or getting on before the price shortened) —
  treat it as a standardised comparison figure between trainers/conditions, not a
  literal profit claim.
- **A/E index (Actual vs Expected)** — actual wins ÷ expected wins, where expected
  wins = the sum of each run's implied win probability (`1 ÷ decimal SP`). An A/E
  above 1.0 means the trainer won more often than the market-implied probability
  suggested; below 1.0 means fewer. This uses raw implied probability including the
  bookmaker's overround, which is standard practice for this metric in racing
  analytics (Proform, Timeform and Racing Post A/E figures are computed the same
  way) — it is a measure of value *relative to the market's own pricing*, not a
  bias-free probability estimate.
- **Impact Value (IV)** — (win % within a subgroup) ÷ (win % overall for the same
  runs). An IV of 1.5 means the trainer wins 50% more often than their own average
  in that subgroup; 0.5 means half as often. IV isolates whether a *condition*
  matters, independent of how profitable the trainer is in general.
- **Shrunk win %** — the subgroup win rate pulled toward the trainer's overall win
  rate using empirical-Bayes shrinkage (see `statistical-rigour.md`). Report this
  alongside the raw win % for any subgroup under ~50 runs; it's the more honest
  number to lead with.

Every metric above is reported with its sample size (`n`) and a confidence band.
**Never quote a rate without its `n` in the same sentence.**

## The angles, and what drives each one

| Angle | Primary fields used | What it answers |
|---|---|---|
| **Strike rate & ROI trend by year** (`yearly`) | date, result, sp | Is the yard's form improving, flat, or declining? Career trajectory, not a single-number verdict. |
| **Course / going / distance / class splits** (`breakdowns.course` etc.) | course, going, distance, class | Where and under what conditions this trainer's runners over- or under-perform their own average (IV) and the market's expectation (A/E). |
| **Market value** (`overall.ae_index`, `roi_pct_at_sp`, plus by breakdown) | sp | Whether the market consistently prices this yard's runners fairly, generously, or meanly — the single most betting-relevant output. |
| **Seasonal & fitness angles** (`breakdowns.days_since_run_band`, `breakdowns.month`) | days_since_run, date | First-time-out form, form after a break of a given length, and any month-of-year pattern (e.g. a jumps yard that fires in the spring). |
| **Jockey & owner patterns** (`people.jockeys`, `people.owners`) | jockey, owner | Whether a particular stable-jockey pairing outperforms other bookings, and which ownership relationships carry the most/best-performing runners. |
| **Race-type & big-race specialism** (`breakdowns.race_type`, `breakdowns.pattern`, `highlights.top_by_prize`) | race_type, pattern, prize | Handicap vs conditions form; Pattern/Graded-race record; the biggest tests the yard has actually won or gone close in, ranked by prize money rather than assumed from memory. |
| **Intent & equipment-change signals** (`equipment_change`) | equipment, horse, date | Win rate in the run immediately after headgear is added, removed, or changed, vs no change — a classic "yard fancies this one" signal, computed per-horse chronologically, not just a blanket headgear-on/off split. |
| **Market-move signals** (`market_move`) | sp, opening_price | Win rate when a horse steamed in vs drifted vs stayed stable in the market between an early price and SP — skipped entirely, and said so, when no opening-price field exists in the export. |
| **Yard trajectory & succession** | *(not computed by script — see below)* | String size, prize-money trend, and any change of premises/ownership/succession over the period. |

### Yard trajectory & succession — handled differently

String size, total annual prize money, and succession events (a yard passing to a
son/daughter, a rebrand, a change of licence) aren't reliably present as clean
columns in a form-data export. Build this section from:

- **Runners per year** (derivable from the `yearly` breakdown's `n`) as a proxy for
  string size — rising runner counts over the years is a reasonable proxy for a
  growing operation, falling counts for a shrinking one.
- **Total prize money per year**, summable from the canonical `prize` field per year
  if present.
- **Publicly known career facts** (when the trainer started training, any handover,
  notable job changes) — these must be sourced, not inferred from the runner data.
  Use web search and state sources plainly; if a fact can't be verified, say it's
  unverified rather than asserting it. This is exactly the kind of claim that's easy
  to get wrong from memory and costly to get wrong in print — see
  `report-structure.md` on verifying biographical claims before they go in the
  dossier.

## Benchmarking

Resist hard-coding an external "average trainer strike rate" figure — it drifts by
year, by race type (Flat vs Jumps, handicap vs non-handicap), and by field size, and
a stale constant would misrepresent the comparison it's meant to support. Prefer:

1. **The trainer against their own history** — is this year/course/going/class
   better or worse than their own overall average (IV does this directly)?
2. **The trainer against the market's own pricing** (A/E) — this is a benchmark that
   doesn't need an external constant, because the market's implied probability *is*
   the benchmark.
3. **An explicit peer comparison only when Ed supplies the data for it** — e.g. a
   Racehorse Base "all trainers" query for the same race type/class/period. If that
   isn't available, say the benchmarking is against the trainer's own record only,
   rather than presenting an unsupported external comparison as fact.
