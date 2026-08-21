#!/usr/bin/env python3
"""Print a plain-text summary of the most recent RaceMetrics dashboard export.

Run login_and_export.py first (or on a schedule) to produce exports; this
script only reads files already on disk — no network access, no credentials.

Usage:
    python scripts/summarize.py
"""
import csv
import json
import statistics
import sys
from pathlib import Path

EXPORT_DIR = Path(__file__).resolve().parent.parent / "exports"


def latest_manifest():
    manifests = sorted(EXPORT_DIR.glob("dashboard_*_manifest.json"))
    if not manifests:
        sys.exit(f"No exports found in {EXPORT_DIR}. Run login_and_export.py first.")
    return manifests[-1]


def summarize_table(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        return
    header, *body = rows
    print(f"\n  {path.name}: {len(body)} rows x {len(header)} cols")
    print(f"    columns: {', '.join(header)}")
    for col_idx, col_name in enumerate(header):
        values = []
        for row in body:
            if col_idx >= len(row):
                continue
            try:
                values.append(float(row[col_idx].replace(",", "").replace("%", "")))
            except ValueError:
                continue
        if len(values) >= 2:
            print(
                f"    {col_name}: min={min(values):g} max={max(values):g} "
                f"mean={statistics.mean(values):.2f}"
            )


def main():
    manifest_path = latest_manifest()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    print(f"RaceMetrics dashboard summary — {manifest['timestamp']}")
    print(f"Page: {manifest['title']} ({manifest['url']})")

    if not manifest["tables"]:
        print("\nNo tables detected on the page — check the .html/.txt export to see raw content,")
        print("and adjust export_dashboard() in login_and_export.py once the real structure is known.")
        return

    for table_path in manifest["tables"]:
        summarize_table(Path(table_path))


if __name__ == "__main__":
    main()
