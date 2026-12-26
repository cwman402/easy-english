#!/usr/bin/env python3
"""Assemble the book and guide from src/, and emit the 500-word lexicon table and CSV."""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lexicon import entries  # noqa: E402


def md_escape(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip()


def lexicon_table() -> str:
    rows = sorted(entries(), key=lambda e: e[1].lower())
    assert len(rows) == 500, f"expected 500 entries, got {len(rows)}"
    lines = [
        "| Word | Type | English meaning |",
        "|---|---|---|",
    ]
    for _cat, word, typ, gloss in rows:
        lines.append(f"| **{md_escape(word)}** | {md_escape(typ)} | {md_escape(gloss)} |")
    return "\n".join(lines)


def build_markdown(src_dir: Path, out_path: Path, replacement: str | None = None) -> None:
    parts = []
    for path in sorted(src_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8").strip()
        if replacement is not None:
            text = text.replace("<!-- LEXICON_TABLE -->", replacement)
        parts.append(text)
    out = "\n\n---\n\n".join(parts) + "\n"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(out, encoding="utf-8")
    print(f"Wrote {out_path} ({len(out.splitlines())} lines, {len(out.split())} words)")


def write_csv(path: Path) -> None:
    rows = sorted(entries(), key=lambda e: e[1].lower())
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["group", "word", "type", "english_meaning"])
        for cat, word, typ, gloss in rows:
            w.writerow([cat, word, typ, gloss])
    print(f"Wrote {path}")


def main() -> None:
    table = lexicon_table()
    build_markdown(ROOT / "book" / "src", ROOT / "book" / "Easy-English-Book.md", table)
    build_markdown(ROOT / "guide" / "src", ROOT / "guide" / "Easy-English-Learning-Guide.md")
    write_csv(ROOT / "book" / "easy-english-lexicon.csv")


if __name__ == "__main__":
    main()
