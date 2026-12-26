#!/usr/bin/env python3
"""Validate every ```te code block against the 500-word core lexicon."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lexicon import entries  # noqa: E402

CORE = {e[1] for e in entries()}

# Proper names and a few deliberately borrowed technical names are allowed in
# Easy English examples. They do not count against the 500-word core.
ALLOW = {
    "easy-english", "english", "china",
    "jan", "ana", "li", "sam", "tom", "maria", "africa", "europe",
}

TICK_RE = re.compile(r"```te\s*\n(.*?)```", re.S)
WORD_RE = re.compile(r"[A-Za-z]+(?:-[A-Za-z]+)*")


def check_file(path: Path):
    text = path.read_text(encoding="utf-8")
    problems = []
    blocks = list(TICK_RE.finditer(text))
    for bi, m in enumerate(blocks, 1):
        block = m.group(1)
        start_line = text[:m.start()].count("\n") + 1
        for li, line in enumerate(block.splitlines(), 1):
            for token in WORD_RE.findall(line):
                low = token.lower()
                if low not in CORE and low not in ALLOW:
                    problems.append((start_line + li, token, line.strip()))
    return problems


def main():
    paths = sorted((ROOT / "book" / "src").glob("*.md"))
    guide_src = ROOT / "guide" / "src"
    if guide_src.exists():
        paths += sorted(guide_src.glob("*.md"))
    total_blocks = 0
    total_problems = 0
    for path in paths:
        text = path.read_text(encoding="utf-8")
        total_blocks += len(TICK_RE.findall(text))
        problems = check_file(path)
        if problems:
            total_problems += len(problems)
            print(f"\n{path.relative_to(ROOT)}:")
            for line_no, token, line in problems:
                print(f"  line {line_no}: [{token}]  {line}")
    print(f"\nChecked {total_blocks} Easy English blocks in {len(paths)} files.")
    print(f"Unknown tokens: {total_problems}")
    return 1 if total_problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
