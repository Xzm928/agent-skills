---
name: exam-solution-maker
version: "1.1"
description: >-
  Generate publication-grade, mathematically verified solution manuals (PDF) for
  any exams, past papers, mock tests, question banks, workbooks, or textbook
  exercises in PDF, Word (.docx), or image formats across any academic subject,
  with optional primary/supplementary textbook grounding, objective-answer
  summaries, Python computation checks, and clean minimalist double-sided Typst
  typesetting (cover, TOC, right-hand odd-page starts per unit/paper/chapter).
  Use when the user asks to make, compile, or typeset solutions or answer keys
  for 试卷、历年真题、模拟卷、题库、练习册或教材课后习题.
---

# Exam & Exercise Solution Manual Maker (`exam-solution-maker`)

## Overview

End-to-end workflow for turning any set of **exams, past papers, mock tests, question banks, workbooks, or textbook exercises** (in PDF, `.docx`, image, or text formats) into a clean, minimalist, publication-grade **PDF solution manual** (keeping Typst `.typ` sources). Works across any discipline and supports both **with** and **without** reference textbooks.

## Dependencies

- **Installed Skills**: None required.
- **Python Environment**: Python 3 with `typst` and `pymupdf` (core for PDF extraction, compilation, and parity auditing); `python-docx` for `.docx` inputs; `numpy` / `scipy` / `sympy` recommended for verifying quantitative/STEM calculations.
- Always check the environment first via `exam_tools.py check-env`. If a required package is missing, notify the user upfront and offer the install command or an alternative output format.

## Default Format & Layout Rules (Fixed Defaults — Announce Upfront!)

Unless the user explicitly overrides them, EVERY generated solution manual uses these defaults:

1. **Output Format, Location & Automatic Cleanup**:
   - Default output format is clean **PDF** accompanied by the **lightweight editable Typst typesetting sources** (`main.typ`, `template.typ`, `chapters/`).
   - **Target save location (confirm upfront!)**: Place the final generated file(s) in **the same directory as the referenced source/exam file** (when a local path is provided) **or on the user's Desktop** (e.g., when files are uploaded directly without a local folder, or if the user prefers Desktop). Always propose the exact target path and confirm with the user before generating.
   - **Automatic cleanup of intermediate/temporary files**: After the final PDF is verified and delivered, **always delete all intermediate/temporary files** (`exams/`, `refs/`, `previews/`, `scripts/`, `verify/`, working scratch folders, audit JSONs).
   - **Source retention default (confirm upfront!)**: Default is `keep-source` (**keep the lightweight Typst sources alongside the final PDF**, while automatically deleting all intermediate/temporary files); confirm upfront in case the user prefers `pdf-only` (deleting the `.typ` sources too).
2. **Visual Style**: Minimalist monochrome academic typesetting (`Noto Serif SC` / `SimSun` body, `Noto Sans SC` / `SimHei` headings, crisp booktabs three-line tables, zero flashy colors or decorative callout boxes).
3. **Book Structure**:
   - **Cover page** (Page 1) + blank verso (Page 2) with concise editorial notes (scope, textbook basis or independent standard basis, layout conventions).
   - **Table of Contents** (Page 3) with exact automatic page numbers and clickable PDF bookmarks.
   - **Right-hand (odd) page unit starts**: Every exam paper, year, workbook chapter, or exercise unit starts on a **physical odd (right-hand) page**, inserting truly blank headerless/footerless even pages automatically when needed (ready for double-sided printing).
4. **Per-Unit Solution Structure**:
   - Start each unit/paper/chapter with a compact **objective-answer summary grid** (选择题、多选题、判断题答案速查汇总, whenever objective questions exist).
   - Follow immediately with **complete question-by-question solutions** in original numbering order, showing full derivations, verified numerical steps, three-line tables, and subtle `#note[...]` callouts for any source-paper typos or alternate conventions.
5. **Reference Textbooks (Optional)**:
   - When the user supplies primary (and optional supplementary) reference textbooks, ground terminology, definitions, and short-answer frameworks in the primary textbook first and supplement with the secondary textbook.
   - When **no reference textbooks are provided**, solve independently using authoritative discipline standards and note this cleanly on the cover.

## Quick Start

Locate the bundled helper script at `./scripts/exam_tools.py` (relative to this skill directory) and run it with `python` (or `uv run` if `uv` is available; always verify environment first):

```powershell
# 1. Check local dependencies
python "<SKILL_DIR>/scripts/exam_tools.py" check-env --output "<WORK>/env.json"

# 2. Extract problem set (PDF / DOCX / image / folder)
python "<SKILL_DIR>/scripts/exam_tools.py" extract --input "<EXAM_PATH>" --output "<WORK>/exams"

# 3. (Optional) Index each reference textbook provided by user
python "<SKILL_DIR>/scripts/exam_tools.py" index-ref --input "<TEXTBOOK_PATH>" --name primary --output "<WORK>/refs"

# 4. Initialize Typst project using bundled template.typ
python "<SKILL_DIR>/scripts/exam_tools.py" init-project --output "<WORK>" --title "科目名称试题解析" --refs "主依教材：……"

# 5. Compile final PDF, audit odd-page parity & TOC, render sample previews
python "<SKILL_DIR>/scripts/exam_tools.py" build-audit --project "<WORK>" --pdf-name "试题解析.pdf" --require-odd true --output "<WORK>/audit_report.json"

# 6. Deliver to user-confirmed destination (source folder or Desktop), keeping lightweight Typst sources & deleting temp files
python "<SKILL_DIR>/scripts/exam_tools.py" deliver --project "<WORK>" --pdf-name "试题解析.pdf" --dest "<CONFIRMED_DEST_DIR>" --retention keep-source
```

