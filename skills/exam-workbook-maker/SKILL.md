---
name: exam-workbook-maker
version: "1.0"
description: >-
  Generate clean, minimalist, publication-grade exercise workbooks (做题本 / 刷题本
  PDF) from textbooks, past exam papers, question banks, mock tests, or practice
  workbooks in PDF, Word (.docx), or image formats across any academic subject.
  Features Higher Education Press-style TOC, body-only page numbering starting
  at 1, right-hand odd-page chapter starts, generous adaptive blank writing
  space with no dividing lines between problems, visual scan verification for
  exact formulas, vector figure redrawing, and single/multi-volume builds. Use
  when the user asks to create a 做题本、刷题本、习题本、空白练习册 or printable
  problem workbook without solutions.
---

# Exercise & Exam Workbook Maker (`exam-workbook-maker`)

## Overview

End-to-end workflow for turning any **textbook exercise set, past exam collection, mock test, question bank, or practice book** (PDF, `.docx`, images, or plain text; single volume or multi-volume) across any academic subject into a clean, minimalist, double-sided printable **exercise workbook (做题本 / 刷题本 PDF)** — with **questions + generous blank writing space only** (no solutions by default; optional answer appendix only if explicitly requested).

## Dependencies

- **Installed Skills**: None required (self-contained sibling to `exam-solution-maker`).
- **Python Environment**: Python 3 with `typst` and `pymupdf` (required); `python-docx` for `.docx` inputs. Run `workbook_tools.py check-env` first; if anything is missing, notify the user upfront with the install command.

## Default Format & Layout Rules (Fixed Defaults — Announce Upfront, Allow Overrides)

1. **Workbook Only (No Solutions)**: Transcribe exercises faithfully with generous blank writing space underneath. Omit answer keys unless the user explicitly asks to append brief answers at the back.
2. **Minimalist Cover**: Top kicker + main title + subtitle + optional concise edition line (e.g. `华师第五版`). **No** textbook-basis paragraphs, version disclaimers, or usage-note blocks on the cover.
3. **Higher Education Press-Style TOC**: Right-aligned `目 录` with crisp vertical accent bar & thin rule; bold `Noto Serif SC` (10.6 pt, `sticky: true` to prevent orphaned chapter titles) for chapters, regular `Noto Serif SC` (9.8 pt, indented 2 em) for exercise sections, and uniform fine gray dotted leaders across both levels.
4. **Double-Sided Printing & Body-Only Page Numbering**:
   - A4 double-sided margins (`inside: 24mm, outside: 18mm`);
   - **Every chapter/unit starts on a physical odd (right-hand) page**, inserting truly blank headerless/footerless even pages automatically when needed;
   - **Page numbers start at `1` on the first body page** (`#start-body()`); cover and TOC display no Arabic page numbers.
5. **Clean Problem Layout & Generous Writing Space**:
   - **No dividing lines (solid or dashed) between problems**;
   - **No chapter-level problem-count subtitle** under chapter headings;
   - Adaptive pure-white writing space (`58mm`–`118mm` via `#prob`), with breakable 2–3 column grouped rows (`#prob-list`) for 8+ sub-part calculation lists;
   - Subtle top-right mastery checkboxes (`☐ ☐`), preserved textbook difficulty dividers (`#ext-divider()`), inline `#ref-note[...]` clarifications for referenced equations/theorems, and crisp monochrome vector SVGs (`figures/*.svg`) for required figures.
6. **Preview-First for Multi-Chapter Books**: For multi-chapter textbooks/collections (≥3 chapters), generate a **Cover + TOC + Chapter 1 preview PDF** first for user confirmation before building all remaining chapters. (For single papers or short worksheets, build directly after upfront confirmation.)
7. **Delivery & Automatic Cleanup**:
   - Confirm target save location upfront (**same directory as the referenced source file**, or **Desktop**);
   - After delivery, **always delete all intermediate/temporary files** (rendered scan PNGs, OCR texts, previews, scratch folders) and **keep the lightweight editable Typst sources by default** (`keep-source`, overridable to `pdf-only`).

## Quick Start

Locate `./scripts/workbook_tools.py` relative to this skill directory:

```powershell
# 1. Check local dependencies
python "<SKILL_DIR>/scripts/workbook_tools.py" check-env --output "<WORK>/env.json"

# 2. Scan & render section-end / exercise pages (prevents missing OCR-invisible banners)
python "<SKILL_DIR>/scripts/workbook_tools.py" scan-extract --input "<BOOK_PATH>" --output "<WORK>/extracted" --dpi 165

# 3. Scaffold project with bundled workbook_template.typ
python "<SKILL_DIR>/scripts/workbook_tools.py" init-project --output "<WORK>" --title "数学分析（第五版）上册" --subtitle "课后习题与总练习题做题本" --edition "华师第五版"

# 4. Compile PDF, audit odd-page chapter starts & body page 1, render sample previews
python "<SKILL_DIR>/scripts/workbook_tools.py" build-audit --project "<WORK>" --main main.typ --pdf-name "做题本.pdf" --require-odd true --output "<WORK>/audit.json"

# 5. Deliver PDF(s) + lightweight Typst sources to confirmed folder & delete all temp files
python "<SKILL_DIR>/scripts/workbook_tools.py" deliver --project "<WORK>" --pdf-names "做题本.pdf" --dest "<CONFIRMED_DEST>" --retention keep-source
```

