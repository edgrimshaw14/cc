# Card spec: the method the RaceMetrics Card follows

The contract between the Card Builder (a claude.ai Project; see `card-builder-instructions.md`) and this agent. The agent audits
cards against it and changes it only through an approved proposal (see `changelog.md`).

**Baseline: as documented on the card of 9 December 2026** (artifact "RaceMetrics Card Wednesday",
version 1796764479-ccb4), with the rules the 8 December card states. The card's own footer is the
source; where it is vague, that is noted.

## Inputs
- RaceMetrics connector: declarations, form, ratings, speed figures, Form Temperature, RMP.
- Prices: the evening price (night before) and the 10:30 bookmaker price, used as "the market"
  from about 10:55. Big moves are flagged Backed or Drifting.
- RMP: struck about 07:30–08:00 UK, renormalised over remaining runners.

## Data price
- Conditional logit on pre-race data only: Power Rating, speed figures (best 12 months, last time),
  PRC average, RaceMetrics, Future Form and horse rating ranks, last-run finish, absence, and in
  handicaps official rating.
- GB model refitted 8 Dec on 696 GB races; separate Irish model on 669 Irish races (Jan 2025 to
  Dec 2026), each with favourite–longshot recalibration. Refitted weekly.
- Reported out-of-sample (five-fold) log loss: GB 1.912 (uniform 2.071); Irish 2.085.
- Market steps: (1) **linear blend 75% data, 25% evening market** (margin removed); (2) market-move
  factor: chance x (evening price / 10:30 price)^k, k = 0.75 GB, 0.90 Irish, then renormalised.
  Reported: blend 1.858 → 1.845 with the move factor (GB); 10:30 market alone 1.755 (GB).
- "Pure" (unblended) data price shown under each price. Prices over 250 show as 250+.

## Consensus, value, best bets, opposes
- Consensus chance = average of blended data chance and RMP (renormalised).
- **Value / agreement**: both blended data and RMP make the runner at least 10% more likely than
  the raw evening price implies, with a combined chance of 8% or more.
- **Best bets**: agreement as above, each at least 10% better than the evening price, combined
  chance 10%+, price no bigger than 21.0. Ranked by Kelly fraction; top 10 for the day.
- **Bets to oppose**: runners at 4.5 or shorter whose combined chance falls furthest below their
  price; top 10. *Spec gap: the footer does not say opposes need RMP. The agent treats an oppose
  published without RMP as a fault, because "combined chance" requires it.*
- Edges are stated against evening prices; settlement is at Betfair SP (back, 2% commission) and
  lays at Betfair SP.

## Place model (each-way switched off)
- Discounted Harville (Lo, Bacon-Shone and Busche), powers 0.75 (2nd) and 0.70 (3rd/4th), fitted on
  772 GB/Irish races from June 2025 against BSP win chances; standard UK each-way terms.
- Each-way line off since 8 Dec until the results log shows it works.

## Hidden form (information only; changes no price)
- Layers tested on about 272,000 GB/Irish runners priced 1.5–51 (2024 to Nov 2026), kept if A/E
  clearly off 1 and stable by year, then split by run style, price and race type.
- Kept: strong close from the front (A/E 1.14, +17.6% at BSP), closing kick, wants further, and
  near-miss premium (negative).
- Dropped (A/E 0.98–1.02): class drop, jockey upgrade, trainer 28-day strike rate, and others.

## Other components
- Price reliability marker (debut, 1–2 runs, 180+/365+ days off, no figures): changes no price.
- Pace forecast: logistic model (last five run styles, led last time, pace-rating rank, field size,
  draw on AW), fitted on 2,000+ races; AUC 0.70 vs 0.68 for the old count. Shapes: Weak, Lone
  leader, Contested, Strong.
- Form Temperature over 14 days: 95+ hot, 75+ warm, 15 or below cold.
- Star = runner with the most exceptional data; a summary, not a tip.

## Publishing checks the card must pass (audited by `rc.py extract`)
- Header and `<title>` name the card's own day; header race and meeting counts match the data.
- Final cards carry RMP on every runner; no best bet or oppose without RMP.
- Every price a valid decimal (> 1.0).
- Best bets ≤ 21.0 with agreement; opposes ≤ 4.5.