## Utility Scripts (`./scripts/exam_tools.py`)

All subcommands write structured outputs to files (`--output`) and print only concise status summaries to stdout:

- `check-env --output <env.json>` — Checks `typst`, `pymupdf`, `docx`, `numpy`, `scipy`, `sympy`, and template availability.
- `extract --input <path> --output <dir> [--split-pattern <regex>] [--render-flagged true|false]` — Extracts text from `.pdf`, `.docx`, `.txt`/`.md`, or catalogs image files/directories; automatically detects scanned image-only PDF pages and embedded figure/chart pages, rendering flagged pages to `<dir>/flagged_pages/*.png` so the agent can read them visually with `read_file`.
- `index-ref --input <path> --name <alias> --output <dir>` — Indexes an optional reference textbook (`.pdf`/`.docx`/`.txt`). Automatically checks whether a PDF has a searchable text layer (`has_text_layer: true/false`).
- `search-ref --ref-dir <dir> --name <alias> (--query <kw> | --pages <p1-p2>) --limit <N> --output <file>` — Searches an indexed reference by keyword (`--limit` required) or retrieves/renders a page range (automatically renders PNGs if the reference PDF is image-only scanned!).
- `init-project --output <dir> --title <str> [--subtitle <str>] [--kicker <str>] [--refs <str>] [--with-cover true|false] [--with-toc true|false] [--double-sided true|false] [--open-right true|false]` — Copies `./resources/template.typ` and generates a ready-to-edit `main.typ` skeleton plus `chapters/`, `verify/`, `exams/`, `refs/`.
- `build-audit --project <dir> --pdf-name <name> --require-odd <true|false> --output <report.json>` — Runs static syntax checks (flags forbidden Typst `bar(...)` calls), compiles `main.typ` to PDF, verifies physical odd-page starts for every level-1 unit/chapter, checks for replacement glyphs (`U+FFFD`), and renders sample preview PNGs into `<project>/previews/`.
- `deliver --project <dir> --pdf-name <name> --dest <dir> --retention <pdf-only|keep-source|keep-all> [--output <report.json>]` — Copies the final PDF (and Typst sources if `keep-source`) to the user-confirmed destination directory (same folder as referenced files or Desktop) and cleans up intermediate/working files per the user's retention preference.

## End-to-End Workflow

