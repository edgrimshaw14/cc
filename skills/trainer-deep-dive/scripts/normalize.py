#!/usr/bin/env python3
"""Normalise Proform / Racehorse Base trainer export files into one canonical CSV.

Neither platform's export layout is known in advance — this script *interrogates*
each file rather than assuming a fixed schema: it finds the real header row (export
tools routinely stick a title/date line above it), fuzzy-maps each column to a
canonical field by name, and reports exactly what it found and what it couldn't
find. Nothing is silently dropped — any column that doesn't map to a canonical
field is kept as an "extra_<original name>" column.

Run this BEFORE compute_metrics.py. Always read the printed mapping report (or the
--report JSON) and relay the gaps to the user before treating any downstream
numbers as trustworthy — see references/data-mapping.md for the full procedure.

Usage:
  normalize.py FILE [FILE ...] --out canonical.csv [--report mapping_report.json]

Input files must be CSV (export or re-save Proform/Racehorse Base output as CSV;
if it's .xlsx, open it with the xlsx skill or Read tool and save a CSV copy first).
"""

import argparse
import csv
import json
import re
import sys
from datetime import datetime

CANONICAL_FIELDS = [
    "source_file", "source_system", "row_index",
    "date", "course", "country", "race_type", "class", "pattern",
    "distance_raw", "going",
    "runners", "draw",
    "horse", "age", "sex",
    "trainer", "jockey", "owner",
    "weight", "official_rating",
    "sp_raw", "bsp_raw", "opening_price_raw",
    "result_raw", "beaten_distance",
    "prize", "equipment", "days_since_run_raw", "comment",
]

# canonical field -> synonyms, matched against a cleaned (lowercased,
# punctuation-stripped) column header. Longer/more specific synonyms are
# preferred over shorter ones when more than one matches.
SYNONYMS = {
    "date": ["race date", "off date", "date"],
    "course": ["course", "track", "venue"],
    "country": ["country", "region"],
    "race_type": ["race type", "discipline", "type", "code"],
    "class": ["race class", "class"],
    "pattern": ["pattern", "grade", "group", "band"],
    "distance_raw": ["distance", "dist"],
    "going": ["going", "ground", "gng"],
    "runners": ["no of runners", "number of runners", "field size", "runners", "ran"],
    "draw": ["draw", "stall"],
    "horse": ["horse name", "horse"],
    "age": ["age"],
    "sex": ["sex"],
    "trainer": ["trainer name", "trainer"],
    "jockey": ["jockey name", "jockey"],
    "owner": ["owner name", "owner"],
    "weight": ["weight carried", "weight", "wgt"],
    "official_rating": ["official rating", "proform rating", "rpr", "rating", "or"],
    "sp_raw": ["starting price", "industry sp", "bookmakers sp", "sp", "odds"],
    "bsp_raw": ["betfair sp", "exchange sp", "bsp"],
    "opening_price_raw": ["opening price", "morning price", "forecast price", "ante post price", "op"],
    "result_raw": ["finishing position", "fin pos", "position", "result", "pos", "fp"],
    "beaten_distance": ["distance beaten", "btn dist", "beaten", "btn"],
    "prize": ["prize money", "win prize", "purse", "earnings", "value", "prize"],
    "equipment": ["headgear", "equipment", "gear", "tack", "equip"],
    "days_since_run_raw": ["days since last run", "days since run", "days off", "dsr", "days since"],
    "comment": ["in running comment", "in-running", "comments", "comment", "notes"],
}


def clean(text):
    return re.sub(r"[^a-z0-9 ]", "", str(text or "").strip().lower()).strip()


def match_column(header):
    """Return the best canonical field for a raw column header, or None."""
    h = clean(header)
    if not h:
        return None
    best_field, best_len = None, 0
    for field, synonyms in SYNONYMS.items():
        for syn in synonyms:
            s = clean(syn)
            if not s:
                continue
            if h == s or f" {s} " in f" {h} " or h.startswith(s + " ") or h.endswith(" " + s) or h == s:
                if len(s) > best_len:
                    best_field, best_len = field, len(s)
    return best_field


def find_header_row(raw_rows, max_scan=20):
    """Score the first max_scan rows by how many cells match a known synonym;
    the export's real header row is almost always the highest scorer. Export
    tools often stick a title/generated-on line above the real header, which
    scores 0 or 1 and gets skipped."""
    best_idx, best_score = 0, -1
    for i, row in enumerate(raw_rows[:max_scan]):
        score = sum(1 for cell in row if match_column(cell) is not None)
        non_empty = sum(1 for cell in row if str(cell).strip())
        if non_empty < 2:
            continue
        if score > best_score:
            best_idx, best_score = i, score
    return best_idx, best_score


def load_raw_csv(path):
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        return list(csv.reader(fh))


