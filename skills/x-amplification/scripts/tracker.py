#!/usr/bin/env python3
"""Post and citation tracker for Cutting Comment's X presence.

Plain CSV logs, deliberately simple so Ed can open them in Excel and edit by hand:

  posts.csv      every post, its format, and its metrics once settled
  citations.csv  every quote, repost or mention by a named third party
  signups.csv    email sign-up counts, logged at each review
  followers.csv  follower-count readings, logged at each review

The report this implements found that no analytics existed at all, which is why the
strategy had to be built from six public posts. This script is how that stops being
true. Keep the files somewhere durable (not a scratch directory).

Usage:
  tracker.py post      --date 2026-08-18 --format flagship --hook "..." [--views 3499 ...]
  tracker.py cite      --date 2026-08-18 --account @SBIdotcom --type repost --url ...
  tracker.py update    --id 7 --views 3499 --replies 6
  tracker.py signups   --count 24        # record email sign-ups at review time
  tracker.py followers --count 812       # record follower count at review time
  tracker.py report [--days 30] [--target 5000]
"""

import argparse
import csv
import os
import sys
from datetime import datetime, timedelta

DEFAULT_DIR = os.path.expanduser("~/cutting-comment/x-tracker")

POST_FIELDS = [
    "id", "date", "format", "hook", "article", "url", "tags",
    "views", "replies", "reposts", "likes",
    "link_in_reply", "cta", "quote_card", "notes",
]
CITE_FIELDS = [
    "id", "date", "account", "name", "type", "url",
    "article", "est_reach", "followed_up", "notes",
]
SIGNUP_FIELDS = ["date", "count", "notes"]
FOLLOWER_FIELDS = ["date", "count", "notes"]

FORMATS = ["flagship", "reactive", "relationship", "retired", "other"]

DEFAULT_FOLLOWER_TARGET = 5000

# Baselines from the CC-GS-2608 sample (Aug 2026). Replace with trailing medians
# once the log holds 20+ posts of a given format.
BENCHMARKS = {
    "flagship": {"views": 3499, "replies": 6, "reply_rate": 6 / 3499},
    "reactive": {"views": 9453, "replies": 2, "reply_rate": 2 / 9453},
    "relationship": {"views": 105, "replies": 1, "reply_rate": None},
}


def path_for(base, name):
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, name)