### Step 1: Intake, Environment Check & File Extraction
1. Create a clean project working directory (in the user's active workspace or scratch directory).
2. Run `check-env` and `extract` on all input problem files (PDF, Word, images, or folder).
   - If the input is a multi-year/multi-chapter PDF, pass `--split-pattern` (or inspect `extracted_all.txt` and split cleanly into `exams/01_...txt`, `02_...txt`, etc.).
   - Read every flagged scanned page (`scanned_pages`) and embedded chart/figure page (`embedded_figure_pages`) visually with `read_file` and transcribe them verbatim before solving.
3. If the user supplied reference textbooks, run `index-ref` on each one. (If files live outside the command sandbox on Windows, run only the single read-only extraction step with user permission or copy needed files into the working directory.)

### Step 2: Mandatory Upfront Confirmation & Issue Reporting Gate
**BEFORE authoring full solutions or compiling**, send one concise, structured message to the user covering ALL FOUR items below:
1. **Default format & layout announcement**: Explicitly state the defaults (PDF output; minimalist monochrome style; cover + TOC + each unit/paper/chapter starting on a right-hand odd page; objective-answer summary table before full solutions; reference textbook basis — or independent authoritative basis if no textbook was provided) and ask if the user wants any temporary overrides (e.g., single-sided continuous layout, skipping TOC for a single worksheet, or exporting Word/Markdown in addition).
2. **Output directory confirmation**: Propose saving the generated file(s) to **the same directory as the referenced source/exam file** (when a local path is available) **or to the user's Desktop**, displaying the exact proposed path and asking the user to confirm or specify another folder.
3. **Non-PDF file retention confirmation**: State that **all intermediate/temporary files** (extracted texts, textbook caches, preview images, verification scripts, and temporary working directories) will be **automatically deleted after delivery**, while the **lightweight editable Typst typesetting sources** (`main.typ`, `template.typ`, `chapters/`) will be **kept by default** (`keep-source`) alongside the PDF so future edits are effortless; ask if the user prefers `pdf-only` instead.
4. **Upfront issue report + proposed solutions** (whenever ANY anomaly was detected in Step 1):
   - *Missing dependencies*: state what is missing and offer the install command or fallback.
   - *Scanned exam pages / embedded images*: list page numbers and propose visual transcription.
   - *Missing questions, missing figures, or incomplete "回忆版" papers*: list affected items and propose solving all complete items in full while providing standard formula/method frameworks for incomplete ones.
   - *Image-only scanned reference textbook PDF (`has_text_layer: false`)*: explain clearly that the PDF has no searchable text layer and propose: (a) using the textbook's standard framework + rendering specific pages via `search-ref --pages` when verifying disputed definitions/formulas (recommended), or (b) letting the user supply a text-searchable edition.

Wait for the user's confirmation or override instructions before starting full authoring (only skip waiting if the user has already explicitly specified layout, save location, and file retention in their prompt AND zero issues were detected).

### Step 3: Solve, Ground & Verify with Python
1. **Reference Grounding**: When a text-indexed textbook is available, query `search-ref` to align key definitions, classifications, formulas, and short-answer points with the primary textbook (supplementing with secondary textbooks where needed).
2. **Mandatory Quantitative Verification**: For EVERY computational, algebraic, statistical, numerical, table-completion, or integral problem, write and run a Python verification script in `<project>/verify/` (using `numpy` / `scipy` / `sympy` or stdlib `math`/`fractions`). Respect each paper's stated rounding and critical-value conventions. Never rely on mental arithmetic.
3. **Source Typos**: Whenever verification uncovers a source-paper printing error (e.g., misplaced decimal, variable swap, wrong sign), document it concisely inside a `#note[...]` block under that question while solving cleanly.

### Step 4: Author Modular Typst Chapters (Parallelize When Large)
Read `./references/typst_math_guide.md` before writing `.typ` files.
- Run `init-project` with the confirmed title, subtitle, references, and layout flags (`--open-right`, `--with-toc`, `--with-cover`, `--double-sided`).
- Write one modular file per paper/year/chapter/unit under `chapters/` (each starting with `#import "../template.typ": *`, `#unit-chapter("...")`, `#answer-summary(...)` if objective questions exist, and `#sec(...)` + `#qa(...)` blocks).
- **Parallelization rule**:
  - **1–3 units**: author sequentially in the main conversation.
  - **4+ units** (e.g., 10–16 years of past exams or a full 12-chapter textbook): shard into groups of 3–4 units and launch parallel `self` subagents. Give each subagent exact paths to `template.typ`, `typst_math_guide.md`, its unit texts, and reference index; require every subagent to run Python verification and compile-test its chapters before returning.
- Add all `#include "chapters/..."` lines in order inside `main.typ`.

### Step 5: Compile, Audit, Visually Inspect & Deliver
1. Run `build-audit` in the working directory to perform static checks, compile the complete PDF, assert odd-page parity (when enabled), verify zero replacement glyphs, and render preview PNGs.
2. **Visual Verification (Mandatory)**: Inspect the rendered preview PNGs in `<project>/previews/` (at minimum: cover, TOC, a unit opener showing the objective-answer summary, a body page with headers/footers, and a page with tables/formulas/diagrams) using `read_file`. Fix any spacing, overflow, header overlap, or math rendering issues and re-run `build-audit` until `passed: true`.
3. **Deliver & Automatically Clean Up Temporary Files**: Run `deliver --project "<WORK>" --pdf-name "<PDF>" --dest "<CONFIRMED_DEST>" --retention <keep-source|pdf-only>` (default `keep-source`) to place the final PDF (and lightweight `*_source/` Typst sources by default) in the user-confirmed destination directory (same directory as the referenced source file, or Desktop) and **automatically delete all intermediate/temporary files and working directories**. (On Windows, if `<CONFIRMED_DEST>` is outside the command sandbox, run only this final delivery step with permission.)
4. Deliver clickable `file:///` links to the final delivered file(s), summarizing the confirmed layout checks, cleanup status, and any source-paper errata noted.

## Common Mistakes

1. **Using `bar(x)` for sample mean / complement in Typst**: In Typst math, `bar(x)` renders absolute value $|x|$! Always use `overline(x)` / `overline(A)` (or the template helpers `#xbar`, `#Xbar`, `#Abar`). `build-audit` automatically catches `bar(`.
2. **Broken odd-page starts via `context { page(...) }`**: Never hand-roll odd-page breaks with conditional `page(...)` calls inside `context` (convergence can drift on long books). Always use the template's `#unit-chapter(...)`, which combines native `pagebreak(to: "odd")` with `<unit-end>` metadata so blank even verso pages have zero headers/footers.
3. **Missing embedded figures or scanned pages**: Never assume PDF text extraction captured the whole paper. Always inspect `manifest.json` from `extract` for `scanned_pages` and `embedded_figure_pages`, and visually read every flagged page.
4. **Silent mental arithmetic errors**: Always verify tables, ANOVA cells, regressions, probabilities, and calculus steps in Python before typesetting.
5. **Assuming a textbook is always required**: Reference textbooks are optional — if none are attached, never block or error; solve independently with authoritative domain knowledge and note it clearly on the cover.
