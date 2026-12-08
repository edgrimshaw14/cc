# Instructions for the Card Builder project (paste into its project instructions)

The Card Builder is a claude.ai Project that builds the daily RaceMetrics Card. The Race Code agent
cannot open Projects, so this block is the contract between them: the builder writes what the
agent needs into each card, and the agent audits and settles it.

---

## Race Code contract (keep this section in the project instructions)

Every RaceMetrics Card you publish must meet these rules. A separate Race Code agent audits each
card and measures it against results.

**Publishing checks**
1. Write the `<h1>` heading and the `<title>` from the race data: the card's own weekday and date,
   the true race count and the true meeting count. Never carry them over from a previous card.
2. Publish no best bet and no bet to oppose until RMP is present for every runner (RMP is struck
   about 07:30–08:00 UK). An evening build shows the prices and notes only, plus the line
   "Best bets and opposes follow once RMP is struck."
3. Show a missing price as "–", never 0.00. Every price stored in the data must be above 1.0.
4. Best bets: 21.0 or shorter, with data and RMP agreeing. Opposes: 4.5 or shorter.

**Model block (new).** Add one more constant to the card's script, beside `const D` and `const L`.
It records the model that produced that day's prices, so its performance can be tracked:

```js
const M = {
  "card_date": "YYYY-MM-DD",
  "stage": "evening" | "final",
  "built_at": "YYYY-MM-DDTHH:MM (UK)",
  "prices_used": "evening" | "10:30" | "...",
  "data_model": {
    "gb":  {"fitted_on": "YYYY-MM-DD", "races": 696, "window": "YYYY-MM-DD to YYYY-MM-DD",
            "features": ["power_rating", "..."], "coefficients": {"power_rating": 0.0, "...": 0.0},
            "recalibration": {"...": 0.0}, "cv_logloss": 1.912, "uniform_logloss": 2.071},
    "irl": {"...": "same fields"}
  },
  "blend": {"form": "linear" | "loglinear", "w_data": 0.75, "w_market": 0.25,
            "move_power": {"gb": 0.75, "irl": 0.90}},
  "consensus": "mean of blended data and RMP",
  "thresholds": {"value_each": 0.10, "best_min_chance": 0.10, "best_max_price": 21.0,
                 "oppose_max_price": 4.5},
  "spec_version": "YYYY-MM-DD"
}
```

Use the real values. If one is not known, write `null`; do not invent it.

**Following approved changes.** The method is recorded in the Race Code spec
(`skills/race-code/references/card-spec.md` in the GitHub repo edgrimshaw14/cc) and changes only when
Ed approves a proposal there (for example "approve RC-001"). When Ed tells this project a proposal is
approved, apply exactly what the spec now says and set `spec_version` to the date of that change.
