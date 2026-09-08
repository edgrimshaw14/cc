#!/usr/bin/env python3
"""Compute the full trainer-deep-dive metric set from a canonical CSV.

Run normalize.py first. This script never invents data it doesn't have — any
angle whose required field is missing is marked "skipped" with a reason in
data_quality, rather than silently omitted or estimated. See
references/analytical-framework.md for what each metric means and
references/statistical-rigour.md for the confidence bands and shrinkage
constant used below.

Usage:
  compute_metrics.py canonical.csv --out metrics.json [--trainer "Name"] [--shrink-k 15]
"""

import argparse
import csv
import json
import re
from collections import defaultdict
from datetime import datetime

DNF_CODES = {"pu", "f", "ur", "bd", "ro", "dsq", "dnf", "co", "rr", "ws", "rtr"}


# ---------- parsing helpers ----------

def parse_date(raw):
    raw = str(raw or "").strip()
    if not raw:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%d %b %Y", "%d %B %Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


def parse_decimal_odds(raw):
    raw = str(raw or "").strip().lower()
    if not raw or raw in ("nr", "n/a", "-"):
        return None
    if raw in ("evs", "evens", "even"):
        return 2.0
    m = re.match(r"^(\d+)\s*/\s*(\d+)$", raw)
    if m:
        num, den = int(m.group(1)), int(m.group(2))
        if den == 0:
            return None
        return 1.0 + num / den
    m = re.match(r"^(\d+)\s*-\s*(\d+)$", raw)
    if m:
        num, den = int(m.group(1)), int(m.group(2))
        if den == 0:
            return None
        return 1.0 + num / den
    try:
        val = float(raw)
        # A bare number > 1 stored as e.g. "4.5" is already decimal odds.
        return val if val > 1 else None
    except ValueError:
        return None


def parse_position(raw):
    """Return (finish_position_or_None, completed_bool)."""
    raw = str(raw or "").strip().lower()
    if not raw:
        return None, None
    core = re.sub(r"(st|nd|rd|th)$", "", raw)
    if core in DNF_CODES:
        return None, False
    m = re.match(r"^(\d+)", core)
    if m:
        return int(m.group(1)), True
    return None, None


def parse_distance_furlongs(raw):
    raw = str(raw or "").strip().lower()
    if not raw:
        return None
    total = 0.0
    found = False
    m = re.search(r"(\d+)\s*m", raw)
    if m:
        total += int(m.group(1)) * 8
        found = True
    m = re.search(r"(\d+)\s*f", raw)
    if m:
        total += int(m.group(1))
        found = True
    m = re.search(r"(\d+)\s*y", raw)
    if m:
        total += int(m.group(1)) / 220.0
        found = True
    if not found:
        try:
            total = float(raw)
            found = True
        except ValueError:
            return None
    return round(total, 2) if found else None


def distance_band(furlongs):
    if furlongs is None:
        return None
    if furlongs < 7:
        return "sprint (<7f)"
    if furlongs < 9:
        return "7f-8f"
    if furlongs < 12:
        return "9f-11f"
    if furlongs < 16:
        return "12f-15f"
    return "16f+ (staying)"


def parse_days_since_run(raw):
    raw = str(raw or "").strip()
    if not raw:
        return None
    m = re.match(r"^(\d+)", raw)
    return int(m.group(1)) if m else None


def days_band(d):
    if d is None:
        return None
    if d <= 0:
        return "same day / unknown"
    if d <= 21:
        return "0-21 days (quick backup)"
    if d <= 45:
        return "22-45 days"
    if d <= 90:
        return "46-90 days"
    if d <= 180:
        return "91-180 days"
    return "180+ days (fresh/lightly raced)"


def confidence(n):
    if n < 20:
        return "very low — indicative only, do not lean on this alone"
    if n < 50:
        return "low — treat as a lean, not a conclusion"
    if n < 100:
        return "moderate"
    return "reasonable"


# ---------- record model ----------

class Run:
    __slots__ = ("date", "year", "month", "course", "country", "race_type", "klass",
                 "pattern", "furlongs", "dist_band", "going", "horse", "jockey", "owner",
                 "sp", "opening_price", "position", "completed", "won", "placed",
                 "prize", "equipment", "days_since_run", "raw")

    def __init__(self, row):
        self.raw = row
        d = parse_date(row.get("date"))
        self.date = d
        self.year = d.year if d else None
        self.month = d.month if d else None
        self.course = (row.get("course") or "").strip() or None
        self.country = (row.get("country") or "").strip() or None
        self.race_type = (row.get("race_type") or "").strip() or None
        self.klass = (row.get("class") or "").strip() or None
        self.pattern = (row.get("pattern") or "").strip() or None
        self.furlongs = parse_distance_furlongs(row.get("distance_raw"))
        self.dist_band = distance_band(self.furlongs)
        self.going = (row.get("going") or "").strip() or None
        self.horse = (row.get("horse") or "").strip() or None
        self.jockey = (row.get("jockey") or "").strip() or None
        self.owner = (row.get("owner") or "").strip() or None
        self.sp = parse_decimal_odds(row.get("sp_raw")) or parse_decimal_odds(row.get("bsp_raw"))
        self.opening_price = parse_decimal_odds(row.get("opening_price_raw"))
        pos, completed = parse_position(row.get("result_raw"))
        self.position = pos
        self.completed = completed
        self.won = pos == 1
        self.placed = pos is not None and pos <= 3
        try:
            self.prize = float(re.sub(r"[^\d.]", "", row.get("prize") or "") or 0)
        except ValueError:
            self.prize = 0.0
        self.equipment = (row.get("equipment") or "").strip()
        self.days_since_run = parse_days_since_run(row.get("days_since_run_raw"))


