---
name: adversarial-review
description: Runs a multi-expert adversarial review of any piece of writing or AI output — an article, report, analysis, code, argument, plan, or claim — by assembling 3-4 domain experts suited to THAT specific content (chosen fresh each time, not a fixed panel) who each test the claims for internal consistency, verify what's actually supported by evidence versus merely asserted, and actively try to falsify the piece by steelmanning the strongest counter-argument and hunting for its weakest link. Synthesizes the expert passes into one verdict: where they agree it holds up, where they converge on the same weakness (the highest-confidence problems), where they conflict, and an overall robustness rating. Use this whenever the user wants a piece of writing, an AI-generated answer, an article, a report, an argument, a plan, or an analysis "stress-tested", "red-teamed", "critiqued properly", "fact-checked", "pressure-tested", checked for holes, checked before publishing, or wants to know "is this actually right", "poke holes in this", "what would an expert say is wrong with this", or "play devil's advocate on this". Also trigger when the user pastes an AI response (their own or another model's) and asks whether it can be trusted, or hands over a draft and asks for a genuinely critical second opinion rather than encouragement. Supports a quick pass or a deep audit, lets the user name specific expert lenses or domain angles to prioritize, and can re-run after a revision to check whether the flagged weaknesses were actually fixed. Not for style/grammar polish or incremental refinement toward existing criteria (see continuous-improver) — this is specifically about recruiting adversarial expert judgment to find out whether the substance is actually defensible.
license: Personal use for Ed Grimshaw
---

# Adversarial review

Given any piece of writing or AI output, this skill does not proofread it and does not
politely suggest improvements. It puts the substance in front of people who have a
professional reason to disagree with it, and reports what survives.

## The one thing to understand first

Most review is agreeable by default — a model asked to "check this" tends to find a
few phrasing nits and confirm the rest, because agreement is the path of least
resistance and disagreement risks sounding unhelpful. That tendency is the exact
failure mode this skill exists to correct. The job here is to find out whether a
piece would survive contact with someone qualified and motivated to find out it's
wrong — not to make the user feel good about it, and not to manufacture disagreement
where none is warranted either. If a piece is genuinely solid, the right output says
so plainly, with the reasoning that earned that verdict. False balance is as much a
failure as false confidence.

This is different from two other tools in this toolkit. `continuous-improver` polishes
a draft against a quality bar the user already has in mind — iterative refinement.
`code-review` and `security-review` check code against correctness and safety
practice. This skill is for substance: is the argument, analysis, claim, or plan
actually right, and what would have to be true for it to be wrong. It works on
anything with a claim in it — an article, a financial analysis, a policy argument, a
piece of code, a strategy document, an AI-generated answer — because the method
(assemble the right adversaries, then test/verify/falsify) doesn't depend on the
subject matter. Only the panel does.

## Read it properly first

Read the whole piece before assembling anyone. Note every checkable claim, every
number, every place a conclusion is asserted rather than derived from what came
before it, and every assumption the piece is quietly resting on. This is the raw
material the panel works from — an expert can't find the weak joint in an argument
you haven't actually traced yourself.

## Step 1 — Assemble the panel: 3-4 experts, chosen for this piece

There is no fixed panel. A financial article, a piece of Python, a political column,
and a marketing plan each fail in different ways and need different adversaries. The
panel-selection step is what makes this skill work generically instead of needing a
separate version per domain — so treat it as real reasoning, not a formality.

Ask: given what this piece actually claims, who is most likely to be right that it's
wrong, and for a different reason each? Aim for range, not redundancy — four experts
who'd all raise the same objection are one expert with three costumes. Useful axes to
pull from when choosing:

- **A domain practitioner** — someone who actually does the job the piece describes
  (a trader, a clinician, a working engineer, a horse racing form analyst). They catch
  the error that looks fine on paper and wrong to anyone who's done the work.
- **A methodologist / quant** — checks whether the numbers, statistics, logic, or code
  actually do what's claimed. Follows the arithmetic and the causal chain, not the
  prose around it.
- **A skeptic with an adversarial incentive** — someone who would be professionally
  motivated to find the piece wrong: a regulator, a short-seller, a rival publication's
  fact-checker, a hostile reviewer. This lens exists specifically to counteract the
  agreeableness problem above.
- **An adjacent-domain challenger** — someone whose expertise is one step removed from
  the obvious one, who attacks from an angle the piece never anticipated (a lawyer
  reading a business plan for exposure the founders didn't consider; a historian
  reading a trend piece for a pattern that already failed before).

Four is a ceiling, not a target — three well-chosen, genuinely distinct experts beat
four where the fourth is padding. `references/panel-selection.md` has worked examples
across finance, code, journalism/opinion writing, science and medicine, policy, legal,
marketing copy, and general argument/essay — read it when the right panel isn't
obvious, or when the piece spans more than one domain and the selection is a judgment
call.

State the panel before running it: name each expert's role and one line on why they're
the right adversary for this specific piece, the same way you'd name who's being
tagged and why before a launch — so the user can redirect the panel if it's aimed at
the wrong risk.

## Step 2 — Each expert runs Test, Verify, Falsify

Run each expert's pass genuinely separately — in their own voice, from their own
priorities, not as one homogenized list of notes wearing four labels. If two experts
would actually converge on the same point, let that convergence show up in the
synthesis (Step 3), not by writing one generic critique and splitting it four ways.

Each expert's pass covers three distinct moves — see `references/method.md` for the
full toolkit and worked prompts for each:

**Test** — does the piece's internal logic actually hold? Do the numbers add up on
their own terms? Does the code do what the comments and claims say it does? Does the
conclusion actually follow from the evidence presented, or does it just arrive near
it? This catches errors the piece would fail on its own stated terms, before anyone
brings in outside knowledge.

