#!/usr/bin/env python3
"""Validate the 500-word core: count, uniqueness, group totals, and generated artifacts."""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lexicon import CATEGORIES, entries  # noqa: E402

EXPECTED = [21, 9, 18, 18, 25, 16, 28, 23, 36, 33, 27, 25, 76, 55, 34, 56]


def main() -> int:
    problems: list[str] = []
    all_entries = entries()
    words = [e[1] for e in all_entries]
    if len(all_entries) != 500:
        problems.append(f"expected 500 entries, got {len(all_entries)}")
    if len(set(words)) != len(words):
        dupes = sorted({w for w in words if words.count(w) > 1})
        problems.append(f"duplicate headwords: {dupes}")
    counts = [len(v) for v in CATEGORIES.values()]
    if counts != EXPECTED:
        problems.append(f"group counts {counts} != expected {EXPECTED}")
    if sum(counts) != 500:
        problems.append(f"group counts sum to {sum(counts)}, not 500")

    # Check the table in Chapter 13 matches the lexicon.
    chapter = (ROOT / "book" / "src" / "13-lexicon.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| ([^|]+?) \| (\d+) \|$", chapter, re.M)
    table_counts = [int(n) for name, n in rows if name.strip() != "Total"]
    if table_counts != counts:
        problems.append(f"Chapter 13 group table {table_counts} != lexicon {counts}")

    # Check generated book has 500 alphabetical rows inside the lexicon section.
    book = (ROOT / "book" / "Easy-English-Book.md").read_text(encoding="utf-8")
    section_match = re.search(
        r"^## Alphabetical lexicon\s*$(.*?)^## ", book, re.M | re.S
    )
    alpha_rows = []
    if section_match:
        alpha_rows = re.findall(
            r"^\| \*\*[^*]+\*\* \| [^|]+ \| [^|]+ \|$", section_match.group(1), re.M
        )
    if len(alpha_rows) != 500:
        problems.append(f"generated book alphabetical table has {len(alpha_rows)} rows, expected 500")

    # Check CSV.
    csv_path = ROOT / "book" / "easy-english-lexicon.csv"
    if not csv_path.exists():
        problems.append("missing book/easy-english-lexicon.csv")
    else:
        with csv_path.open(encoding="utf-8") as f:
            csv_rows = list(csv.DictReader(f))
        if len(csv_rows) != 500:
            problems.append(f"CSV has {len(csv_rows)} rows, expected 500")
        if {r["word"] for r in csv_rows} != set(words):
            problems.append("CSV word set differs from lexicon.py")

    if problems:
        print("LEXICON VALIDATION FAILED")
        for p in problems:
            print(" -", p)
        return 1

    print("LEXICON VALIDATION OK")
    print(f"  entries: {len(all_entries)}; unique: {len(set(words))}")
    print(f"  groups: {len(counts)}; total: {sum(counts)}")
    print(f"  Chapter 13 table: {table_counts}")
    print(f"  generated lexicon rows: {len(alpha_rows)}")
    print(f"  CSV rows: {len(csv_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
