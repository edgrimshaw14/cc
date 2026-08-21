---
name: racemetrics-dashboard
description: Log into racemetrics.co.uk locally, export the dashboard's content, and produce a plain-text summary — for Ed Grimshaw's own RaceMetrics account. Use when Ed asks to check his RaceMetrics dashboard, pull data from racemetrics.co.uk, or wants a regular summary of it. Only works in a LOCAL Claude Code session (or run directly by Ed) — remote/sandboxed Claude sessions cannot reach racemetrics.co.uk or hold Ed's credentials.
license: Personal use for Ed Grimshaw
---

# RaceMetrics dashboard access

Ed has a login at `https://racemetrics.co.uk/dashboard.html`. No AI session should
ever hold or type Ed's password — instead, this skill is a pair of scripts Ed runs
himself (or a local Claude Code session runs on his machine), reading credentials
only from a local `.env` file that is never committed and never pasted into chat.

## Hard constraint

Remote/sandboxed Claude sessions (Claude Code on the web, this kind of environment)
have their network egress blocked for racemetrics.co.uk and have no access to Ed's
local `.env`. **This skill can only actually run in a local Claude Code session on
Ed's own machine, or by Ed running the scripts directly in his terminal.** If asked
to run this from a remote session, say so plainly and hand over the scripts/instructions
instead of pretending to execute them.

## One-time setup (Ed does this, or walk him through it)

```bash
cd skills/racemetrics-dashboard
python3 -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r requirements.txt
playwright install chromium
cp .env.example .env
# edit .env: set RACEMETRICS_USERNAME and RACEMETRICS_PASSWORD
```

`.env` is gitignored — it must never be committed or shown in a chat transcript.

## Running it

```bash
python scripts/login_and_export.py   # logs in, exports the dashboard
python scripts/summarize.py          # prints a summary of the latest export
```

First run: leave `RACEMETRICS_HEADLESS=false` in `.env` so a real browser window
opens and Ed can see what's happening / solve any 2FA or CAPTCHA by hand. Once
login works reliably, headless can be switched on for unattended/scheduled runs.

## If the automatic login fails

`login_and_export.py` guesses common field selectors (`input[name=username]`,
`input[type=password]`, etc.). RaceMetrics' actual markup is unknown to this skill
— it's never been fetched (egress is blocked from every session that authored this).
On failure the script saves a screenshot and the raw HTML of the login page to
`exports/login_page_debug.*`. Open `login_page_debug.html`, find the real field
names (browser dev tools → right-click field → Inspect), and add the correct
selector to `USERNAME_SELECTORS` / `PASSWORD_SELECTORS` at the top of the script.

Same idea for the dashboard export: the script currently grabs every `<table>` on
the page plus a full-page screenshot and text dump, since the real dashboard layout
is unknown. Once Ed shows what real exports look like, tighten `export_dashboard()`
to pull the specific metrics he actually cares about instead of "every table".

## Regular summaries

For a recurring check, schedule `login_and_export.py && summarize.py` locally:

- macOS/Linux: a `cron` entry, e.g. `0 8 * * * cd /path/to/skills/racemetrics-dashboard && .venv/bin/python scripts/login_and_export.py && .venv/bin/python scripts/summarize.py`
- Windows: Task Scheduler running the same two commands

Both scripts are read/write only against `exports/` and racemetrics.co.uk itself —
neither ever sends credentials anywhere else.

## Files

- `scripts/login_and_export.py` — logs in (reusing a saved session in `state.json`
  where possible), exports the dashboard as HTML, screenshot, plain text, and any
  tables as CSV, into `exports/`.
- `scripts/summarize.py` — reads the most recent export and prints row counts and
  basic numeric stats (min/max/mean) per column. No network access.
- `.env.example` — template for credentials; copy to `.env` and fill in.
- `requirements.txt` — `playwright`, `python-dotenv`.
