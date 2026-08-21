#!/usr/bin/env python3
"""Log into racemetrics.co.uk and export the dashboard's content locally.

Credentials come only from environment variables / a local .env file (see
.env.example) — never hardcode them here, never commit .env, and never paste
them into a chat with an AI assistant. This script runs on YOUR machine;
nothing it does sends credentials anywhere except racemetrics.co.uk itself.

Usage:
    python scripts/login_and_export.py
"""
import csv
import json
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from playwright.sync_api import sync_playwright

SKILL_DIR = Path(__file__).resolve().parent.parent
EXPORT_DIR = SKILL_DIR / "exports"
STATE_FILE = SKILL_DIR / "state.json"

LOGIN_URL = os.environ.get("RACEMETRICS_LOGIN_URL", "https://racemetrics.co.uk/login.html")
DASHBOARD_URL = os.environ.get("RACEMETRICS_DASHBOARD_URL", "https://racemetrics.co.uk/dashboard.html")
USERNAME = os.environ.get("RACEMETRICS_USERNAME")
PASSWORD = os.environ.get("RACEMETRICS_PASSWORD")
HEADLESS = os.environ.get("RACEMETRICS_HEADLESS", "false").lower() == "true"

# Ordered guesses for field selectors — first match wins. The real markup of
# racemetrics.co.uk has never been seen by whatever wrote this script (network
# access to the site was unavailable), so if none of these match, the script
# stops and saves a screenshot + HTML dump of the login page so you can add
# the correct selector yourself. See SKILL.md "If the automatic login fails".
USERNAME_SELECTORS = [
    "input[name='username']",
    "input[name='email']",
    "input[type='email']",
    "input#username",
    "input#email",
    "input[id*='user' i]",
    "input[id*='email' i]",
]
PASSWORD_SELECTORS = [
    "input[name='password']",
    "input[type='password']",
    "input#password",
]
SUBMIT_SELECTORS = [
    "button[type='submit']",
    "input[type='submit']",
    "button:has-text('Log in')",
    "button:has-text('Sign in')",
    "button:has-text('Login')",
]


def first_match(page, selectors):
    for sel in selectors:
        loc = page.locator(sel)
        if loc.count() > 0:
            return loc.first
    return None


def login(page):
    if not USERNAME or not PASSWORD:
        sys.exit(
            "Set RACEMETRICS_USERNAME and RACEMETRICS_PASSWORD in .env "
            "(copy .env.example first) before running this script."
        )

    page.goto(LOGIN_URL, wait_until="networkidle")

    user_field = first_match(page, USERNAME_SELECTORS)
    pass_field = first_match(page, PASSWORD_SELECTORS)

    if not user_field or not pass_field:
        EXPORT_DIR.mkdir(exist_ok=True)
        page.screenshot(path=str(EXPORT_DIR / "login_page_debug.png"), full_page=True)
        (EXPORT_DIR / "login_page_debug.html").write_text(page.content(), encoding="utf-8")
        sys.exit(
            "Could not find the login fields automatically.\n"
            f"Saved a screenshot + HTML to {EXPORT_DIR} so you can see the real field names,\n"
            "then add the correct selector to USERNAME_SELECTORS / PASSWORD_SELECTORS above."
        )

    user_field.fill(USERNAME)
    pass_field.fill(PASSWORD)

    submit = first_match(page, SUBMIT_SELECTORS)
    if submit:
        submit.click()
    else:
        pass_field.press("Enter")

    page.wait_for_load_state("networkidle")


def export_dashboard(page):
    EXPORT_DIR.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    page.goto(DASHBOARD_URL, wait_until="networkidle")

    if "login" in page.url.lower():
        sys.exit(f"Redirected back to {page.url} — login did not succeed. Check credentials / selectors.")

    html_path = EXPORT_DIR / f"dashboard_{stamp}.html"
    html_path.write_text(page.content(), encoding="utf-8")

    screenshot_path = EXPORT_DIR / f"dashboard_{stamp}.png"
    page.screenshot(path=str(screenshot_path), full_page=True)

    tables = page.locator("table")
    table_count = tables.count()
    csv_paths = []
    for i in range(table_count):
        rows = tables.nth(i).locator("tr")
        data = []
        for r in range(rows.count()):
            cells = rows.nth(r).locator("th, td")
            data.append([cells.nth(c).inner_text().strip() for c in range(cells.count())])
        data = [row for row in data if row]
        if not data:
            continue
        csv_path = EXPORT_DIR / f"dashboard_{stamp}_table{i + 1}.csv"
        with csv_path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(data)
        csv_paths.append(csv_path)

    text_path = EXPORT_DIR / f"dashboard_{stamp}.txt"
    text_path.write_text(page.inner_text("body"), encoding="utf-8")

    manifest = {
        "timestamp": stamp,
        "url": page.url,
        "title": page.title(),
        "html": str(html_path),
        "screenshot": str(screenshot_path),
        "text": str(text_path),
        "tables": [str(p) for p in csv_paths],
    }
    (EXPORT_DIR / f"dashboard_{stamp}_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )

    print(f"Exported dashboard '{manifest['title']}' -> {EXPORT_DIR}")
    print(f"  {table_count} table(s) found, {len(csv_paths)} exported as CSV")
    return manifest


def main():
    EXPORT_DIR.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=HEADLESS)
        context_kwargs = {}
        if STATE_FILE.exists():
            context_kwargs["storage_state"] = str(STATE_FILE)
        context = browser.new_context(**context_kwargs)
        page = context.new_page()

        needs_login = True
        if STATE_FILE.exists():
            page.goto(DASHBOARD_URL, wait_until="networkidle")
            if "login" not in page.url.lower():
                needs_login = False

        if needs_login:
            login(page)
            context.storage_state(path=str(STATE_FILE))

        export_dashboard(page)
        browser.close()


if __name__ == "__main__":
    main()
