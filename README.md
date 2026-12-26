# Easy English: The Half-Word English

[![CI](https://github.com/cwman402/easy-english/actions/workflows/ci.yml/badge.svg)](https://github.com/cwman402/easy-english/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Half the words. All the meaning. No tense endings.**

Easy English is a complete, speakable redesign of English. It keeps the familiar words, cuts the core vocabulary to **500 headwords**, and moves time out of the verb. Every verb, noun, pronoun, and adjective has one form. Past, present, and future are shown by small particles:

```te
Mi bin go.      I went.
Mi now go.      I go now.
Mi wil go.      I will go.
```

No *went*. No *goes*. No *going*. No *am/is/are/was/were/been*. No *did* in questions. No articles. No plural endings. No *to* before a verb. No passive voice.

This repository contains the finished **language book**, the **learning guide**, the 500-word lexicon, and the tools used to build and validate them.

---

## Download

| What | Download |
|---|---|
| **The book** (114 pages) | [PDF](dist/Easy-English-Book.pdf) · [DOCX](dist/Easy-English-Book.docx) · [HTML](dist/Easy-English-Book.html) |
| **Learning guide** (12 lessons) | [PDF](dist/Easy-English-Learning-Guide.pdf) · [DOCX](dist/Easy-English-Learning-Guide.docx) · [HTML](dist/Easy-English-Learning-Guide.html) |
| **500-word lexicon** | [CSV](book/easy-english-lexicon.csv) |
| **Everything (ZIP)** | [Download repository](https://github.com/cwman402/easy-english/archive/refs/heads/main.zip) |

Or clone it:

```bash
git clone https://github.com/cwman402/easy-english.git
```

Nothing needs to be installed to read the book or use the lexicon. To rebuild the PDFs/DOCX from source, see `tools/build.py`, `tools/build_pdf.py` and `tools/build_docx.py` (Python 3 + WeasyPrint / python-docx).

---

## Watch the video

- **YouTube:** https://youtu.be/3WNQaJJxPOM — *Easy English: The 500-Word English With No Tenses* (14:59)
- **Playlist:** https://www.youtube.com/playlist?list=PLQ9eJhEkhfEY — Easy English

---

## What is in this folder

| File | What it is |
|---|---|
| **`dist/Easy-English-Book.pdf`** | The complete grammar and language book, 114 pages, typeset PDF |
| **`dist/Easy-English-Book.docx`** | Editable Word edition of the book |
| `dist/Easy-English-Book.html` | Printable HTML edition of the book |
| `book/Easy-English-Book.md` | Markdown source of the book (includes the full lexicon) |
| **`dist/Easy-English-Learning-Guide.pdf`** | The 12-lesson course with drills, answer key, and final test, 78 pages |
| **`dist/Easy-English-Learning-Guide.docx`** | Editable Word edition of the guide |
| `dist/Easy-English-Learning-Guide.html` | Printable HTML edition of the guide |
| `guide/Easy-English-Learning-Guide.md` | Markdown source of the guide |
| `book/easy-english-lexicon.csv` | The 500 headwords as a CSV (for Anki, spreadsheets, etc.) |
| `book/src/`, `guide/src/` | Chapter-by-chapter Markdown sources |
| `tools/lexicon.py` | The single source of truth for the 500-word core |
| `tools/validate_examples.py` | Checks every Easy English example against the 500-word core |
| `tools/build.py` | Assembles the Markdown books and CSV from the sources |
| `tools/build_pdf.py`, `tools/book.css` | Render the HTML and PDF editions with WeasyPrint |

---

## The language in one minute

### Seven rules

1. **One word, one form.** No tense endings, plural endings, person endings, case changes, *-er/-est*, or *-ly*.
2. **Time goes before the verb.** **bin** = past; **now** = present (optional; present is the default); **wil** = future.
3. **Aspect is optional and outside the verb.** **dun** = completed/perfect; **de** = ongoing/progressive.
4. **`be` links; `de` does actions.** **Mi be happy.** / **Mi de read.** / **Mi be person that teach.**
5. **No articles, no plural `-s`, no possessive `'s`.** **book**, **plu book**, **mi book**, **book of Jan**.
6. **Questions use statement order.** Question word first; question mark or rising intonation for yes/no: **Yu bin go?** = Did you go?
7. **One idea per sentence.** Repeat the time particle when the time changes.

### The verb group

> **Subject — Time — no/never — Modal — dun — de — Verb/Predicate — Rest**

*Core restrictions:* do not combine **dun** with a modal; do not put **de** before **be**.

### The 500-word core

The core is exactly **500 unique headwords**, including grammar words, pronouns, time words, everyday verbs and nouns, adjectives, prepositions, connectors, and a small set of abstract/cultural words. The book's Chapter 13 lists all 500 alphabetically; the CSV is the same list.

**What “half the words” means:** Easy English is half the **vocabulary** of a 1,000-word learner core. It does not claim to replace the entire English dictionary. Specialized terms are built transparently from the core (**health house** = hospital, **word book** = dictionary, **person that teach** = teacher, **study of life** = biology) or borrowed when building would mislead. That keeps the grammar closed and the vocabulary open.

### A sample

```te
Mi bin get letter from Jan yesterday. Jan be mi friend. Hi live in village near mountain. Hi bin say that hi wil come to mi city next month. Hi wil come with hi sister. Dem wil take train. Hi wil be in mi city for one week. Hi want see mi school and book shop that mi like most.
```

*I got a letter from Jan yesterday. Jan is my friend. He lives in a village near the mountains. He said that he will come to my city next month. He will come with his sister. They will take the train. He will be in my city for one week. He wants to see my school and the bookshop I like most.*

Notice what is missing: articles, plural endings, tense endings, *said ... would*, *his*, *they*, *the*, *to*. Notice what remains: every piece of meaning that matters.

---

## Which file should I open first?

- **If you want to learn the language:** read `dist/Easy-English-Learning-Guide.pdf`. Start with the thirty-day plan and Lesson 1. The answer key is at the end.
- **If you want the full grammar, reference tables, readings, and the 500-word lexicon:** read `dist/Easy-English-Book.pdf`.
- **If you want to teach or adapt it:** edit `tools/lexicon.py`, the chapter sources in `book/src/` and `guide/src/`, then rebuild.

---

## Validation and build

The build has been checked with the repository's own validator:

- **500** lexicon entries, **500** unique words, no duplicates.
- **367** Easy English example blocks across the book and guide.
- **0** unknown words in any Easy English block. Only the 500 core words and proper names (Jan, Ana, China, English, Easy English) appear in the checked Easy English examples.

### Rebuild everything

From this folder:

```bash
python3 tools/build.py                 # assemble Markdown + CSV
python3 tools/validate_examples.py     # check every Easy English block against the core
python3 tools/validate_lexicon.py      # check count, duplicates, and group totals
```

To rebuild the PDFs, use a Python environment with `markdown` and `weasyprint` (the build here used a virtualenv at `/tmp/opencode/tenv`):

```bash
python3 tools/build_pdf.py     # requires markdown + weasyprint
python3 tools/build_docx.py    # requires python-docx + beautifulsoup4
```

Then copy the final PDFs/HTML to `dist/`:

```bash
mkdir -p dist
cp build/Easy-English-Book.pdf build/Easy-English-Book.html dist/
cp build/Easy-English-Learning-Guide.pdf build/Easy-English-Learning-Guide.html dist/
```

### What the validator does

`tools/validate_examples.py` reads every ```` ```te ```` block in both books, tokenizes the Easy English, and fails if it finds a word outside the 500-word core or the short proper-name allowlist. This is how the grammar stays honest: every example is actually written in the language it teaches.

`tools/validate_lexicon.py` checks that there are exactly 500 headwords, no duplicates, and that the group counts printed in Chapter 13 match the lexicon.

---

## Design notes and honest limits

- **No tense endings, but aspect remains.** `bin / now / wil` mark time; `dun` and `de` mark the speaker's view (completed vs ongoing). Aspect is not tense, and it is optional.
- **`be` and `de` are kept separate on purpose.** `be` links to a noun, adjective, or place. `de` marks ongoing action before a verb. This removes the ambiguity of English *be + -ing* and makes job compounds such as **person that teach** predictable.
- **Modals are reduced to three:** `can`, `must`, `should`. Past/future modality uses time before the modal (`bin can`, `wil must`, `bin should`). *Could, would, may,* and *might* are not separate words; their meanings are carried by time particles, `maybe`, `if`, and `wil`.
- **No passive voice in the core.** Active voice with a clear actor, or a general subject such as **some person** or **dem**, replaces it.
- **No `dun` with a modal in the core.** Complex modal perfects such as “must have finished” are paraphrased with **think** or **maybe**.
- **Technical terms are not all single words.** They are built with compounds, `person that` clauses, `for` phrases, `study of` phrases, zero conversion, or borrowing. A physics paper will still borrow *quark* and *photon*; its grammar will still be Easy English.
- **This is a proposal, not a claim that standard English will disappear.** Standard English remains for literature, law, and the inherited vocabulary of science and culture. Easy English is a candidate for the fast, fair, global second language of the next century.

---

## Quick reference

| English | Easy English |
|---|---|
| I went. | **Mi bin go.** |
| I have gone. | **Mi dun go.** |
| I had gone. | **Mi bin dun go.** |
| I am going. | **Mi de go.** |
| I was going. | **Mi bin de go.** |
| I will go. | **Mi wil go.** |
| I have been going. | **Mi dun de go.** |
| I am happy. | **Mi be happy.** |
| I was happy. | **Mi bin be happy.** |
| I have been happy. | **Mi dun be happy.** |
| I can go. | **Mi can go.** |
| I could go. | **Mi bin can go.** |
| I must go. | **Mi must go.** |
| I had to go. | **Mi bin must go.** |
| I should go. | **Mi should go.** |
| I should have gone. | **Mi bin should go.** |
| Did you go? | **Yu bin go?** |
| Where did you go? | **Where yu bin go?** |
| What is this? | **What this be?** |
| Whose book is this? | **This be book of who?** |
| The books are on the table. | **Plu book be on table.** |
| I have no money. | **Mi have no money.** |
| I don't have any money. | **Mi no have any money.** |
| Nobody came. | **No person bin come.** |
| Don't go. | **No go.** |
| If I had time, I would go. | **If mi bin have time, mi wil go.** |
| He said he would come. | **Hi bin say that hi wil come.** |
| teacher | **person that teach** |
| hospital | **health house** |
| dictionary | **word book** |
| washing machine | **machine for wash clothes** |
| biology | **study of life** |

---

*The Easy English Project · First edition · December 2026*
