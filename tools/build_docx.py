#!/usr/bin/env python3
"""Render the Easy English book and guide as Word .docx files.

Markdown -> HTML (python-markdown) -> Word (python-docx + BeautifulSoup).
Handles headings, paragraphs, inline bold/italic/code, lists, blockquotes,
fenced code blocks, tables (including the 500-row lexicon), and horizontal rules.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import markdown
from bs4 import BeautifulSoup, NavigableString, Tag
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Inches

ROOT = Path(__file__).resolve().parents[1]

TEAL = RGBColor(0x18, 0x3A, 0x3F)
RUST = RGBColor(0x3C, 0x24, 0x20)
GOLD = RGBColor(0xC9, 0xA3, 0x5A)
INK = RGBColor(0x22, 0x20, 0x1C)
MUTED = RGBColor(0x5C, 0x57, 0x4E)
CODE_COLOR = RGBColor(0x1F, 0x3B, 0x40)
WHITE = RGBColor(0xFF, 0xFA, 0xF0)

BODY_FONT = "Georgia"
HEAD_FONT = "Arial"
CODE_FONT = "Consolas"


def strip_title_block(md_text: str) -> str:
    lines = md_text.splitlines()
    for i, line in enumerate(lines):
        if line.strip() == "---":
            return "\n".join(lines[i + 1 :]).lstrip()
    return md_text


def set_cell_shading(cell, fill: str):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tcPr.append(shd)
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")


def set_para_shading(paragraph, fill: str):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def set_para_border(paragraph, side: str = "left", color: str = "2A6570", size: int = 18, space: int = 8):
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = pPr.find(qn("w:pBdr"))
    if pbdr is None:
        pbdr = OxmlElement("w:pBdr")
        pPr.append(pbdr)
    el = OxmlElement(f"w:{side}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(size))
    el.set(qn("w:space"), str(space))
    el.set(qn("w:color"), color)
    pbdr.append(el)


def set_para_bottom_border(paragraph, color: str = "C9B48B", size: int = 8, space: int = 4):
    set_para_border(paragraph, "bottom", color=color, size=size, space=space)


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def set_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def add_page_number_footer(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def style_document(doc: Document, theme: str):
    accent = TEAL if theme == "book" else RUST
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(1.9)
    sec.left_margin = Cm(1.9)
    sec.right_margin = Cm(1.9)
    sec.header_distance = Cm(0.9)
    sec.footer_distance = Cm(0.9)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.12

    for name, size, color, before, after in [
        ("Heading 1", 20, accent, 0, 10),
        ("Heading 2", 13, INK, 12, 4),
        ("Heading 3", 11, INK, 9, 3),
        ("Heading 4", 10.5, INK, 8, 2),
    ]:
        st = styles[name]
        st.font.name = HEAD_FONT
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True

    for name in ["List Bullet", "List Number"]:
        st = styles[name]
        st.font.name = BODY_FONT
        st.font.size = Pt(10.5)
        st.paragraph_format.space_after = Pt(2)

    # Header / footer, not on the cover page.
    sec.different_first_page_header_footer = True
    hp = sec.header.paragraphs[0]
    hp.text = "Easy English: The Half-Word English" if theme == "book" else "Easy English: The Learning Guide"
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for r in hp.runs:
        r.font.name = HEAD_FONT
        r.font.size = Pt(7.5)
        r.font.color.rgb = RGBColor(0x7A, 0x74, 0x68)
    add_page_number_footer(sec.footer.paragraphs[0])
    for r in sec.footer.paragraphs[0].runs:
        r.font.name = HEAD_FONT
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor(0x7A, 0x74, 0x68)


def add_cover(doc: Document, title: str, subtitle: str, kicker: str, footer: str, theme: str):
    accent = TEAL if theme == "book" else RUST
    # A dark full-width title block, built from shaded paragraphs.
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run(kicker.upper())
    r.font.name = HEAD_FONT
    r.font.size = Pt(9)
    r.font.bold = True
    r.font.color.rgb = GOLD
    p.paragraph_format.space_after = Pt(22)

    p = doc.add_paragraph()
    r = p.add_run(title)
    r.font.name = "Georgia"
    r.font.size = Pt(32)
    r.font.bold = True
    r.font.color.rgb = accent
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.0

    p = doc.add_paragraph()
    r = p.add_run(subtitle)
    r.font.name = "Georgia"
    r.font.size = Pt(15)
    r.font.italic = True
    r.font.color.rgb = MUTED
    p.paragraph_format.space_after = Pt(18)

    p = doc.add_paragraph()
    run = p.add_run("━━━━")
    run.font.color.rgb = GOLD
    run.font.size = Pt(14)
    p.paragraph_format.space_after = Pt(16)

    p = doc.add_paragraph()
    r = p.add_run("Half the words. All the meaning. No tense endings.")
    r.font.name = HEAD_FONT
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = INK
    p.paragraph_format.space_after = Pt(4)
    p = doc.add_paragraph()
    r = p.add_run("Time goes in front of the verb: bin for past, now for present, wil for future.")
    r.font.name = BODY_FONT
    r.font.size = Pt(11)
    r.font.color.rgb = MUTED
    p.paragraph_format.space_after = Pt(18)

    sample = doc.add_paragraph()
    set_para_shading(sample, "F4EFE4")
    set_para_border(sample, "left", "2A6570" if theme == "book" else "8A4A3A", 24, 10)
    sample.paragraph_format.left_indent = Cm(0.4)
    sample.paragraph_format.space_before = Pt(4)
    sample.paragraph_format.space_after = Pt(4)
    for i, (line, meaning) in enumerate([("Mi bin go.", "I went."), ("Mi now go.", "I go now."), ("Mi wil go.", "I will go.")]):
        rr = sample.add_run(line)
        rr.font.name = CODE_FONT
        rr.font.size = Pt(12.5)
        rr.font.color.rgb = CODE_COLOR
        sample.add_run("\n")
        rr = sample.add_run(meaning)
        rr.font.name = BODY_FONT
        rr.font.size = Pt(9)
        rr.font.italic = True
        rr.font.color.rgb = MUTED
        if i < 2:
            sample.add_run("\n\n")

    for _ in range(6):
        doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run(footer)
    r.font.name = HEAD_FONT
    r.font.size = Pt(8.5)
    r.font.color.rgb = MUTED
    p.paragraph_format.space_before = Pt(24)
    doc.add_page_break()


def add_toc(doc: Document, h1_texts: list[str], theme: str):
    title = doc.add_paragraph()
    r = title.add_run("Contents")
    r.font.name = HEAD_FONT
    r.font.size = Pt(22)
    r.font.bold = True
    r.font.color.rgb = TEAL if theme == "book" else RUST
    title.paragraph_format.space_after = Pt(10)
    set_para_bottom_border(title, "C9B48B", 10, 6)
    for i, t in enumerate(h1_texts, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.2)
        p.paragraph_format.space_after = Pt(7)
        r = p.add_run(t)
        r.font.name = HEAD_FONT
        r.font.size = Pt(10.5)
        r.font.color.rgb = INK
    doc.add_page_break()


def add_inline(paragraph, node, bold=False, italic=False, code=False):
    if isinstance(node, NavigableString):
        text = re.sub(r"\s+", " ", str(node))
        if not text:
            return
        run = paragraph.add_run(text)
        run.bold = bold or None
        run.italic = italic or None
        if code:
            run.font.name = CODE_FONT
            run.font.size = Pt(9)
            run.font.color.rgb = CODE_COLOR
        return
    if not isinstance(node, Tag):
        return
    name = node.name.lower()
    if name == "br":
        paragraph.add_run().add_break()
        return
    if name in ("strong", "b"):
        bold = True
    elif name in ("em", "i"):
        italic = True
    elif name == "code":
        code = True
    elif name in ("sup", "sub"):
        # Simple fallback: keep the text; rare in these books.
        pass
    for child in node.children:
        add_inline(paragraph, child, bold=bold, italic=italic, code=code)


def add_paragraph_from(node, doc: Document, style: str | None = None):
    p = doc.add_paragraph(style=style)
    add_inline(p, node)
    return p


def add_code_block(pre: Tag, doc: Document, theme: str):
    code = pre.get_text()
    code = code.rstrip("\n")
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.35)
    p.paragraph_format.right_indent = Cm(0.15)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(7)
    p.paragraph_format.line_spacing = 1.08
    p.paragraph_format.keep_together = True
    set_para_shading(p, "F4EFE4")
    set_para_border(p, "left", "2A6570" if theme == "book" else "8A4A3A", 24, 8)
    lines = code.split("\n")
    for i, line in enumerate(lines):
        r = p.add_run(line)
        r.font.name = CODE_FONT
        r.font.size = Pt(9)
        r.font.color.rgb = CODE_COLOR
        if i < len(lines) - 1:
            r.add_break()
    return p


def add_table(table_tag: Tag, doc: Document):
    rows = table_tag.find_all("tr")
    if not rows:
        return
    ncols = max(len(tr.find_all(["th", "td"])) for tr in rows)
    table = doc.add_table(rows=0, cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    for ri, tr in enumerate(rows):
        cells = tr.find_all(["th", "td"])
        row = table.add_row()
        set_cant_split(row)
        if ri == 0:
            set_repeat_table_header(row)
        for ci in range(ncols):
            cell = row.cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if ci < len(cells):
                is_header = cells[ci].name == "th" or ri == 0
                add_inline(p, cells[ci], bold=is_header)
                if is_header:
                    set_cell_shading(cell, "E9E1D1")
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    r.font.name = HEAD_FONT if is_header else BODY_FONT
    # spacing paragraph after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)


def add_list(list_tag: Tag, doc: Document, ordered: bool, level: int = 0):
    for li in list_tag.find_all("li", recursive=False):
        style = "List Number" if ordered else "List Bullet"
        p = doc.add_paragraph(style=style)
        if level:
            p.paragraph_format.left_indent = Cm(0.75 + 0.6 * level)
        # inline content of li, excluding nested lists
        for child in li.children:
            if isinstance(child, Tag) and child.name in ("ul", "ol"):
                continue
            add_inline(p, child)
        for child in li.children:
            if isinstance(child, Tag) and child.name in ("ul", "ol"):
                add_list(child, doc, child.name == "ol", level + 1)


def add_blockquote(bq: Tag, doc: Document, theme: str):
    for child in bq.children:
        if isinstance(child, Tag) and child.name == "p":
            p = add_paragraph_from(child, doc)
        elif isinstance(child, NavigableString):
            if not str(child).strip():
                continue
            p = doc.add_paragraph()
            add_inline(p, child)
        else:
            continue
        p.paragraph_format.left_indent = Cm(0.4)
        p.paragraph_format.right_indent = Cm(0.2)
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        set_para_shading(p, "F4EFE4")
        set_para_border(p, "left", "C9A35A", 24, 8)


def add_horizontal_rule(doc: Document):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    set_para_bottom_border(p, "DED4C2", 6, 2)


def build_docx(md_path: Path, out_path: Path, title: str, subtitle: str, kicker: str, footer: str, theme: str):
    raw = md_path.read_text(encoding="utf-8")
    body_md = strip_title_block(raw)
    html_body = markdown.markdown(
        body_md,
        extensions=["extra", "toc", "sane_lists"],
        extension_configs={"toc": {"permalink": False}},
    )
    soup = BeautifulSoup(html_body, "html.parser")
    h1_texts = [h.get_text(" ", strip=True) for h in soup.find_all("h1")]

    doc = Document()
    style_document(doc, theme)
    doc.core_properties.title = title
    doc.core_properties.subject = subtitle
    doc.core_properties.author = "The Easy English Project"
    doc.core_properties.keywords = "Easy English, simplified English, time particles, constructed language"
    doc.core_properties.comments = "Easy English: The Half-Word English"

    add_cover(doc, title, subtitle, kicker, footer, theme)
    add_toc(doc, h1_texts, theme)

    first_h1 = True
    for el in soup.children:
        if not isinstance(el, Tag):
            continue
        name = el.name.lower()
        if name == "h1":
            p = doc.add_heading(level=1)
            add_inline(p, el)
            p.paragraph_format.page_break_before = True if not first_h1 else True
            first_h1 = False
            for r in p.runs:
                r.font.name = HEAD_FONT
            set_para_bottom_border(p, "C9B48B", 10, 5)
        elif name == "h2":
            p = doc.add_heading(level=2)
            add_inline(p, el)
        elif name == "h3":
            p = doc.add_heading(level=3)
            add_inline(p, el)
        elif name == "h4":
            p = doc.add_heading(level=4)
            add_inline(p, el)
        elif name == "p":
            if not el.get_text(strip=True):
                continue
            p = add_paragraph_from(el, doc)
            # Translation paragraphs are a single italic element.
            if len([c for c in el.children if isinstance(c, Tag)]) == 1 and el.find("em") is not None and not el.find("strong"):
                p.paragraph_format.space_after = Pt(5)
                for r in p.runs:
                    r.font.color.rgb = MUTED
                    r.italic = True
        elif name == "pre":
            add_code_block(el, doc, theme)
        elif name == "table":
            add_table(el, doc)
        elif name == "ul":
            add_list(el, doc, ordered=False)
        elif name == "ol":
            add_list(el, doc, ordered=True)
        elif name == "blockquote":
            add_blockquote(el, doc, theme)
        elif name == "hr":
            add_horizontal_rule(doc)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"Wrote {out_path} ({out_path.stat().st_size/1024:.0f} KB)")


def main():
    build_docx(
        ROOT / "book" / "Easy-English-Book.md",
        ROOT / "dist" / "Easy-English-Book.docx",
        "Easy English: The Half-Word English",
        "A Grammar and Language Book for the Time-Particle Future of English",
        "The Easy English Project · First Edition",
        "500 core words · 7 pronouns · 3 time particles · no tense endings",
        "book",
    )
    build_docx(
        ROOT / "guide" / "Easy-English-Learning-Guide.md",
        ROOT / "dist" / "Easy-English-Learning-Guide.docx",
        "Easy English: The Learning Guide",
        "Twelve lessons, a thirty-day plan, and everything you need to speak the half-word English",
        "Companion to the Half-Word English",
        "12 lessons · 100+ drills · answer key · final test",
        "guide",
    )


if __name__ == "__main__":
    main()
