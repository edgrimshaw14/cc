# Test, Verify, Falsify — the toolkit

Each expert pass in the main skill runs all three moves. This file is the deeper
toolkit for each one — concrete techniques to reach for, not a checklist to run
mechanically. Not every technique applies to every piece; use judgment about which
ones actually bite for this content.

## Test — does it hold on its own terms?

This move never leaves the piece itself. Before bringing in outside knowledge, check
whether the piece is even internally sound.

- **Trace the logic chain.** Write out, in your own words, the actual steps from
  premise to conclusion. If a step can't be stated plainly, that's the gap — the piece
  is gliding past something.
- **Check the arithmetic literally.** Numbers that are added, compared, or projected —
  redo the calculation. A surprising number of confident claims fail at "does 34% of
  this actually equal that figure."
- **Look for the conclusion arriving early.** Does the piece's evidence actually
  support the strength of the claim, or does the language get stronger than the
  evidence somewhere in the middle (from "suggests" to "proves" without anything new
  being added)?
- **For code specifically:** does the implementation actually do what the comments,
  docstring, or surrounding prose claim? Trace one non-trivial input through the logic
  by hand rather than trusting the variable names.
- **Check definitions stay fixed.** A term (e.g. "return," "risk," "improvement,"
  "success") that quietly shifts meaning partway through an argument is a common way a
  weak argument reads as strong.

## Verify — what's supported vs. merely asserted?

The goal here is to separate two things that read identically in confident prose:
something checked and something merely stated.

- **Sort every checkable claim into three bins**: sourced/derivable (there's a citation,
  a dataset, or a calculation shown), plausible-but-unexamined (asserted with
  confidence but nothing backs it up in the piece), and contradicted (checkable and
  actually wrong).
- **Check live where the tools exist.** If web search, document access, or a dataset is
  available in this session, use it — check a cited statistic against its source, check
  whether a quoted study says what the piece says it says, check whether a claimed
  regulation or law is current. A "verify" pass that never opens a source is a "test"
  pass wearing the wrong label.
- **Watch for citation laundering.** A claim attributed to "research shows" or "experts
  say" with no named source is worth the same as an unsourced claim — flag the
  vagueness itself as a finding, not just whatever the claim happens to be.
- **Be explicit about what couldn't be checked.** If a claim is checkable in principle
  but the tools to check it aren't available this session (a paywalled source, private
  data, something outside the model's knowledge cutoff), say that plainly rather than
  letting it sit unflagged next to claims that were actually verified — the two need to
  look different in the output.
- **Distinguish "no evidence found against it" from "confirmed."** Absence of a
  contradiction is not verification. This distinction matters most for claims that
  sound authoritative precisely because no one has bothered to check them.

## Falsify — what would break it?

This is the move plain review skips, and it's the one that actually tests robustness.
The standard is: could a smart, motivated person who wanted this piece to be wrong
build a real case? If you can't construct that case honestly, the piece has actually
survived something; if you can, that's the review's most valuable output.

- **Steelman properly, not performatively.** Write the strongest version of the
  opposing case as if you believed it — the version that would actually convince a
  reasonable person — not a weak version that's easy to then knock down. A steelman
  that's secretly a strawman defeats the point of doing this at all.
- **Ask "what single fact would change this?"** For each load-bearing claim, name the
  specific data point, counterexample, or event that would falsify it. Then ask: is
  that thing plausible? Does it already exist? A claim with no answer to "what would
  falsify this" is usually not a claim at all — it's an opinion dressed as one, and
  that's worth saying directly.
- **Look for the piece's weakest link, not its average quality.** An argument or a
  system is only as strong as its weakest load-bearing claim — a piece with nine solid
  points and one broken one is a piece that fails, not one that's 90% right. Find the
  worst joint, not the general vibe.
- **Check who benefits if this is believed.** Not as an accusation, but as a genuine
  question — incentives shape what gets included and left out, and naming them
  surfaces omissions a purely logical read misses.
- **Try the outside view.** Has this exact claim, strategy, or argument been tried or
  made before, and what happened? A piece that reads as novel is sometimes just
  unaware of its own history — and that history is often the strongest falsification
  available.
- **Resist stopping at the first objection that's easy to dismiss.** A genuinely
  adversarial pass keeps going past the first counter-argument the piece already
  anticipated and rebutted — that's the objection the author already beat. The
  falsification worth reporting is the one the piece doesn't see coming.
