# Measurement — running the review

Read this in Review mode. `scripts/tracker.py report` does the arithmetic; this covers
what the numbers mean and what to do about them.

## The four metrics

The report specifies four additions, none needing anything beyond a spreadsheet. The
tracker implements all four.

1. **Reply-to-view ratio, per post.** Separates genuine conversation (the flagship
   pattern) from view-only algorithmic reach (the reactive pattern). This is the single
   most useful number, because raw views conflate the two.
2. **Email sign-ups since last review.** Once capture is live, this is the first real
   owned-audience number Cutting Comment will ever have had. Enter it manually at each
   review — it comes from the site, not from X.
3. **Citations logged.** Every quote, repost, or mention by a named third-party account,
   journalist or publication, dated and linked.
4. **Split reporting by post type.** Reach, conversation, and relationship posts judged
   separately.

## Benchmarks

From the August 2026 sample. These are a starting line, not a ceiling — replace them
with Ed's own trailing medians once the log has 20+ posts, and say so when you do.

| Format | Benchmark | Judge on |
|---|---|---|
| Flagship | 3,499 views, 6 replies (≈0.17% reply-to-view) | Reply-to-view ratio |
| Reactive | 9,453 views, low single-digit replies | Reach first, then whether the follow-up earned replies |
| Relationship reply | 68–142 views | Who replied, not how many |
| Retired (generic) | 142 views | Should not appear at all — flag if it does |

The reason for separate bars is the report's own warning: judging all three against one
benchmark is how a working format gets mistaken for a failing one. A relationship reply
at 68 views is doing its job.

## Review procedure

Weekly (five minutes) and monthly (proper read).

**Weekly:**
1. Append the week's posts with settled metrics (24–48h old).
2. Log any citations. Prompt Ed on follow-ups — thanking the account, or noting a
   contact worth building.
3. Note any article that went out without a flagship post. That's the leak.

**Monthly:**
1. Run `tracker.py report --days 30`.
2. Read each format against its own bar.
3. Report email sign-ups and citations first, view counts second. If those two aren't
   moving, a high-view month is not a good month — say so plainly.
4. Look for the pattern behind outliers rather than the outlier itself. One post at
   12,000 views tells you less than three flagships holding above 0.15% reply-to-view.
5. Close with a concrete next fortnight: which articles need flagship posts, which
   citations need following up, which relationships are worth a direct reply.

## The 90-day cadence

The report frames this as a reset, not a relaunch — the format that already works gets
repeated deliberately, and what changes is the follow-through.

| Phase | Weeks | Focus | Output |
|---|---|---|---|
| **Reset** | 1–2 | Audit the last 90 days against the format table; retire the generic announcement format; get email capture live on the site | Posting checklist; capture live |
| **Build** | 3–8 | One rhetorical flagship post per major article, each paired with a quote-card; log every third-party citation as it happens | 6–8 flagship posts; citation log started |
| **Prove** | 9–12 | First lead-magnet campaign — offer a compiled governance briefing (the existing 25,000-word RIG strategic report is ready-made material) for an email address | Sign-up figures for the first magnet |

Track which phase Ed is in and say so in each review. The phases have different success
conditions: nothing in weeks 1–2 should be judged on sign-ups, because capture isn't
live yet.

## When the data contradicts the strategy

The strategy was built on six public posts, and the report names that as its own biggest
limitation. Once the log holds real numbers, they outrank it. If flagships stop
outperforming, or a retired format works, say so — that's the log doing exactly what it
was built for, and it means the strategy is due a refresh via `racing-influence-strategy`.