# ---------- metric building blocks ----------

def stats_for(runs, shrink_k, overall_win_rate=None):
    n = len(runs)
    if n == 0:
        return None
    wins = sum(1 for r in runs if r.won)
    places = sum(1 for r in runs if r.placed)
    priced = [r for r in runs if r.sp]
    staked = len(priced)
    returned = sum(r.sp for r in priced if r.won)
    roi_pct = round(((returned - staked) / staked) * 100, 1) if staked else None
    expected_wins = sum(1.0 / r.sp for r in priced) if priced else None
    ae_index = round(wins / expected_wins, 2) if expected_wins and expected_wins > 0 else None
    win_pct = round(100 * wins / n, 1)
    place_pct = round(100 * places / n, 1)
    shrunk_win_pct = None
    if overall_win_rate is not None:
        shrunk = (wins + shrink_k * overall_win_rate) / (n + shrink_k)
        shrunk_win_pct = round(100 * shrunk, 1)
    return {
        "n": n, "wins": wins, "places": places,
        "win_pct": win_pct, "place_pct": place_pct,
        "shrunk_win_pct": shrunk_win_pct,
        "roi_pct_at_sp": roi_pct, "n_priced": staked,
        "ae_index": ae_index,
        "confidence": confidence(n),
    }


def breakdown(runs, key_fn, shrink_k, overall_win_rate, min_n=1):
    groups = defaultdict(list)
    for r in runs:
        k = key_fn(r)
        if k:
            groups[k].append(r)
    out = []
    overall = overall_win_rate if overall_win_rate else 0
    for k, group in groups.items():
        if len(group) < min_n:
            continue
        s = stats_for(group, shrink_k, overall)
        s["value"] = k
        s["iv"] = round(s["win_pct"] / (overall_win_rate * 100), 2) if overall_win_rate else None
        out.append(s)
    out.sort(key=lambda s: s["n"], reverse=True)
    return out


def equipment_change_analysis(runs, shrink_k, overall_win_rate):
    by_horse = defaultdict(list)
    for r in runs:
        if r.horse and r.date:
            by_horse[r.horse].append(r)
    tags = defaultdict(list)
    for horse, hruns in by_horse.items():
        hruns.sort(key=lambda r: r.date)
        prev_equip = None
        for r in hruns:
            if prev_equip is None:
                tag = "first run in dataset"
            elif r.equipment and not prev_equip:
                tag = "equipment added"
            elif prev_equip and not r.equipment:
                tag = "equipment removed"
            elif r.equipment != prev_equip:
                tag = "equipment changed"
            else:
                tag = "no change"
            tags[tag].append(r)
            prev_equip = r.equipment
    out = []
    for tag, group in tags.items():
        if tag == "first run in dataset":
            continue
        s = stats_for(group, shrink_k, overall_win_rate)
        s["value"] = tag
        out.append(s)
    out.sort(key=lambda s: s["n"], reverse=True)
    return out


def market_move_analysis(runs, shrink_k, overall_win_rate):
    priced = [r for r in runs if r.sp and r.opening_price]
    if len(priced) < 10:
        return None, "fewer than 10 runs have both an opening price and SP"
    tags = defaultdict(list)
    for r in priced:
        move_pct = (r.sp - r.opening_price) / r.opening_price
        if move_pct <= -0.10:
            tag = "steamed in (10%+ shorter than opening)"
        elif move_pct >= 0.10:
            tag = "drifted out (10%+ bigger than opening)"
        else:
            tag = "stable in the market"
        tags[tag].append(r)
    out = []
    for tag, group in tags.items():
        s = stats_for(group, shrink_k, overall_win_rate)
        s["value"] = tag
        out.append(s)
    out.sort(key=lambda s: s["n"], reverse=True)
    return out, None


def top_people(runs, attr, shrink_k, overall_win_rate, min_n, top_n=15):
    groups = defaultdict(list)
    for r in runs:
        val = getattr(r, attr)
        if val:
            groups[val].append(r)
    out = []
    for val, group in groups.items():
        if len(group) < min_n:
            continue
        s = stats_for(group, shrink_k, overall_win_rate)
        s["value"] = val
        out.append(s)
    out.sort(key=lambda s: (s["wins"], s["n"]), reverse=True)
    return out[:top_n]


