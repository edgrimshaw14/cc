# Report structure — the analyst dossier

Ed chose the "analyst dossier" register: rational, objective, evidence-led, built
like a professional analyst's profile rather than opinion journalism. Use British
English spelling throughout (realise, analyse, favour, programme, etc.).

## Section order

1. **Executive summary.** 5–8 bullet points, the headline findings only — the ones
   that would change what someone does with this trainer (bet on/against, watch for
   a specific angle, follow into a specific race type). Write this last, after the
   analysis is done, so it reflects what was actually found rather than what was
   expected going in.

2. **Career overview.** When the trainer started, licence/premises history, any
   succession, roughly how the operation has grown or shrunk (runners/year as a
   string-size proxy), and a simple era segmentation if the data supports one (e.g.
   "early years 2006–2012", "breakthrough 2013–2017", "current era 2018–present") —
   base the era boundaries on where the yearly numbers actually show a step change,
   not on arbitrary equal splits.

3. **Core performance metrics.** Overall strike rate, place %, ROI at SP, A/E, with
   the year-by-year trend and what it shows about direction of travel.

4. **Conditions breakdown.** Course, going, distance, class — tables with n, win %,
   shrunk win %, IV, A/E for each. Lead the prose with the patterns that survive at
   a reasonable sample size; mention the small-sample ones with the caveat attached.

5. **Race-type & big-race record.** Handicap vs conditions form; Pattern/Graded
   record; the highest-value wins and near-misses (`highlights.top_by_prize`),
   narrated with the actual context of what those races were (verify festival/big
   race identification against known fact rather than assuming from course name
   alone — see the verification note below).

6. **Seasonal & fitness patterns.** First-time-out form, days-since-run bands,
   month-of-year pattern if one exists.

7. **People.** Stable jockey relationship(s) and how their record compares with
   other bookings; key owners and their share of the string.

8. **Market behaviour.** A/E and ROI as the headline value read; equipment-change
   signal; market-move signal (or a note that it's skipped, with why).

9. **Benchmarking.** The trainer against their own history (IV) and against the
   market's pricing (A/E) at minimum; against a peer group only if Ed supplied
   peer-comparison data.

10. **Data quality & limitations.** State plainly, near the top of this section, not
    buried: which source files were used, what date range they actually cover, which
    canonical fields were missing and which angles that skipped, and the shrinkage
    constant used. A reader should be able to tell exactly how much to trust each
    number without re-deriving it.

11. **Verdict.** The angles worth acting on, ranked by strength of evidence (sample
    size and consistency), each stated as a clear claim with its confidence — this is
    where "rational, objective" pays off: say what the evidence supports, not more
    and not hedged into uselessness either.

12. **Appendix.** The full data tables behind every section, for reference.

## Verifying biographical/contextual claims

Anything about the trainer's career that *isn't* derived from the runner data —
when they took out a licence, a change of yard, notable owners' relationships,
whether a course+date combination is actually a specific festival meeting — is a
factual claim that can be wrong if pulled from memory. Verify it (web search, or the
`research-challenge` skill if the draft is close to final) before it goes in the
report, and say plainly if something couldn't be confirmed rather than stating it
with unearned confidence.

## Delivery

Both formats requested, from the same underlying `metrics.json`:

- **`.docx`** — use the `docx` skill. Proper heading levels matching the section
  list above, real tables (not screenshots), so it's editable and ready to hand to
  an editor or publish from directly.
- **Artifact dashboard** — an HTML page (load `artifact-design` and `dataviz`
  before building it) with the year-by-year trend as a line/bar chart, the
  conditions breakdowns as small multiples or a sortable table, and the executive
  summary up top. This is for quick visual review, not a replacement for the
  written narrative in the docx — don't compress the analysis to fit the dashboard;
  the dashboard is a companion view onto the same numbers.

Give both the same title (trainer name + "Analyst Dossier") and keep the headline
figures consistent between them — if the docx says A/E 1.14, the dashboard must too.
