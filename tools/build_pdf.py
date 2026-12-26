#!/usr/bin/env python3
"""Render the book and guide to HTML and PDF with WeasyPrint.

Requires the 'markdown' and 'weasyprint' Python packages. If they are not in
your default interpreter, run this script with a virtualenv Python that has
them installed.
"""
from __future__ import annotations

import html
import sys
from pathlib import Path

try:
    import markdown
    from weasyprint import HTML
except Exception as exc:  # pragma: no cover
    raise SystemExit(
        "Missing dependency. Run with a Python that has markdown and weasyprint:\n"
        f"  {sys.executable} -m pip install markdown weasyprint\n"
        f"Original error: {exc}"
    )

ROOT = Path(__file__).resolve().parents[1]
CSS = (ROOT / "tools" / "book.css").read_text(encoding="utf-8")


def strip_title_block(md_text: str) -> str:
    """Remove the first Markdown title block up to and including the first ---."""
    lines = md_text.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == "---":
            return "\n".join(lines[i + 1 :]).lstrip()
    return md_text


def cover_html(title_html: str, subtitle: str, kicker: str, footer: str, theme: str) -> str:
    return f"""
<section class="cover {theme}">
  <div class="kicker">{html.escape(kicker)}</div>
  <h1>{title_html}</h1>
  <h2>{html.escape(subtitle)}</h2>
  <div class="rule"></div>
  <div class="pitch">Half the words. All the meaning. No tense endings.<br>
  Time goes in front of the verb: <strong>bin</strong> for past, <strong>now</strong> for present, <strong>wil</strong> for future.</div>
  <div class="sample">
    Mi bin go.<span>I went.</span>
    Mi now go.<span>I go now.</span>
    Mi wil go.<span>I will go.</span>
  </div>
  <div class="footer">{html.escape(footer)}</div>
</section>
"""


def toc_html(tokens: list[dict], theme: str) -> str:
    items = []
    for tok in tokens:
        if tok.get("level") != 1:
            continue
        items.append(
            f'<li><a href="#{html.escape(tok["id"])}">{html.escape(tok["name"])}</a></li>'
        )
    return f"""
<section class="toc-page">
  <h1>Contents</h1>
  <ol>
    {''.join(items)}
  </ol>
</section>
"""


def render(md_path: Path, out_stem: Path, title: str, title_html: str, subtitle: str, kicker: str, footer: str, theme: str) -> None:
    raw = md_path.read_text(encoding="utf-8")
    body_md = strip_title_block(raw)
    md = markdown.Markdown(
        extensions=["extra", "toc", "sane_lists"],
        extension_configs={"toc": {"toc_depth": "1-1", "permalink": False}},
    )
    body = md.convert(body_md)
    tokens = md.toc_tokens
    doc_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<meta name="author" content="The Easy English Project">
<meta name="description" content="{html.escape(subtitle)}">
<style>{CSS}</style>
</head>
<body class="{theme}">
{cover_html(title_html, subtitle, kicker, footer, theme)}
{toc_html(tokens, theme)}
<main class="content">
{body}
</main>
</body>
</html>
"""
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    html_path = out_stem.with_suffix(".html")
    pdf_path = out_stem.with_suffix(".pdf")
    html_path.write_text(doc_html, encoding="utf-8")
    print(f"Wrote {html_path} ({len(doc_html.splitlines())} lines)")
    doc = HTML(string=doc_html, base_url=str(ROOT)).render()
    doc.write_pdf(str(pdf_path))
    print(f"Wrote {pdf_path} ({len(doc.pages)} pages)")


def main() -> None:
    render(
        ROOT / "book" / "Easy-English-Book.md",
        ROOT / "build" / "Easy-English-Book",
        "Easy English: The Half-Word English",
        "Easy English:<br>The Half-Word English",
        "A Grammar and Language Book for the Time-Particle Future of English",
        "The Easy English Project · First Edition",
        "500 core words · 7 pronouns · 3 time particles · no tense endings",
        "book",
    )
    render(
        ROOT / "guide" / "Easy-English-Learning-Guide.md",
        ROOT / "build" / "Easy-English-Learning-Guide",
        "Easy English: The Learning Guide",
        "Easy English:<br>The Learning Guide",
        "Twelve lessons, a thirty-day plan, and everything you need to speak the half-word English",
        "Companion to the Half-Word English",
        "12 lessons · 100+ drills · answer key · final test",
        "guide",
    )


if __name__ == "__main__":
    main()
