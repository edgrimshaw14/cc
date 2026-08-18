---
name: x-amplification
description: Turn Ed Grimshaw's finished articles into X (Twitter) launch packs for @mindmodeller, and run the weekly/monthly review that tracks whether it is working. Use this whenever Ed has an article ready to promote, asks to "write the X posts for this", "launch this on X", "get some traction on this piece", "what should I tweet about this", wants a reactive post about someone else's take, wants to log a citation or repost by another account, or asks how his X presence is performing. Also trigger proactively the moment an article is finished, published, or handed over via article-poster — a piece that goes live without a launch pack is the exact failure this skill exists to prevent. Covers hook writing, tag selection, the link-in-reply rule, quote-card pairing, the citation log, and the reply-to-view review. Not for writing the article itself (see clarkson-writer) or posting it to the site (see article-poster).
license: Personal use for Ed Grimshaw
---

# X amplification

Ed writes for Cutting Comment (cuttingcomment.com) and posts as **@mindmodeller**.
This skill covers everything that happens *after* an article is written: getting it
in front of people on X, and converting that attention into things Ed actually owns
— an email list, and a reputation other people are willing to cite.

It operationalises the *Cutting Comment Growth & Conversion Strategy* (ref. CC-GS-2608,
18 August 2026). The evidence behind every rule here is in `references/playbook.md`
— read it when a judgement call is close, or when Ed pushes back on a rule and you
need to explain where it came from.

## The one thing to understand first

Cutting Comment doesn't sell subscriptions, so "conversion" doesn't mean payment. It
means two things, and every decision in this skill serves one of them:

1. **Owned audience** — an email address is reachable on Ed's terms. An X follower is
   rented attention that vanishes when the algorithm moves on.
2. **Standing** — a journalist quoting him, another account reposting his line, a
   publication citing the piece. This is the currency for press credentials, panel
   invitations and TV punditry, which is what Ed is actually building towards.

Views are not the goal. They are a leading indicator at best, and the report found the
highest-view post in the sample generated almost no conversation at all. When you have
to trade reach for either of the two things above, take the trade.

## Four modes

Work out which one Ed is asking for. If it's ambiguous, the article-launch mode is
almost always the right guess.

| Mode | Trigger | Output |
|---|---|---|
| **Launch** | An article is finished or published | A full launch pack (below) |
| **React** | Someone else's take is worth responding to | A reactive post + its mandatory follow-up |
| **Log** | A post went out, or someone cited Ed | Rows appended to the tracker |
| **Review** | "How's my X doing?", weekly/monthly check | A performance read against benchmarks |

---

## Mode 1 — Launch pack

This is the core of the skill. Given a finished article (a file, a URL, or pasted
text), produce **all** of the following as one deliverable. Read the article properly
first — the hook has to come from what the piece actually argues, not from its title.

### The pack

**1. The flagship post.** One post, built to invite a reply rather than agreement.

- Opens with a rhetorical or quotable line. The strongest performer in the sample
  opened *"British racing is dying — not suddenly, not dramatically..."* — it drew the
  highest reply count observed, and it works because it makes a claim someone might
  want to argue with.
- **No link in the body.** X penalises external links heavily — commonly 50–90% of
  potential reach. Every post in the reviewed sample led with a cuttingcomment.com
  link, which was working against reach on every single one. The post has to stand
  alone and be the payoff; the link goes in the first reply.
- 2–4 tagged accounts, chosen because they have a genuine stake in the argument, not
  to pad reach. Multi-org tagging is what produced third-party amplification in the
  sample. Name them and say briefly why each is tagged, so Ed can veto.
- No hashtags unless one is genuinely load-bearing.

**2. The link reply.** Posted immediately after, in-thread. Carries the article link
*and* the email sign-up prompt. Both, not just the link — the article link alone was
the gap the report identified as Priority 1.

**3. The seed reply.** A second in-thread reply with a substantive additional point,
ready to post if the thread is quiet after ~20 minutes. Replies carry more algorithmic
weight than likes or reposts in 2026, and the first 30–60 minutes matter more than
volume spread across the day. This is the tool for that window.

**4. The quotable line.** One sentence, deliberately engineered to be lifted. The only
organic amplification in the entire sample came from Sports Betting Index quoting a
single Cutting Comment line and reposting it — that one sentence travelled further
through someone else's account than Ed's own tweet did. Draft this on purpose rather
than hoping it happens.