**Verify** — of everything asserted, what's actually supported — sourced, derivable,
checkable — and what's just stated with confidence? Where a claim is checkable against
outside fact and the tools to check it are available (web search, a document, a
dataset), check it live rather than from memory; where it isn't checkable in this
session, say so explicitly rather than letting an unverified claim read as verified.
Flag the difference between "this is well-supported" and "this is plausible and
unexamined" — the second is where most confident-sounding writing actually lives.

**Falsify** — actively try to break it. Steelman the strongest version of the opposing
case, not a weak one worth dismissing. Ask what single data point, edge case, or
counterexample would falsify each load-bearing claim, and check whether that thing is
plausible or already true. This is the move most review skips, and it's the one that
actually tests robustness rather than just checking for typos in the reasoning.

## Step 3 — Synthesize into one verdict

Four separate critiques are not a review; combining them into a single accountable
judgment is. Structure the synthesis as:

- **Where the panel agrees it holds up** — genuine strengths multiple experts
  independently found sound. Not padding, and not "no major issues found" as a
  placeholder — name what specifically survived scrutiny and why.
- **Convergent weaknesses** — a problem two or more experts flagged independently,
  from their different angles. This is the highest-confidence output of the whole
  exercise: when a domain practitioner and a skeptic land on the same weak point for
  different reasons, that's far more load-bearing than either flagging it alone.
- **Contested points** — where experts genuinely disagree with each other. Don't
  average disagreement into mush ("some experts liked it, some didn't"); present both
  positions and why they diverge, and say which one you find more persuasive if the
  evidence actually favors one.
- **The single most damaging finding**, if there is one — the one thing that, if true,
  would most change how the piece should be read or trusted. Not every review has one;
  don't invent one to seem thorough.
- **Overall robustness rating** — a plain descriptive call (e.g. *Solid*, *Holds up
  with caveats*, *Shaky in one load-bearing place*, *Doesn't survive scrutiny*) with a
  sentence of justification. Avoid fake-precise numeric scores (a "73% confidence")
  that imply a rigor this process doesn't have.

## Step 4 — Dials: tune the rigor to what's actually needed

The user should be able to steer this before or after it runs:

- **Depth.** *Quick pass*: 2-3 sharpest-fit experts, one tight round each, faster
  turnaround — right for a first read on a low-stakes draft or a sanity check before a
  meeting. *Deep audit*: the full 3-4 expert panel, each running the complete
  Test/Verify/Falsify sequence with live verification where possible — right for
  anything getting published, acted on, or relied on for a decision. Default to deep
  audit unless the user's framing suggests they want speed, and say which mode you ran
  so it's never ambiguous which bar the output was held to.
- **Domain focus.** If the user says what they're actually worried about — "just check
  the numbers," "I mainly care about the legal exposure," "does the argument itself
  hold together" — reweight panel selection and depth toward that concern rather than
  spreading evenly across a generic panel. A focused review that actually stress-tests
  the one thing that matters beats a broad one that's shallow everywhere.
- **Lens priority or exclusion.** The user can name a specific expert type to include
  ("get a compliance view on this") or rule out ("skip the legal angle, I've had that
  checked already"). Treat this as steering the panel-selection reasoning in Step 1,
  not as overriding it wholesale — still explain briefly if a requested exclusion
  seems to leave an obvious risk uncovered.
- **Iterate mode.** After the piece is revised in response to a review, re-run against
  the new version and diff against the previous verdict explicitly: which flagged
  weaknesses were actually fixed, which remain unaddressed, and whether the revision
  introduced anything new. Don't regenerate a fresh review from scratch as if the first
  pass never happened — the point of iterating is to show whether the critique landed,
  not to repeat it.

## Output format

```
PANEL
1. <expert role> — <why this piece needs this adversary>
2. <expert role> — <why>
3. <expert role> — <why>
[4. <expert role> — <why>]

EXPERT PASSES
— <Expert 1 role> —
Test:    <finding>
Verify:  <finding>
Falsify: <finding>

— <Expert 2 role> —
...

SYNTHESIS
Holds up: <what the panel agrees is solid, and why>
Convergent weaknesses: <problems two or more experts independently found>
Contested: <where experts disagree, and which view is better supported, if either is>
Most damaging finding: <the single highest-impact issue, if there is one>

VERDICT: <Solid / Holds up with caveats / Shaky / Doesn't survive scrutiny>
<one to two sentences of justification>
```

Keep each expert pass tight — a few sharp sentences per Test/Verify/Falsify line, not
an essay. The value is in the distinctness of the angles and the convergence in the
synthesis, not in length.

## Reference files

- `references/panel-selection.md` — worked example panels across finance, code,
  journalism/opinion, science and medicine, policy, legal, marketing copy, and general
  argument/essay, with the reasoning behind each choice. Read when the right panel
  isn't obvious or the piece spans more than one domain.
- `references/method.md` — the full Test/Verify/Falsify toolkit: concrete techniques
  and prompts for each move, including how to steelman properly, how to tell asserted
  from supported, and how to run a falsification test that's actually adversarial
  rather than a token objection.

## A standing caveat

The panel is simulated — these are lenses this session reasons through, not
independent people who can be wrong in ways you can't see coming. That's a real
limitation on anything where an actual domain expert's sign-off carries legal,
medical, financial, or safety weight (a drug interaction claim, a regulatory filing, a
structural calculation) — say so plainly when the stakes call for it, and recommend a
real domain expert rather than letting a strong-sounding synthesis substitute for one.
Where live verification tools are available, use them; where a claim can't actually be
checked in this session, the honest move is to say that clearly rather than let an
unverified "Verify" line read as confirmation.
