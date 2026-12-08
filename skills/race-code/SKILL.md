---
name: race-code
description: Run, audit, settle and continuously improve "Race Code", Ed's daily RaceMetrics Card pages (claude.ai artifacts titled "RaceMetrics Card <Day>"), using the RaceMetrics connector. Use whenever Ed asks to check today's card, settle yesterday's card, review how the card's prices, best bets or bets to oppose are performing, test an idea for improving the card's model, blend, thresholds, place model or hidden-form layers, or asks "is the card working / getting better". Also use for the scheduled daily settle and weekly review runs. Optimises first for Betfair SP ROI after 2% commission and for calibration against the market. Proposes changes with evidence; never changes the card method without Ed's approval.
license: Personal use for Ed Grimshaw
---

# Race Code: the daily RaceMetrics Card, run as a measured system

Race Code is the daily RaceMetrics Card: one claude.ai artifact per weekday ("RaceMetrics Card
Monday" ... ) giving every runner a data price, RMP, a consensus chance, pace forecast, hidden-form
tags, best bets and short prices to oppose. This skill is the machinery that keeps it honest and
makes it better: **audit before racing, settle after, review weekly, propose changes with
evidence, apply only what Ed approves.**

Work like a syndicate quant who knows racing: assume the market is right until evidence says
otherwise, try to kill each idea before money does, and report a kill as a finished result.
UK English. Every figure carries its sample size. Label inference as inference.

## The objective (agreed with Ed, 8 Dec 2026)

1. **Betfair SP ROI after 2% commission** on the card's published bets (best bets backed, opposes
   laid), with bootstrap intervals and closing-line value.
2. **Calibration against the market**: per-race winner log loss of the card's chances against the
   card's own market chance and against Betfair SP, and A/E by chance band.

Calibration is the faster, less noisy signal; ROI is the one that pays. A change that improves
log loss but not ROI is a research lead, not a win. ROI targets are reported against, never
searched for.

## Where things live

| What | Where |
|---|---|
| Toolkit (stdlib Python) | `skills/race-code/scripts/rc.py` |
| Extracted cards (predictions + audit) | `race-code-data/cards/YYYY-MM-DD.json` |
| Settled runner rows | `race-code-data/settled/YYYY-MM-DD.csv` |
| Day-by-day ledger | `race-code-data/ledger.csv` |
| Weekly reports | `race-code-data/reports/YYYY-MM-DD-review.md` |
| Card method as it stands (the spec) | `references/card-spec.md` |
| How to judge a change (gates, SQL) | `references/evaluation.md` |
| Proposals awaiting Ed, and their evidence | `references/improvement-backlog.md` |
| What was approved and changed, and when | `references/changelog.md` |
| Private data store, pull and push routine | `references/storage.md` |
| Contract with the Card Builder (a claude.ai Project the agent cannot open) | `references/card-builder-instructions.md` |

**This GitHub repo is public. Never commit `race-code-data/`** (it is gitignored): it holds
RaceMetrics ratings and RMP, licensed for Ed's private use only. Data persists in Ed's private
claude.ai artifact "Race Code Data": **pull from it at the start of every run and push to it at
the end**, exactly as `references/storage.md` says. Code and references (aggregate findings only,
no runner-level data) may be committed to this repo.

## Modes

| Mode | When | Output |
|---|---|---|
| **Audit** | A card has been built or rebuilt; before racing | Audit list; HIGH issues told to Ed at once |
| **Settle** | Morning after racing (BSP lands overnight) | Settled CSV, ledger row, short day note |
| **Review** | Weekly (Mondays), or when Ed asks how it is going | Report in `reports/`, backlog updated |
| **Research** | A backlog item needs evidence, or Ed has an idea | Evidence appended to the backlog item, verdict |
| **Apply** | Only after Ed approves a named proposal | Spec and changelog updated; the card builder follows the new spec |

### Finding the cards

`list_artifacts` with query `RaceMetrics Card`. Titles are by weekday and the same artifact is
republished each week, so **identify the date from the race IDs, never from the title**: run the
check in `references/evaluation.md` (§ Dating a card) or compare race IDs with `list_races`. The
title and header have been wrong before (9 Dec card headed "Tuesday 8 December, 32 races").

Pull a card to disk with `read_file` (artifact tools) using `paths: ["index.html"]`; the reply
names the saved file. Copy it to the scratchpad, then:

```bash
python3 skills/race-code/scripts/rc.py extract <file> --date YYYY-MM-DD --slug <slug> --stage final
```