def guess_source_system(path, headers):
    name = path.lower()
    joined = " ".join(clean(h) for h in headers)
    if "proform" in name:
        return "proform"
    if "racehorsebase" in name or "racehorse base" in name or "rhb" in name:
        return "racehorsebase"
    if "proform" in joined:
        return "proform"
    if "racehorsebase" in joined or "racehorse base" in joined:
        return "racehorsebase"
    return "unknown"


def normalise_file(path, out_rows, mapping_report):
    raw = load_raw_csv(path)
    if not raw:
        mapping_report["files"].append({"file": path, "error": "empty file"})
        return

    header_idx, score = find_header_row(raw)
    headers = raw[header_idx]
    data_rows = raw[header_idx + 1:]

    col_map = {}          # original header -> canonical field or None
    seen_canonical = set()
    for h in headers:
        field = match_column(h)
        # Guard against two source columns collapsing onto one canonical field
        # (e.g. both an "SP" and a "BSP" column matching sp_raw) — keep the
        # first, extra-fy the rest so nothing is silently overwritten.
        if field and field in seen_canonical:
            field = None
        if field:
            seen_canonical.add(field)
        col_map[h] = field

    source_system = guess_source_system(path, headers)
    found_fields = sorted(seen_canonical)
    missing_fields = sorted(f for f in CANONICAL_FIELDS
                             if f not in seen_canonical
                             and f not in ("source_file", "source_system", "row_index"))
    unmapped_columns = [h for h, f in col_map.items() if f is None and str(h).strip()]

    mapping_report["files"].append({
        "file": path,
        "detected_source_system": source_system,
        "header_row_index": header_idx,
        "header_match_score": score,
        "found_fields": found_fields,
        "missing_fields": missing_fields,
        "unmapped_source_columns": unmapped_columns,
        "data_rows": 0,
    })
    file_report = mapping_report["files"][-1]

    kept = 0
    for i, row in enumerate(data_rows):
        if sum(1 for c in row if str(c).strip()) < 2:
            continue  # blank / footer row
        out = {f: "" for f in CANONICAL_FIELDS}
        out["source_file"] = path
        out["source_system"] = source_system
        out["row_index"] = header_idx + 2 + i
        for j, h in enumerate(headers):
            if j >= len(row):
                continue
            val = row[j]
            field = col_map.get(h)
            if field:
                out[field] = val
            elif str(h).strip():
                key = f"extra_{clean(h).replace(' ', '_')}" or f"extra_col{j}"
                out[key] = val
                if key not in out_rows.fieldnames_extra:
                    out_rows.fieldnames_extra.append(key)
        out_rows.rows.append(out)
        kept += 1
    file_report["data_rows"] = kept


class RowSink:
    def __init__(self):
        self.rows = []
        self.fieldnames_extra = []


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="One or more CSV export files")
    p.add_argument("--out", required=True, help="Path for the canonical CSV")
    p.add_argument("--report", help="Path for the mapping report JSON (default: printed to stdout only)")
    args = p.parse_args()

    sink = RowSink()
    mapping_report = {"generated_at": datetime.now().isoformat(timespec="seconds"), "files": []}

    for f in args.files:
        try:
            normalise_file(f, sink, mapping_report)
        except FileNotFoundError:
            sys.exit(f"File not found: {f}")

    fieldnames = CANONICAL_FIELDS + sink.fieldnames_extra
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        for row in sink.rows:
            w.writerow({k: row.get(k, "") for k in fieldnames})

    total_rows = len(sink.rows)
    all_found = sorted(set().union(*[set(f["found_fields"]) for f in mapping_report["files"]]) if mapping_report["files"] else [])
    all_missing = sorted(set(f for f in CANONICAL_FIELDS if f not in all_found
                              and f not in ("source_file", "source_system", "row_index")))
    mapping_report["total_rows"] = total_rows
    mapping_report["fields_found_in_any_file"] = all_found
    mapping_report["fields_missing_in_all_files"] = all_missing

    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump(mapping_report, fh, indent=2)

    print(f"Wrote {total_rows} rows to {args.out}")
    print("\n--- MAPPING REPORT (relay the gaps to the user before trusting the numbers) ---")
    for f in mapping_report["files"]:
        print(f"\n{f['file']}  [{f.get('detected_source_system', 'unknown')}]  "
              f"{f.get('data_rows', 0)} data rows")
        if "error" in f:
            print(f"  ERROR: {f['error']}")
            continue
        print(f"  found:   {', '.join(f['found_fields']) or '(none)'}")
        if f["missing_fields"]:
            print(f"  missing: {', '.join(f['missing_fields'])}")
        if f["unmapped_source_columns"]:
            print(f"  unmapped source columns (kept as extra_*): {', '.join(f['unmapped_source_columns'])}")
    if all_missing:
        print(f"\nFields missing across ALL files: {', '.join(all_missing)}")
        print("compute_metrics.py will skip any angle that depends on these — say so in the report.")


if __name__ == "__main__":
    main()
