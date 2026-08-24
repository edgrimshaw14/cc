# Panel selection — worked examples

These are illustrations of the reasoning, not a menu to pick from verbatim. The real
skill is asking "given what THIS piece claims, who is most likely to be right that
it's wrong, for a different reason each" — every example below is one answer to that
question for one kind of piece, not a template that transfers unchanged to the next
one. A piece that mixes domains (a fintech product announcement, a policy piece with a
technical appendix) usually needs a panel that mixes rows from more than one table
below.

## Financial / investment writing

A piece arguing for a trade, a fund, an economic forecast, or a policy's market
effect.

- **Practitioner** — a trader or portfolio manager who's actually taken positions like
  the one argued for. Catches claims that look sound in the abstract and wrong to
  anyone who's had to execute on them (liquidity, timing, transaction cost).
- **Quant / methodologist** — checks the numbers: is the sample size real, is the
  backtest survivorship-biased, does the stated return account for fees and risk, does
  correlation get called causation anywhere.
- **Regulatory / compliance** — would this claim survive an FCA or SEC-style scrutiny?
  Is a forecast being presented with more certainty than the underlying data supports?
- **Skeptic with an incentive** — a short-seller or a rival analyst's read: what's the
  strongest case this is wrong, and who benefits if the piece's readers believe it?

## Code / technical implementation

A pull request, a script, an architecture proposal, or an AI-generated code answer.

- **Security auditor** — where does untrusted input reach a dangerous sink; what's the
  blast radius if an assumption in the code is wrong; is anything trusted that
  shouldn't be.
- **Performance engineer** — does this actually scale the way it's claimed to; what's
  the real complexity, not the complexity of the happy path; what breaks under load or
  at the data size the claim implies.
- **Maintainability / correctness reviewer** — does the code do what the comments and
  docstring say; are there silent failure modes, off-by-ones, or edge cases (empty
  input, concurrent access, network failure) the tests don't cover.
- **Domain-logic expert** — someone who knows the actual business rule being encoded
  (tax calculation, racing form scoring, medical dosage logic) and can say whether the
  code is a faithful implementation of it, independent of whether the code itself is
  well-written.

## Journalism / opinion / political writing

A column, an investigative piece, an op-ed, a persuasive essay.

- **Subject-matter beat reporter** — someone who actually covers this topic day to
  day, who'd catch a stale fact, an out-of-context quote, or a framing that doesn't
  match what people closer to the story know.
- **Fact-checker** — treats every specific, checkable claim (a number, a date, a quote,
  a "studies show") as a claim to verify, not a claim to trust because it's stated
  confidently.
- **Opposing-view advocate** — someone who holds the position the piece argues against,
  genuinely, not a caricature of it. Steelmans the other side properly rather than
  letting the piece's own framing of the opposition stand unchallenged.
- **Rhetoric / persuasion critic** — is the piece's force coming from the strength of
  its evidence or from technique (loaded language, false dichotomy, cherry-picked
  anecdote standing in for a pattern)? This lens catches writing that's persuasive
  without being right.

## Science / medicine / research claims

A summary of a study, a health claim, a research proposal, an evidence-based argument.

- **Domain researcher** — someone who actually works in this specific subfield, who
  knows the standard methodology and can spot when this study or claim deviates from
  it without saying so.
- **Statistician** — sample size, effect size vs statistical significance, whether the
  study design can actually support the causal claim being made from it, p-hacking or
  multiple-comparisons risk.
- **Clinical / practical skeptic** — even if the finding is real, does it matter at the
  scale claimed; what's the effect size in practice, not just in the abstract; would
  this actually change what a practitioner does.
- **Replication / evidence-base checker** — is this one study being treated as
  settled science; what does the wider literature say; is there a meta-analysis or
  contradicting finding the piece doesn't mention.

## Policy / regulation / public argument

A policy proposal, a piece arguing for or against a regulation, a public-interest
argument.

- **Practitioner who'd implement it** — a civil servant, a business owner, a frontline
  worker who'd actually have to comply with or administer the policy. Catches the gap
  between the policy as argued and the policy as it would actually run.
- **Economist** — incentive effects, unintended consequences, distributional impact —
  who actually bears the cost being described as diffuse or free.
- **Legal / constitutional reviewer** — is the proposal actually within the powers
  claimed; has this been tried elsewhere and struck down or unenforceable for a
  specific reason.
- **Affected-party advocate** — someone speaking for whoever the policy's costs fall
  on, not just whoever it's argued to benefit.

## Marketing copy / business plan / pitch

Sales copy, a business plan, a pitch deck, a growth strategy.

- **Skeptical customer** — reads every claim as a customer deciding whether to believe
  it, not as a colleague being supportive. Where's the exaggeration a customer would
  catch.
- **Operator who's run this playbook** — someone who has actually tried the tactic
  being proposed (this exact growth channel, this exact pricing model) and knows where
  it works and where it quietly doesn't.
- **Financial / unit-economics reviewer** — do the numbers in the plan actually work at
  the scale being projected; is a one-time result being extrapolated as a trend. Bring
  in a legal/compliance lens where relevant — claims that would need substantiation,
  or regulated claims in a regulated industry.
- **Competitor's read** — the case a rival would make for why this doesn't actually
  differentiate or won't work, argued honestly rather than dismissed.

## General argument / essay with no obvious domain

When the piece is a general argument rather than a domain-specific claim (a personal
essay, a philosophical position, general reasoning), fall back to structural roles
rather than professional ones:

- **Logician** — does the conclusion actually follow from the premises; is there a gap
  the prose glides over.
- **Empiricist** — for every claim about how the world is, what's the actual evidence,
  and is it representative or anecdotal.
- **Devil's advocate** — the strongest honest case for the opposite conclusion.
- **Practical consequentialist** — if this argument is right, what follows in practice,
  and does the piece's own conclusion actually survive being applied.