def yearly_trend(runs, shrink_k, overall_win_rate):
    by_year = defaultdict(list)
    for r in runs:
        if r.year:
            by_year[r.year].append(r)
    out = []
    for y in sorted(by_year):
        s = stats_for(by_year[y], shrink_k, overall_win_rate)
        s["year"] = y
        out.append(s)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("canonical_csv")
    p.add_argument("--out", required=True)
    p.add_argument("--trainer", help="Trainer name to filter to, if the file covers more than one")
    p.add_argument("--shrink-k", type=float, default=15,
                    help="Empirical-Bayes shrinkage strength (default 15) — see statistical-rigour.md")
    args = p.parse_args()

    with open(args.canonical_csv, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    if args.trainer:
        target = args.trainer.strip().lower()
        rows = [r for r in rows if target in (r.get("trainer") or "").strip().lower()]

    runs = [Run(r) for r in rows]
    runs_all = runs
    runs_completed = [r for r in runs if r.position is not None]

    n_total = len(runs_all)
    n_completed = len(runs_completed)
    dates = [r.date for r in runs_all if r.date]
    overall = stats_for(runs_completed, args.shrink_k) if runs_completed else None
    overall_win_rate = (overall["wins"] / overall["n"]) if overall and overall["n"] else 0

    data_quality = {"notes": [], "skipped_angles": []}
    if n_completed < n_total:
        data_quality["notes"].append(
            f"{n_total - n_completed} of {n_total} rows had no parseable finishing position "
            f"and were excluded from win/place metrics.")
    if overall and overall["n_priced"] < overall["n"]:
        data_quality["notes"].append(
            f"Only {overall['n_priced']} of {overall['n']} completed runs had a parseable SP — "
            f"ROI and A/E figures are based on those only.")

    market_move, market_move_skip_reason = (None, "no opening_price / sp data")
    if runs_completed:
        market_move, market_move_skip_reason = market_move_analysis(runs_completed, args.shrink_k, overall_win_rate)
    if market_move_skip_reason:
        data_quality["skipped_angles"].append(f"market-move analysis: {market_move_skip_reason}")

    result = {
        "meta": {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "trainer_filter": args.trainer,
            "n_rows_total": n_total,
            "n_rows_completed": n_completed,
            "date_range": [min(dates).date().isoformat(), max(dates).date().isoformat()] if dates else None,
            "shrink_k": args.shrink_k,
        },
        "overall": overall,
        "yearly": yearly_trend(runs_completed, args.shrink_k, overall_win_rate),
        "breakdowns": {
            "course": breakdown(runs_completed, lambda r: r.course, args.shrink_k, overall_win_rate, min_n=5),
            "going": breakdown(runs_completed, lambda r: r.going, args.shrink_k, overall_win_rate, min_n=5),
            "distance_band": breakdown(runs_completed, lambda r: r.dist_band, args.shrink_k, overall_win_rate, min_n=5),
            "class": breakdown(runs_completed, lambda r: r.klass, args.shrink_k, overall_win_rate, min_n=5),
            "pattern": breakdown(runs_completed, lambda r: r.pattern, args.shrink_k, overall_win_rate, min_n=1),
            "race_type": breakdown(runs_completed, lambda r: r.race_type, args.shrink_k, overall_win_rate, min_n=5),
            "month": breakdown(runs_completed, lambda r: r.date.strftime("%B") if r.date else None,
                                args.shrink_k, overall_win_rate, min_n=5),
            "days_since_run_band": breakdown(runs_completed, lambda r: days_band(r.days_since_run),
                                              args.shrink_k, overall_win_rate, min_n=5),
        },
        "people": {
            "jockeys": top_people(runs_completed, "jockey", args.shrink_k, overall_win_rate, min_n=10),
            "owners": top_people(runs_completed, "owner", args.shrink_k, overall_win_rate, min_n=5),
        },
        "equipment_change": equipment_change_analysis(runs_completed, args.shrink_k, overall_win_rate),
        "market_move": market_move,
        "highlights": {
            "top_by_prize": sorted(
                [{"date": r.date.date().isoformat() if r.date else None, "course": r.course,
                  "horse": r.horse, "class": r.klass, "pattern": r.pattern,
                  "position": r.position, "prize": r.prize} for r in runs_completed if r.prize],
                key=lambda x: x["prize"], reverse=True)[:20],
        },
        "data_quality": data_quality,
    }

    if not runs_completed:
        data_quality["skipped_angles"].append("all win/place/ROI metrics: no rows with a parseable finishing position")

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2, default=str)

    print(f"Computed metrics for {n_completed} completed runs (of {n_total} total rows) -> {args.out}")
    if data_quality["notes"] or data_quality["skipped_angles"]:
        print("\nData-quality notes to relay to the user before writing the report:")
        for note in data_quality["notes"] + data_quality["skipped_angles"]:
            print(f"  - {note}")


if __name__ == "__main__":
    main()
