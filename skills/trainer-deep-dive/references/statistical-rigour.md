# Statistical rigour

Ed reads this as an analyst, not a punter looking for a story — the discipline that
matters most here is not overstating what a small sample supports. This file sets the
rules the report has to follow.

## Sample-size confidence bands

`compute_metrics.py` labels every stat block with a confidence band based on `n`:

| n | Label | How to write about it |
|---|---|---|
| < 20 | very low | Mention if genuinely interesting, but explicitly flag as anecdotal — "on a small sample of N runs" — never as a standalone conclusion. |
| 20–49 | low | A lean, not a finding. Fine to note as "worth watching" but pair with the shrunk rate, not the raw one. |
| 50–99 | moderate | Can be stated as a real pattern with the sample size given. |
| 100+ | reasonable | Can be stated with normal confidence, still with `n` shown. |

Never drop the `n` from a sentence that states a rate. "Wins 40% at Cheltenham" is a
materially different claim at n=5 than at n=50, and the reader can't tell which
without being told.

## Why shrinkage, and what it's doing

Splitting 20 years of data into course × going × distance × class × month buckets
produces a lot of small subgroups. Read naively, small subgroups regularly throw up
extreme rates (a 3/3 record reads as "100% strike rate") that are mostly noise.

`compute_metrics.py` computes an empirical-Bayes shrunk rate for every breakdown:

```
shrunk_rate = (wins + k × overall_rate) / (n + k)
```

with `k = 15` by default (`--shrink-k` to change it). This pulls small subgroups
toward the trainer's overall win rate and leaves large subgroups almost unchanged —
mechanically the same idea as the shrinkage used in the `racecard-model` skill's
7-pillar scoring. When a subgroup's raw and shrunk rates diverge a lot, that gap
*is* the signal: it's telling you how much of the raw number to trust. Report both
where the gap matters.

## Pre-registered angles, not data-dredged ones

The angle list in `analytical-framework.md` is fixed before the data is seen. Don't
go looking for whatever cross-tab happens to produce the most extreme number and
present it as the headline finding — that's a classic multiple-comparisons trap:
slice 20 years of data enough ways and *something* will look dramatic by chance.
Work through the pre-specified angles, report what's actually there (including "no
meaningful pattern" where that's true), and only flag an unplanned pattern as
noteworthy if it also holds up at a reasonable sample size and survives an obvious
sanity check (does it still hold with the two biggest outlier runs removed?).

## Correlation, not causation — especially here

Two angles are particularly prone to being over-read as causal when they're really
descriptive:

- **Equipment changes.** A higher win rate after headgear is added doesn't
  establish that the headgear caused it — trainers often add headgear precisely
  when a horse is already working well at home, so the change and the improvement
  can share a common cause rather than one driving the other. Present it as "this
  yard's record after adding headgear" (association), not "headgear makes this
  yard's horses win" (causal claim).
- **Market moves.** A market steamer winning more often is at least partly
  mechanical — money moves toward horses that look more likely to win, so the
  market move and the result share information, not just influence. It's still a
  legitimate angle (the market is often right, and profitable, to follow), but
  frame it as "the market's late move has historically been informative for this
  yard," not as an independent confirmation.

## The A/E overround caveat, stated plainly

A/E as computed here uses raw `1 / decimal odds` as implied probability, which
includes the bookmaker's margin (overround) rather than the "true" probability with
that margin removed. A true field-level de-vig would need the full field's odds for
every race, which a trainer-only export doesn't provide. This is the accepted
convention for A/E in racing analytics for exactly that reason — say so once in the
report's methodology note, and don't present A/E as a precision-adjusted true-odds
figure.

## What this section is not

None of the above is a reason to hedge every sentence into meaninglessness. Ed wants
rational, evidence-based, direct conclusions — the discipline here is about knowing
*which* conclusions the data actually supports at what confidence, then stating
those plainly, not about qualifying everything equally.