**5. The quote-card.** Run the `quote-card` skill on that line. Don't ask whether Ed
wants one — make it and show him. Frictionless sharing is the whole point.

**6. A posting note.** When to post, which accounts to expect replies from, and a
reminder that Ed needs to be free to reply for the first half hour. A flagship post
fired off before a two-hour meeting wastes its best window.

### Present it like this

```
FLAGSHIP POST
<text>
Tagging: @x (why), @y (why)

REPLY 1 — link + capture
<text>

REPLY 2 — seed, hold ~20 min
<text>

QUOTABLE LINE
"<sentence>"
[quote-card generated: <path>]

POSTING NOTE
<timing, who to watch for, engagement window>
```

Offer a short video script restating the quotable line if the piece suits it. Rich
media and video are weighted heavily and nothing in the sample used either, so it's
untested upside rather than a proven win — pitch it that way, don't oversell it.

### The format that is retired

Generic complaint or announcement posts. The weakest performer in the sample was
*"We are writing strong letters but no-one's listening"* — 142 views, no distinctive
line. If Ed asks for something in this shape, don't refuse; rebuild it around one
specific, falsifiable claim and show him both so he can see the difference.

---

## Mode 2 — React

A reactive post responding to another account produced the highest raw view count in
the sample (9,453) and almost no conversation. That's a real result, not a failure —
it just means reach and conversation are different mechanics and need different
follow-through.

So: draft the reactive post, and **always** draft the substantive in-thread follow-up
that goes with it. The follow-up is what converts view-only reach into replies. A
reactive post shipped without one is the specific waste the report identified.

Keep it fast. Reactive posts have a short shelf life; a perfect one written tomorrow
is worth less than a good one written now.

---

## Mode 3 — Log

Two logs, both handled by `scripts/tracker.py`. Run `python scripts/tracker.py --help`
for the exact flags.

**Post log** — every post Ed puts out, with its format, and its metrics once they've
settled (24–48h). Without this, the next version of the strategy review is built on a
public sample again instead of real numbers.

**Citation log** — every quote, repost, mention or link by a named third-party
account, journalist or publication. Dated and linked. This is the one the report
flags as most undervalued: it's worth more to Ed's press-credential and punditry goals
than any follower count, and it takes five minutes a week.

When a citation gets logged, prompt Ed on follow-up — thanking the account, or noting
it as a contact worth building. An uncultivated citation is a wasted one.

---

## Mode 4 — Review

Run `python scripts/tracker.py report` and interpret it. The script does the
arithmetic; the value you add is the reading.

Judge each format against its own benchmark, never against a single one. The report is
explicit that judging all three post types against one bar is how a working format
gets mistaken for a failing one:

- **Flagship posts** — judge on reply-to-view ratio. Baseline: 3,499 views / 6 replies
  (~0.17%).
- **Reactive posts** — judge on reach, then on whether the follow-up earned replies.
- **Relationship replies** — judge on who replied, not how many. 68 views is normal and
  fine; these reach participants and thread visitors by design.

Then report on the two things that actually matter: **email sign-ups** since the last
review, and **citations logged**. If those two aren't moving, a good month of view
counts is not a good month.

Close every review with a concrete next fortnight — which articles need flagship posts,
which citations need following up. See `references/measurement.md` for the full
procedure and the 90-day cadence the report set out.

---

## Reference files

- `references/playbook.md` — the evidence base: sample data, format table, 2026
  algorithm findings, and the reasoning behind each rule. Read when a call is close.
- `references/post-craft.md` — how to build hooks, choose tags, and structure threads,
  with worked examples. Read when drafting a launch pack.
- `references/measurement.md` — metric definitions, review procedure, 90-day cadence.
  Read in Review mode.

## Working with Ed's other skills

- `clarkson-writer` writes the article. This skill starts once it's written.
- `article-poster` puts it on cuttingcomment.com. Run that first where relevant, so the
  link reply has a live URL to point at.
- `quote-card` renders the quotable line. Call it as part of every launch pack.
- `racing-influence-strategy` produces the strategic report this skill executes. If Ed
  wants the *strategy* refreshed rather than *run*, that's the one he wants.

## A standing caveat

The strategy this implements was built on six publicly visible posts, not an exported
dataset — the report says so plainly and calls that its own biggest limitation. The
patterns are consistent enough to act on, but if the tracker starts showing something
that contradicts a rule here, the tracker wins. Tell Ed when that happens; it means
the strategy is due a refresh on real numbers, which was the point of building the log.
