# Improvement backlog

One item per idea, failures included. Newest evidence at the bottom of each item. Ranked by
expected value of information. Status: RESEARCH LEAD · READY FOR DECISION · APPROVED · LIVE ·
REJECTED · REVERSED · PARKED. Ed approves by ID ("approve RC-001").

---

## RC-001 · Let the market lead the blend · READY FOR DECISION (RMP part)

**Hypothesis.** The card blends linearly 75% data / 25% market. The market is much sharper than
either model, so most of the weight should sit on the market, with the models as a modest tilt.
A log-linear blend (`p ∝ market^a · model^b`, normalised) is the standard form (Benter) and handles
longshots better than a linear average.

**Evidence, 8 Dec 2026** (server-side; GB and Irish; evening devigged market; RMP v3-37feat-jun26;
winner log loss per race, lower is better):

| Period | Races | RMP alone | Evening market | BSP (benchmark) |
|---|---|---|---|---|
| Aug–Sep 2026 | 2,285 | 1.9334 | 1.8610 | 1.7577 |
| Oct–7 Dec 2026 | 2,457 | 1.9190 | 1.8422 | 1.7308 |

RMP alone is worse than the evening market by 0.072 and 0.077 (SE about 0.011 each), so ~7 SE.

Blend grid, `eve^(1-k) · rmp^k`:

| Period | k=0 (market) | 0.10 | 0.20 | 0.25 | 0.30 | SE of k=0.20 gain |
|---|---|---|---|---|---|---|
| Aug–Sep | 1.8610 | 1.8569 | **1.8552** | 1.8553 | 1.8560 | 0.0021 |
| Oct–Dec | 1.8422 | 1.8375 | 1.8355 | **1.8354** | 1.8361 | 0.0021 |

RMP adds real but modest information: the best weight is 0.20–0.25 in both periods, with a gain of
0.0058 and 0.0068 (2.8 and 3.2 SE). Search width: 6 weights x 2 periods.

The card's own footer agrees in direction: its blended GB price scored 1.845 against 1.755 for the
10:30 market alone.

**Proposal.**
1. Replace "consensus = average of data and RMP" and the 75/25 linear step with a log-linear blend
   on the latest market chance: `p ∝ market^a · RMP^b · data^c`, normalised per race.
2. Start at a = 0.80, b = 0.20 for RMP (evidence above). Fit c for the card's own data price on the
   card builder's out-of-sample folds (no database history exists for it); until then, c = 0.
3. Re-derive value, best-bet and oppose thresholds on the blended chance (see RC-003), because the
   current ones are set against a chance that over-weights the models.

**Expected effect.** Fewer, better-founded disagreements with the market; best bets that need a
real price gap, not model noise. Log loss nearer the market's, not 0.09 worse.

**Still to show before LIVE (gate 3).** Whether the blended chance makes money at BSP when it
disagrees with the evening price (test C in `evaluation.md`). Next run.

**Kill rule if approved.** Reverse if, after 8 weeks or 400 races, the blended chance's log loss is
worse than the market's by more than 2 SE on the ledger.

---

## RC-002 · Publishing faults caught by the audit · READY FOR DECISION (process)

Found on the card for Wed 9 Dec (evening build):
- header and `<title>` say "Tuesday 8 December: 32 races, four meetings"; the data holds 38 races
  at five meetings (Dundalk, Hexham, Kempton, Leicester, Lingfield);
- **10 bets to oppose published with no RMP on any runner**. The rule needs the combined chance,
  so these rest on the data price alone;
- one runner priced 0.00 (14:24 Lingfield, Far Too Fizzy).

**Proposal.** The card builder generates the header and title from the data, publishes no best bet
or oppose until RMP is in, and shows a missing price as "–". The agent audits every card and flags
these as HIGH.

---

## RC-003 · Re-derive the best-bet and oppose thresholds · RESEARCH LEAD

The 10% / 10% / 21.0 / 4.5 thresholds were set against the over-weighted consensus. Once RC-001 is
decided, fix new thresholds on Aug–Oct history (discovery) and test once on November–December
(holdout), at BSP. Monday 7 Dec best bets: 10 bets, 1 win against 0.70 expected, +11.58 at BSP;
one 21.0 winner carried it. Noise at this size.

---

## RC-004 · Record the price actually available, and closing-line value · RESEARCH LEAD

The card picks at evening/10:30 bookmaker prices and settles at BSP. On 7 Dec the card's prices on
outsiders were far shorter than BSP (mean log price ratio about -0.6 for runners the model liked
most), so the evening price is not the price these bets would get. Proposal to test: record a
decision-time Betfair price (or treat BSP with a minimum price as the bet) and track CLV daily.

---

## RC-005 · Does the RMP tilt make money? · RESEARCH LEAD (next test)

Test C in `evaluation.md` on the RC-001 blend: Aug–Oct discovery, Nov–Dec holdout, margin fixed at
10% before looking, baseline beside it.

---

## RC-006 · Validate the hidden-form layers out of sample · RESEARCH LEAD

"Strong close from the front" (A/E 1.14) came from a second-pass split after a first pass over many
layers: wide search. Freeze the definitions, test on 2026 only (not used in the search), and track
the tags forward in the ledger. Note that no sectionals are on the account: finishing-speed layers
must come from in-running prices, run style and comments. Check that they do.

---

## RC-007 · Refit sample for the data price · RESEARCH LEAD

The GB data model is refitted weekly on 696 races. A weekly refit on so few races adds variance
that looks like information. Test a larger rolling window (several thousand races) with shrinkage
towards the previous fit, judged on out-of-sample log loss. Needs the card builder's fit code or
features: ask Ed.

---

## RC-008 · Each-way line · PARKED

Off since 8 Dec. Revisit after RC-001: the reported failure came from generous outsider win
chances, which RC-001 addresses. Needs Betfair place SP in the settle step (see the connector's
`betfair-place-sp` section).