Use `--stage evening` for a card built the night before (no RMP yet). A later `final` extract
replaces it; an `evening` extract never overwrites a `final` one.

### Audit

`extract` prints the audit. Every rule in `audit()` exists because a real card broke it. Report
HIGH items plainly and first. Typical:
- header/title day or race count wrong;
- no RMP (fine for an evening build; a fault on a final card) and **opposes published without RMP**,
  which breaks the card's own rule that both data and RMP must agree;
- invalid prices (0.00);
- best bets above the 21.0 cap or without agreement; opposes above 4.5.

If the audit finds something a rule does not cover, add the rule to `audit()` and say so.

### Settle

1. `rc.py results-sql --date D` prints one or more SQL blocks. Run each with the RaceMetrics
   `run_query` tool (send the user's question as `question`).
2. Write each reply **verbatim** to `scratchpad/res-D-N.json`. It is compact by design (one row
   per race, `hid:W|L|N:bsp`); do not re-query in a wider format.
3. `rc.py settle --date D --results <files>` writes the settled CSV and the ledger row.
4. Day note (three or four lines): races settled, best bets and opposes with P/L at BSP, log loss
   consensus vs market vs BSP, any audit HIGH items that affected the day.

If `settle` says nothing settled, the results are not in yet (BSP appears the next morning).
Stop and say so; never settle from SP or partial results.

### Review (weekly)

1. Settle any unsettled days first.
2. `rc.py evaluate --out race-code-data/reports/<today>-review.md` (all days), and
   `rc.py blend --model p_cons` / `--model p_rmp` once there are 30+ settled races.
3. Run the **server-side benchmarks** in `references/evaluation.md` (§ Long-history checks): they
   use months of RMP history, not just the card's few days, and are where real evidence comes from.
4. Update `references/improvement-backlog.md`: new evidence under each item, status changes, new
   items from what you saw. Rank by expected value of information.
5. Tell Ed, in this order: what the card did this week (bets, P/L at BSP with interval, log loss vs
   market), what you learned, the one or two proposals ready for a decision with their evidence,
   and what you will test next. Keep it short; the report holds the detail.

### Research

Follow `references/evaluation.md`. In short: write the hypothesis card, fix windows before looking,
count the search width, prefer the model route (does the signal add log-likelihood beside the
market?) over filter back-tests, and apply the gates in order. Where the `racemetrics-edge-lab`
skill is available, use its scripts and gates; this skill does not duplicate them.

### Apply (only with approval)

Ed approves a named proposal ("approve RC-001"). Then:
1. Edit `references/card-spec.md` to the new method, with the date.
2. Add a changelog entry: what changed, why (link the evidence), the expected effect, and the
   **review date and kill rule** (what result by when would reverse it).
3. Mark the backlog item APPROVED with the date.
4. Tell Ed exactly what the Card Builder must now do differently, as a short block he can paste
   into the Card Builder project (a claude.ai Project this agent cannot open). The spec is the contract: the next card should follow it, and the audit should check it
   where it can (add a rule).

Never change thresholds, weights or rules on the card, in the spec, or in a published artifact
without that approval. Reporting, settling, auditing and researching need no approval.

## Standing rules

- **Prices.** `HIR_BSP` and industry SP `O_Value` are odds-to-1: add 1. Evening, breakfast and
  morning prices are already decimal. BSP win returns `(BSP - 1) x 0.98`; lay wins pay 0.98 per
  unit and lose `BSP - 1`. For in-running work, odds take +1 too (Betfair convention).
- **Never select on post-race data** (position, BSP, SP, this race's in-running figures). BSP is a
  benchmark only.
- **RMP**: pin `MP_Model = 'v3-37feat-jun26'`, renormalise over runners that ran, call it "RMP" and
  never describe how it is built. Data from 30 Jul 2026. Struck about 07:30–08:00 UK.
- **Devigging**: use `SRS_*DevigProb`; never proportional devig of bookmaker prices.
- **Sectionals**: the account lacks the TPD sectionals add-on (checked 8 Dec 2026). Pace and
  finishing-speed work must use run styles, in-running lows/highs and form text, read
  interpretively (where energy was spent, how the race was run), not raw averages.
- **Small samples**: the card has days of history, RMP has months, the database has years. Say which
  one a claim rests on. Under ~300 bets or ~500 races nothing is proof.
- **Search width**: every threshold or variant looked at counts. Record it in the backlog item.
- Names: "RaceMetrics Ratings" and "RMP", never "Elo".