def read_rows(fp):
    if not os.path.exists(fp):
        return []
    with open(fp, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def append_row(fp, fields, row):
    exists = os.path.exists(fp)
    with open(fp, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        if not exists:
            w.writeheader()
        w.writerow(row)


def next_id(rows):
    ids = [int(r["id"]) for r in rows if r.get("id", "").strip().isdigit()]
    return str(max(ids) + 1 if ids else 1)


def as_int(value):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def today():
    return datetime.now().strftime("%Y-%m-%d")


def cmd_post(args):
    fp = path_for(args.dir, "posts.csv")
    rows = read_rows(fp)
    row = {
        "id": next_id(rows),
        "date": args.date or today(),
        "format": args.format,
        "hook": args.hook or "",
        "article": args.article or "",
        "url": args.url or "",
        "tags": args.tags or "",
        "views": args.views if args.views is not None else "",
        "replies": args.replies if args.replies is not None else "",
        "reposts": args.reposts if args.reposts is not None else "",
        "likes": args.likes if args.likes is not None else "",
        "link_in_reply": "y" if args.link_in_reply else "n",
        "cta": args.cta or "",
        "quote_card": "y" if args.quote_card else "n",
        "notes": args.notes or "",
    }
    append_row(fp, POST_FIELDS, row)
    print(f"Logged post #{row['id']} ({row['format']}) to {fp}")
    if row["format"] == "flagship" and not args.link_in_reply:
        print("  Note: link_in_reply is 'n'. Links in the post body cost 50-90% of reach.")
    if row["format"] == "flagship" and not args.quote_card:
        print("  Note: no quote-card. The only organic amplification in the sample came from a quoted line.")
    if row["format"] == "retired":
        print("  Note: this is the generic announcement format the strategy retired (142 views in sample).")


def cmd_cite(args):
    fp = path_for(args.dir, "citations.csv")
    rows = read_rows(fp)
    row = {
        "id": next_id(rows),
        "date": args.date or today(),
        "account": args.account,
        "name": args.name or "",
        "type": args.type,
        "url": args.url or "",
        "article": args.article or "",
        "est_reach": args.est_reach if args.est_reach is not None else "",
        "followed_up": "y" if args.followed_up else "n",
        "notes": args.notes or "",
    }
    append_row(fp, CITE_FIELDS, row)
    print(f"Logged citation #{row['id']} from {row['account']} to {fp}")
    if not args.followed_up:
        print("  Not yet followed up. A citation nobody thanks is a contact left on the table.")


def cmd_update(args):
    fp = path_for(args.dir, "posts.csv")
    rows = read_rows(fp)
    if not rows:
        sys.exit(f"No posts logged yet at {fp}")
    found = False
    for r in rows:
        if r["id"] == str(args.id):
            found = True
            for field in ("views", "replies", "reposts", "likes"):
                val = getattr(args, field)
                if val is not None:
                    r[field] = val
            if args.notes:
                r["notes"] = args.notes
    if not found:
        sys.exit(f"No post with id {args.id}")
    with open(fp, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=POST_FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"Updated post #{args.id}")


def cmd_signups(args):
    fp = path_for(args.dir, "signups.csv")
    append_row(fp, SIGNUP_FIELDS, {
        "date": args.date or today(),
        "count": args.count,
        "notes": args.notes or "",
    })
    print(f"Recorded {args.count} email sign-ups to {fp}")


def cmd_followers(args):
    fp = path_for(args.dir, "followers.csv")
    rows = read_rows(fp)
    row = {
        "date": args.date or today(),
        "count": args.count,
        "notes": args.notes or "",
    }
    append_row(fp, FOLLOWER_FIELDS, row)
    print(f"Recorded {args.count} followers to {fp}")
    prior = [r for r in rows if as_int(r.get("count")) is not None]
    if prior:
        last = prior[-1]
        last_count = as_int(last["count"])
        delta = args.count - last_count
        sign = "+" if delta >= 0 else ""
        print(f"  {sign}{delta} since {last['date']} ({last_count} -> {args.count})")


def within_window(row, cutoff):
    if cutoff is None:
        return True
    try:
        return datetime.strptime(row["date"], "%Y-%m-%d") >= cutoff
    except (ValueError, KeyError):
        return True


def cmd_report(args):
    cutoff = datetime.now() - timedelta(days=args.days) if args.days else None
    posts = [r for r in read_rows(path_for(args.dir, "posts.csv")) if within_window(r, cutoff)]
    cites = [r for r in read_rows(path_for(args.dir, "citations.csv")) if within_window(r, cutoff)]
    signups = [r for r in read_rows(path_for(args.dir, "signups.csv")) if within_window(r, cutoff)]

    window = f"last {args.days} days" if args.days else "all time"
    print(f"\nCUTTING COMMENT — X PERFORMANCE ({window})")
    print("=" * 60)

    if not posts:
        print("\nNo posts logged in this window.")
        print("Nothing to read yet — log posts as they go out and metrics after 24-48h.")
    else:
        print(f"\n{len(posts)} post{'' if len(posts) == 1 else 's'} logged.\n")
        print("BY FORMAT (each judged against its own benchmark)")
        print("-" * 60)
        for fmt in FORMATS:
            group = [p for p in posts if p.get("format") == fmt]
            if not group:
                continue
            views = [as_int(p["views"]) for p in group]
            views = [v for v in views if v is not None]
            replies = [as_int(p["replies"]) for p in group]
            replies = [r for r in replies if r is not None]
            noun = "post" if len(group) == 1 else "posts"
            print(f"\n  {fmt}  ({len(group)} {noun})")
            if views:
                print(f"    median views    {sorted(views)[len(views) // 2]:,}")
            if views and replies and sum(views):
                rate = sum(replies) / sum(views)
                print(f"    reply-to-view   {rate * 100:.3f}%")
                bench = BENCHMARKS.get(fmt, {}).get("reply_rate")
                if bench:
                    delta = (rate - bench) / bench * 100
                    verdict = "above" if delta >= 0 else "below"
                    print(f"    vs benchmark    {abs(delta):.0f}% {verdict} ({bench * 100:.3f}%)")
            if fmt == "relationship":
                print("    (judge on who replied, not how many — low reach is by design)")
            if fmt == "retired":
                print("    (this format was retired — rebuild around a specific claim)")

        # Process discipline: the habits the strategy turns on.
        flagships = [p for p in posts if p.get("format") == "flagship"]
        if flagships:
            no_link = sum(1 for p in flagships if p.get("link_in_reply") != "y")
            no_card = sum(1 for p in flagships if p.get("quote_card") != "y")
            no_cta = sum(1 for p in flagships if not p.get("cta", "").strip())
            print("\nPROCESS DISCIPLINE (flagship posts)")
            print("-" * 60)
            print(f"  link kept out of post body   {len(flagships) - no_link}/{len(flagships)}")
            print(f"  paired with a quote-card     {len(flagships) - no_card}/{len(flagships)}")
            print(f"  carried an explicit CTA      {len(flagships) - no_cta}/{len(flagships)}")

    all_followers = read_rows(path_for(args.dir, "followers.csv"))
    all_followers = [r for r in all_followers if as_int(r.get("count")) is not None]
    all_followers.sort(key=lambda r: r["date"])

    print("\nFOLLOWER GROWTH")
    print("-" * 60)
    if not all_followers:
        print(f"  No follower count logged yet. Run: tracker.py followers --count N")
        print(f"  Target: {args.target:,}")
    else:
        latest = all_followers[-1]
        latest_count = as_int(latest["count"])
        remaining = args.target - latest_count
        print(f"  Current   {latest_count:,}  (as of {latest['date']})")
        print(f"  Target    {args.target:,}  ({remaining:,} to go)" if remaining > 0
              else f"  Target    {args.target:,}  (reached)")
        if len(all_followers) >= 2:
            first = all_followers[0]
            first_count = as_int(first["count"])
            try:
                days = (datetime.strptime(latest["date"], "%Y-%m-%d")
                        - datetime.strptime(first["date"], "%Y-%m-%d")).days
            except ValueError:
                days = 0
            gained = latest_count - first_count
            if days > 0 and gained > 0:
                rate = gained / days
                print(f"  Trend     +{gained:,} over {days} days (~{rate:.1f}/day)")
                if remaining > 0:
                    eta_days = remaining / rate
                    eta_date = datetime.now() + timedelta(days=eta_days)
                    print(f"  Pace      ~{eta_days:.0f} days to target at this rate "
                          f"(around {eta_date.strftime('%Y-%m-%d')})")
            elif days > 0:
                print(f"  Trend     flat or falling over {days} days — reply-targeting")
                print(f"            (Mode 3) is the fastest lever if growth has stalled")
        else:
            print("  Not enough readings yet for a trend — log again at the next review.")

    print("\nWHAT ACTUALLY MATTERS")
    print("-" * 60)
    total_signups = sum(as_int(s["count"]) or 0 for s in signups)
    print(f"  Email sign-ups   {total_signups}")
    print(f"  Citations logged {len(cites)}")
    if cites:
        pending = [c for c in cites if c.get("followed_up") != "y"]
        for c in cites:
            reach = f" (~{c['est_reach']} reach)" if c.get("est_reach") else ""
            flag = "" if c.get("followed_up") == "y" else "  <- not followed up"
            print(f"    {c['date']}  {c['account']}  {c['type']}{reach}{flag}")
        if pending:
            print(f"\n  {len(pending)} citation(s) awaiting follow-up.")
    if not total_signups and not cites:
        print("\n  Neither number is moving. Whatever the follower count or view counts")
        print("  did this month, the two things the strategy is actually for have not advanced.")
    print()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", default=DEFAULT_DIR, help=f"Log directory (default {DEFAULT_DIR})")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("post", help="Log a post")
    sp.add_argument("--date")
    sp.add_argument("--format", required=True, choices=FORMATS)
    sp.add_argument("--hook", help="Opening line")
    sp.add_argument("--article")
    sp.add_argument("--url")
    sp.add_argument("--tags", help="Comma-separated accounts tagged")
    sp.add_argument("--views", type=int)
    sp.add_argument("--replies", type=int)
    sp.add_argument("--reposts", type=int)
    sp.add_argument("--likes", type=int)
    sp.add_argument("--link-in-reply", action="store_true", help="Link was in a reply, not the body")
    sp.add_argument("--cta", help="article | email | both | none")
    sp.add_argument("--quote-card", action="store_true")
    sp.add_argument("--notes")
    sp.set_defaults(func=cmd_post)

    sc = sub.add_parser("cite", help="Log a third-party citation")
    sc.add_argument("--date")
    sc.add_argument("--account", required=True)
    sc.add_argument("--name")
    sc.add_argument("--type", required=True,
                    choices=["quote", "repost", "mention", "link", "press", "broadcast"])
    sc.add_argument("--url")
    sc.add_argument("--article")
    sc.add_argument("--est-reach", type=int)
    sc.add_argument("--followed-up", action="store_true")
    sc.add_argument("--notes")
    sc.set_defaults(func=cmd_cite)

    su = sub.add_parser("update", help="Add settled metrics to a logged post")
    su.add_argument("--id", required=True, type=int)
    su.add_argument("--views", type=int)
    su.add_argument("--replies", type=int)
    su.add_argument("--reposts", type=int)
    su.add_argument("--likes", type=int)
    su.add_argument("--notes")
    su.set_defaults(func=cmd_update)

    sg = sub.add_parser("signups", help="Record email sign-ups at review time")
    sg.add_argument("--count", required=True, type=int)
    sg.add_argument("--date")
    sg.add_argument("--notes")
    sg.set_defaults(func=cmd_signups)

    sf = sub.add_parser("followers", help="Record follower count at review time")
    sf.add_argument("--count", required=True, type=int)
    sf.add_argument("--date")
    sf.add_argument("--notes")
    sf.set_defaults(func=cmd_followers)

    sr = sub.add_parser("report", help="Performance read against benchmarks")
    sr.add_argument("--days", type=int, default=30, help="Window in days (0 for all time)")
    sr.add_argument("--target", type=int, default=DEFAULT_FOLLOWER_TARGET,
                     help=f"Follower target (default {DEFAULT_FOLLOWER_TARGET})")
    sr.set_defaults(func=cmd_report)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