## Utility Scripts (`./scripts/workbook_tools.py`)

- `check-env --output <env.json>` — Verifies `typst`, `pymupdf`, `python-docx`, and template availability.
- `scan-extract --input <path> --output <dir> [--dpi 165] [--render-all-sections true|false]` — Extracts text and uses PDF bookmarks (TOC) to automatically render every section-end and chapter-end page to PNG so black-banner exercise headers (e.g. `习题 12.1`) and complex formulas are never missed by OCR.
- `init-project --output <dir> --title <str> [--subtitle <str>] [--edition <str>] [--toc-depth 1|2] [--open-right true|false] [--body-page-one true|false]` — Copies `./resources/workbook_template.typ` and generates `main.typ`, `chapters/`, and `figures/`.
- `build-audit --project <dir> [--main main.typ] --pdf-name <name> [--require-odd true|false] --output <report.json>` — Runs static syntax checks (blocks `bar(`, `varphi`, `image.decode`), compiles PDF, verifies odd-page starts for every chapter, checks first body footer (`1`), checks for `U+FFFD` glyphs, and renders preview PNGs into `<project>/previews/`.
- `deliver --project <dir> --pdf-names "<a.pdf,b.pdf>" --dest <dir> [--retention keep-source|pdf-only] [--source-folder-name <name>]` — Copies final PDF(s) (and lightweight Typst sources by default) to the user-confirmed destination and **automatically deletes all intermediate/temporary files**.

## End-to-End Workflow

### Step 1: Intake, Environment Check & Visual Page Extraction
1. Create a working directory inside scratch/workspace and run `check-env`.
2. Run `scan-extract` on each input volume/file. Always inspect `manifest.json` to see all chapters, sections, and candidate exercise page PNGs.

### Step 2: Mandatory Upfront Confirmation Gate
Before full authoring, present one concise confirmation covering:
1. Default format & layout rules (pure workbook without solutions, minimalist cover with optional edition line, HEP-style TOC, body-only page numbering starting at `1`, right-hand odd-page chapter starts, no dividing lines, generous adaptive blank writing space, subtle `☐ ☐` checkboxes) — allowing any temporary override.
2. Whether to run **Cover + TOC + Chapter 1 preview first** (default for ≥3 chapters) or build all chapters directly.
3. Confirmed output directory (**same folder as referenced source files** or **Desktop**) and file retention (`keep-source` default vs `pdf-only`, always auto-deleting all temp files).
4. Any detected issues (missing deps, blurry scans, missing pages) with concrete proposed solutions.

### Step 3: Visual Scan Verification & Chapter Authoring
Read `./references/typst_workbook_guide.md` before writing `.typ` chapters.
- **Never rely on OCR text alone for STEM/math formulas!** Inspect every actual exercise page PNG via `read_file` to verify signs, exponents, limits, integrals, partial derivatives, piecewise cases, and diagrams verbatim.
- Preserve `#ext-divider()`, add `#ref-note[...]` whenever a problem references an earlier numbered equation/theorem, and redraw essential figures as clean monochrome SVGs in `figures/`.
- **Parallelize large books**: For 4+ chapters (or two-volume textbooks), shard into groups of 3–4 chapters and launch parallel `self` subagents; require every subagent to visually check scans and compile-test its chapters before returning.

### Step 4: Compile, Audit, Visual Inspection & Delivery
1. Run `build-audit` on each volume and visually inspect rendered PNGs (`previews/*.png`: cover, TOC pages, chapter opener, figure/long-list page) via `read_file` to verify zero orphaned TOC headings, zero clipped formulas, and balanced writing space.
2. Run `deliver` to copy final PDF(s) (and lightweight Typst sources by default) to the user-confirmed destination and delete the entire temporary working directory.

## Common Mistakes

1. **Missing exercise sections due to OCR-invisible banners**: Textbooks often print `习题 X.Y` in white text on a black pill banner that OCR drops. Always use `scan-extract` (which renders section-end pages from PDF TOC boundaries) and check the PNGs visually.
2. **Typst 0.15 math pitfalls**: Never use `bar(x)` (renders `|x|`, use `overline(x)`), `diff` (removed, use `partial`), `varphi` (use `phi`), `image.decode` (removed, save external `.svg` + `#image`), or `f_n(x)` without a space (`f_n (x)`).
3. **Cramming 10+ sub-parts into one `#prob`**: Always use `#prob-list(...)` for long calculation lists so pages break gracefully with ample writing space after every 2–3 sub-parts.
4. **Forgetting `#start-body()` before Chapter 1**: Without `#start-body()`, page numbers start at physical page 5 instead of body page `1`.
