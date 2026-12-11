#!/usr/bin/env python3
"""
CLI utility for the `exam-solution-maker` skill.

Supports extracting problem sets (PDF, DOCX, images, TXT/MD), indexing and
searching optional reference textbooks (including scanned PDF page rendering),
scaffolding minimalist Typst book projects, and compiling + auditing final PDFs.

All verbose results are written to files specified by `--output`.
"""

import argparse
import importlib.util
import json
import os
import re
import shutil
import sys
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_SRC = SKILL_ROOT / "resources" / "template.typ"


def str2bool(val: str) -> bool:
    low = val.strip().lower()
    if low in {"true", "1", "yes", "y"}:
        return True
    if low in {"false", "0", "no", "n"}:
        return False
    raise argparse.ArgumentTypeError(f"Expected boolean (true/false), got: {val}")


def die(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------------------
# Subcommand: check-env
# ---------------------------------------------------------------------------
def cmd_check_env(args: argparse.Namespace) -> None:
    pkgs = {
        "typst": "Typst PDF compiler (required for PDF output)",
        "pymupdf": "PDF extraction, rendering, and parity auditing (required for PDF)",
        "docx": "Word (.docx) reader (python-docx, required for DOCX input)",
        "numpy": "Numerical verification (recommended for STEM/stats)",
        "scipy": "Statistical distributions & tests verification (recommended)",
        "sympy": "Symbolic math verification (optional)",
    }
    status = {}
    for mod, desc in pkgs.items():
        found = importlib.util.find_spec(mod) is not None
        status[mod] = {"installed": found, "purpose": desc}

    missing_core = [m for m in ("typst", "pymupdf") if not status[m]["installed"]]
    report = {
        "python_version": sys.version,
        "template_exists": TEMPLATE_SRC.exists(),
        "packages": status,
        "missing_core": missing_core,
        "ready_for_pdf_build": len(missing_core) == 0 and TEMPLATE_SRC.exists(),
    }
    out_path = Path(args.output)
    write_json(out_path, report)
    print(f"Environment check written to: {out_path}")
    if missing_core:
        print(f"Missing core packages: {', '.join(missing_core)} (install via: pip install {' '.join(missing_core)})")


# ---------------------------------------------------------------------------
# Subcommand: extract
# ---------------------------------------------------------------------------
def cmd_extract(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out_dir = Path(args.output)
    if not inp.exists():
        die(f"Input path not found: {inp}")
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "input": str(inp.resolve()),
        "input_type": None,
        "total_pages_or_files": 0,
        "scanned_pages": [],
        "embedded_figure_pages": [],
        "rendered_pages": [],
        "text_files": [],
        "warnings": [],
    }

    # Case 1: Directory of images or mixed files
    if inp.is_dir():
        files = sorted(p for p in inp.iterdir() if p.is_file())
        imgs = [p for p in files if p.suffix.lower() in IMAGE_EXTS]
        manifest["input_type"] = "directory"
        manifest["total_pages_or_files"] = len(files)
        manifest["image_files"] = [str(p.resolve()) for p in imgs]
        manifest["other_files"] = [str(p.resolve()) for p in files if p.suffix.lower() not in IMAGE_EXTS]
        if imgs:
            manifest["warnings"].append(
                f"Detected {len(imgs)} image file(s); read them visually with read_file to transcribe questions."
            )
        write_json(out_dir / "manifest.json", manifest)
        print(f"Directory manifest written to: {out_dir / 'manifest.json'} ({len(imgs)} images, {len(files)} total files)")
        return

    ext = inp.suffix.lower()

    # Case 2: Single image
    if ext in IMAGE_EXTS:
        manifest["input_type"] = "image"
        manifest["total_pages_or_files"] = 1
        manifest["image_files"] = [str(inp.resolve())]
        manifest["warnings"].append("Single image input; transcribe visually using read_file.")
        write_json(out_dir / "manifest.json", manifest)
        print(f"Image manifest written to: {out_dir / 'manifest.json'}")
        return

    # Case 3: Plain text / Markdown
    if ext in {".txt", ".md"}:
        txt = inp.read_text(encoding="utf-8", errors="replace")
        dest = out_dir / "extracted_all.txt"
        dest.write_text(txt, encoding="utf-8")
        manifest["input_type"] = "text"
        manifest["total_pages_or_files"] = 1
        manifest["text_files"] = [str(dest)]
        write_json(out_dir / "manifest.json", manifest)
        print(f"Text copied to: {dest}")
        return

    # Case 4: Word (.docx)
    if ext == ".docx":
        try:
            import docx  # type: ignore
        except ImportError:
            die("python-docx is required for .docx inputs. Install with: pip install python-docx")
        doc = docx.Document(str(inp))
        lines = []
        for p in doc.paragraphs:
            if p.text.strip():
                lines.append(p.text)
        for ti, tbl in enumerate(doc.tables, 1):
            lines.append(f"\n[Table {ti}]")
            for row in tbl.rows:
                lines.append(" | ".join(cell.text.strip().replace("\n", " ") for cell in row.cells))
        # Check embedded images in docx zip
        img_count = sum(1 for rel in doc.part.rels.values() if "image" in rel.target_ref.lower())
        dest = out_dir / "extracted_all.txt"
        dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        manifest["input_type"] = "docx"
        manifest["total_pages_or_files"] = 1
        manifest["text_files"] = [str(dest)]
        manifest["docx_embedded_images"] = img_count
        if img_count > 0:
            manifest["warnings"].append(
                f"DOCX contains {img_count} embedded image(s)/formula image(s); inspect word/media/* visually if needed."
            )
            # Extract embedded media for inspection
            import zipfile
            media_dir = out_dir / "docx_media"
            media_dir.mkdir(exist_ok=True)
            with zipfile.ZipFile(inp, "r") as zf:
                extracted_media = []
                for name in zf.namelist():
                    if name.startswith("word/media/"):
                        target = media_dir / Path(name).name
                        target.write_bytes(zf.read(name))
                        extracted_media.append(str(target))
            manifest["rendered_pages"] = extracted_media
        write_json(out_dir / "manifest.json", manifest)
        print(f"DOCX extracted to: {dest} (embedded images: {img_count})")
        return

    # Case 5: PDF
    if ext == ".pdf":
        try:
            import pymupdf  # type: ignore
        except ImportError:
            die("pymupdf is required for PDF extraction. Install with: pip install pymupdf")
        doc = pymupdf.open(str(inp))
        manifest["input_type"] = "pdf"
        manifest["total_pages_or_files"] = len(doc)
        toc = doc.get_toc()
        manifest["pdf_toc"] = [{"level": lv, "title": title, "page": pg} for lv, title, pg in toc]

        pages_text = []
        render_dir = out_dir / "flagged_pages"

        for idx, page in enumerate(doc, 1):
            txt = (page.get_text() or "").strip()
            pages_text.append((idx, txt))
            # Detect scanned page (minimal text layer)
            alnum_count = len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", txt))
            imgs = page.get_images(full=True)
            # Filter out tiny icons/watermarks (< 200px in both dimensions)
            large_imgs = [(img[2], img[3]) for img in imgs if img[2] >= 200 or img[3] >= 200]
            is_scanned = alnum_count < 30 and len(large_imgs) > 0
            if is_scanned:
                manifest["scanned_pages"].append(idx)
            elif large_imgs:
                manifest["embedded_figure_pages"].append({"page": idx, "image_sizes": large_imgs})

            if args.render_flagged and (is_scanned or large_imgs):
                render_dir.mkdir(exist_ok=True)
                png = render_dir / f"page_{idx:03d}.png"
                page.get_pixmap(dpi=150).save(str(png))
                manifest["rendered_pages"].append(str(png))

        doc.close()

        all_txt_path = out_dir / "extracted_all.txt"
        with open(all_txt_path, "w", encoding="utf-8") as f:
            for idx, txt in pages_text:
                f.write(f"=== PAGE {idx} ===\n{txt}\n\n")
        manifest["text_files"].append(str(all_txt_path))

        # Optional regex splitting into units/papers/chapters
        if args.split_pattern:
            pat = re.compile(args.split_pattern)
            boundaries = []
            for idx, txt in pages_text:
                head = "\n".join(txt.splitlines()[:6])
                m = pat.search(head)
                if m:
                    boundaries.append((idx, m.group(0).strip()))
            if boundaries:
                split_dir = out_dir / "units"
                split_dir.mkdir(exist_ok=True)
                units_meta = []
                for bi, (start_pg, label) in enumerate(boundaries):
                    end_pg = boundaries[bi + 1][0] - 1 if bi + 1 < len(boundaries) else len(pages_text)
                    safe_name = re.sub(r'[\\/:*?"<>|\s]+', "_", label)[:48] or f"unit_{bi+1:02d}"
                    unit_file = split_dir / f"{bi+1:02d}_{safe_name}.txt"
                    chunk = "\n\n".join(
                        f"--- [PDF Page {p}] ---\n{t}"
                        for p, t in pages_text[start_pg - 1 : end_pg]
                    )
                    unit_file.write_text(chunk + "\n", encoding="utf-8")
                    units_meta.append({
                        "index": bi + 1,
                        "label": label,
                        "start_page": start_pg,
                        "end_page": end_pg,
                        "file": str(unit_file),
                    })
                    manifest["text_files"].append(str(unit_file))
                manifest["split_units"] = units_meta

        if manifest["scanned_pages"]:
            manifest["warnings"].append(
                f"Detected {len(manifest['scanned_pages'])} scanned page(s) with no/minimal text layer: {manifest['scanned_pages']}"
            )
        if manifest["embedded_figure_pages"]:
            fig_pgs = [x["page"] for x in manifest["embedded_figure_pages"]]
            manifest["warnings"].append(
                f"Detected {len(fig_pgs)} page(s) with embedded charts/figures: {fig_pgs}"
            )

        write_json(out_dir / "manifest.json", manifest)
        print(
            f"PDF extracted ({len(pages_text)} pages) -> {out_dir / 'manifest.json'} | "
            f"scanned={len(manifest['scanned_pages'])}, figure_pages={len(manifest['embedded_figure_pages'])}"
        )
        return

    die(f"Unsupported input file extension: {ext}. Supported: .pdf, .docx, .txt, .md, or image files.")


# ---------------------------------------------------------------------------
# Subcommand: index-ref
# ---------------------------------------------------------------------------
def cmd_index_ref(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out_dir = Path(args.output)
    alias = re.sub(r"[^A-Za-z0-9_-]+", "_", args.name.strip())
    if not inp.exists():
        die(f"Reference file not found: {inp}")
    out_dir.mkdir(parents=True, exist_ok=True)

    ext = inp.suffix.lower()
    meta = {
        "alias": alias,
        "source_path": str(inp.resolve()),
        "file_type": ext.lstrip("."),
        "total_pages": 0,
        "has_text_layer": False,
        "toc": [],
        "text_index_file": None,
    }

    if ext in {".txt", ".md"}:
        txt = inp.read_text(encoding="utf-8", errors="replace")
        idx_file = out_dir / f"{alias}_text.txt"
        idx_file.write_text(f"=== PAGE 1 ===\n{txt}\n", encoding="utf-8")
        meta["total_pages"] = 1
        meta["has_text_layer"] = len(txt.strip()) > 0
        meta["text_index_file"] = str(idx_file)
    elif ext == ".docx":
        try:
            import docx  # type: ignore
        except ImportError:
            die("python-docx is required to index .docx references. Install with: pip install python-docx")
        doc = docx.Document(str(inp))
        txt = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        idx_file = out_dir / f"{alias}_text.txt"
        idx_file.write_text(f"=== PAGE 1 ===\n{txt}\n", encoding="utf-8")
        meta["total_pages"] = 1
        meta["has_text_layer"] = len(txt.strip()) > 0
        meta["text_index_file"] = str(idx_file)
    elif ext == ".pdf":
        try:
            import pymupdf  # type: ignore
        except ImportError:
            die("pymupdf is required to index PDF references. Install with: pip install pymupdf")
        doc = pymupdf.open(str(inp))
        meta["total_pages"] = len(doc)
        meta["toc"] = [{"level": lv, "title": title, "page": pg} for lv, title, pg in doc.get_toc()]
        sample_pages = min(30, len(doc))
        sample_chars = sum(len((doc[p].get_text() or "").strip()) for p in range(sample_pages))
        meta["sample_chars_first_30_pages"] = sample_chars
        if sample_chars >= 300:
            meta["has_text_layer"] = True
            idx_file = out_dir / f"{alias}_text.txt"
            with open(idx_file, "w", encoding="utf-8") as f:
                for i, page in enumerate(doc, 1):
                    f.write(f"=== PAGE {i} ===\n{page.get_text()}\n")
            meta["text_index_file"] = str(idx_file)
        else:
            meta["has_text_layer"] = False
            meta["note"] = (
                "Scanned image-only PDF (no searchable text layer). "
                "Notify user upfront; use `search-ref --pages <p1-p2>` to render specific pages on demand."
            )
        doc.close()
    else:
        die(f"Unsupported reference file type: {ext}")

    meta_file = out_dir / f"{alias}_index.json"
    write_json(meta_file, meta)
    print(
        f"Indexed reference '{alias}' -> {meta_file} | "
        f"pages={meta['total_pages']}, has_text_layer={meta['has_text_layer']}"
    )


# ---------------------------------------------------------------------------
# Subcommand: search-ref
# ---------------------------------------------------------------------------
def cmd_search_ref(args: argparse.Namespace) -> None:
    ref_dir = Path(args.ref_dir)
    alias = re.sub(r"[^A-Za-z0-9_-]+", "_", args.name.strip())
    meta_file = ref_dir / f"{alias}_index.json"
    if not meta_file.exists():
        die(f"Reference index not found: {meta_file}. Run `index-ref` first.")
    meta = json.loads(meta_file.read_text(encoding="utf-8"))

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Mode A: Page range lookup (works for both text PDFs and scanned PDFs!)
    if args.pages:
        m = re.match(r"^(\d+)(?:-(\d+))?$", args.pages.strip())
        if not m:
            die(f"Invalid --pages format '{args.pages}'. Use e.g. '12' or '12-15'.")
        p1 = int(m.group(1))
        p2 = int(m.group(2)) if m.group(2) else p1
        if p2 < p1 or (p2 - p1 + 1) > args.limit:
            die(f"Page span {p1}-{p2} invalid or exceeds --limit {args.limit}.")

        if meta.get("has_text_layer") and meta.get("text_index_file"):
            raw = Path(meta["text_index_file"]).read_text(encoding="utf-8")
            parts = re.split(r"=== PAGE (\d+) ===\n", raw)
            pdict = {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}
            chunks = [f"=== PAGE {p} ===\n{pdict.get(p, '')}" for p in range(p1, p2 + 1)]
            out_path.write_text("\n\n".join(chunks), encoding="utf-8")
            print(f"Reference pages {p1}-{p2} text written to: {out_path}")
            return

        # Scanned PDF fallback: render requested pages to PNG directory
        if meta.get("file_type") == "pdf":
            try:
                import pymupdf  # type: ignore
            except ImportError:
                die("pymupdf is required to render scanned reference pages.")
            src_pdf = Path(meta["source_path"])
            if not src_pdf.exists():
                die(f"Original scanned PDF not accessible at: {src_pdf}")
            doc = pymupdf.open(str(src_pdf))
            render_dir = out_path if out_path.suffix == "" else out_path.parent / f"{alias}_pages_{p1}_{p2}"
            render_dir.mkdir(parents=True, exist_ok=True)
            rendered = []
            for p in range(max(1, p1), min(len(doc), p2) + 1):
                png = render_dir / f"{alias}_p{p:04d}.png"
                doc[p - 1].get_pixmap(dpi=150).save(str(png))
                rendered.append(str(png))
            doc.close()
            report = {"alias": alias, "mode": "rendered_scanned_pages", "pages": rendered}
            report_file = out_path if out_path.suffix.lower() == ".json" else render_dir / "rendered.json"
            write_json(report_file, report)
            print(f"Rendered {len(rendered)} scanned page(s) -> {report_file}")
            return

        die(f"Reference '{alias}' has no text layer and is not a PDF.")

    # Mode B: Keyword search
    if not args.query:
        die("Provide either --query <keyword> or --pages <p1-p2>.")
    if not meta.get("has_text_layer") or not meta.get("text_index_file"):
        die(
            f"Reference '{alias}' is scanned/image-only with no text layer. "
            f"Use `--pages <p1-p2>` to render specific pages for visual reading."
        )

    raw = Path(meta["text_index_file"]).read_text(encoding="utf-8")
    parts = re.split(r"=== PAGE (\d+) ===\n", raw)
    pdict = {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}
    kw = args.query
    hits = []
    total_matches = 0
    for p, content in sorted(pdict.items()):
        if kw in content:
            for line in content.splitlines():
                if kw in line:
                    total_matches += 1
                    if len(hits) < args.limit:
                        hits.append({"page": p, "snippet": line.strip()[:160]})

    result = {
        "alias": alias,
        "query": kw,
        "total_matches": total_matches,
        "returned_matches": len(hits),
        "limit": args.limit,
        "hits": hits,
    }
    write_json(out_path, result)
    print(f"Search '{kw}' in '{alias}': {total_matches} total hits (saved {len(hits)} to {out_path})")


# ---------------------------------------------------------------------------
# Subcommand: init-project
# ---------------------------------------------------------------------------
def cmd_init_project(args: argparse.Namespace) -> None:
    proj = Path(args.output)
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "chapters").mkdir(exist_ok=True)
    (proj / "verify").mkdir(exist_ok=True)
    (proj / "exams").mkdir(exist_ok=True)
    (proj / "refs").mkdir(exist_ok=True)

    if not TEMPLATE_SRC.exists():
        die(f"Skill template not found at: {TEMPLATE_SRC}")
    shutil.copy2(TEMPLATE_SRC, proj / "template.typ")

    open_right = "true" if args.open_right else "false"
    double_sided = "true" if args.double_sided else "false"
    has_cover = "true" if args.with_cover else "false"

    def typ_str(s: str) -> str:
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

    subtitle_arg = typ_str(args.subtitle) if args.subtitle else "none"
    refs_arg = typ_str(args.refs) if args.refs else "none"

    notes_lines = [
        '[*收录范围*] + "：按原卷/原题顺序逐题给出完整解答与演算过程。"',
    ]
    if args.refs:
        notes_lines.append(f'[*依据教材*] + "：{args.refs}。"')
    else:
        notes_lines.append('[*解答依据*] + "：未指定参考教材，依据学科通用权威体系严谨作答。"')
    if args.open_right:
        notes_lines.append('[*装帧分页*] + "：按双面印刷规范排版，每套试卷/单元均自右手页（奇数页）另起一页。"')
    notes_lines.append('[*体例结构*] + "：每套试卷/单元篇首先以速查表汇总客观题答案，再按原题顺序逐题详解。"')

    main_parts = [
        '#import "template.typ": *',
        f"#show: book-setup.with(",
        f"  book-title: {typ_str(args.title)},",
        f"  has-cover: {has_cover},",
        f"  double-sided: {double_sided},",
        ")",
        "",
    ]

    if args.with_cover:
        main_parts += [
            "#make-cover(",
            f"  kicker: {typ_str(args.kicker)},",
            f"  title: {typ_str(args.title)},",
            f"  subtitle: {subtitle_arg},",
            f"  refs: {refs_arg},",
            f"  double-sided: {double_sided},",
            "  notes: (",
            *[f"    {nl}," for nl in notes_lines],
            "  ),",
            ")",
            "",
        ]

    if args.with_toc:
        main_parts += [
            "#make-toc()",
            "",
        ]

    main_parts += [
        "// Include unit/paper/chapter files below in order:",
        '// #include "chapters/01_unit.typ"',
        "",
    ]

    main_typ = proj / "main.typ"
    main_typ.write_text("\n".join(main_parts), encoding="utf-8")

    summary = {
        "project_dir": str(proj.resolve()),
        "template": str((proj / "template.typ").resolve()),
        "main_typ": str(main_typ.resolve()),
        "options": {
            "title": args.title,
            "subtitle": args.subtitle,
            "refs": args.refs,
            "with_cover": args.with_cover,
            "with_toc": args.with_toc,
            "double_sided": args.double_sided,
            "open_right": args.open_right,
        },
    }
    write_json(proj / "project_config.json", summary)
    print(f"Project initialized at: {proj} (open_right={open_right}, with_toc={args.with_toc})")


# ---------------------------------------------------------------------------
# Subcommand: build-audit
# ---------------------------------------------------------------------------
def cmd_build_audit(args: argparse.Namespace) -> None:
    try:
        import typst  # type: ignore
        import pymupdf  # type: ignore
    except ImportError as exc:
        die(f"Missing required package ({exc}). Install with: pip install typst pymupdf")

    proj = Path(args.project)
    main_typ = proj / "main.typ"
    if not main_typ.exists():
        die(f"main.typ not found in project directory: {proj}")

    out_pdf = proj / args.pdf_name
    preview_dir = proj / "previews"
    preview_dir.mkdir(exist_ok=True)

    # 1. Static check across chapters/*.typ
    chap_files = sorted((proj / "chapters").glob("*.typ"))
    bar_issues = []
    chap_stats = []
    for cf in chap_files:
        txt = cf.read_text(encoding="utf-8")
        for m in re.finditer(r"(?<![a-zA-Z])bar\(", txt):
            line_no = txt[: m.start()].count("\n") + 1
            snippet = txt[max(0, m.start() - 15) : m.end() + 15].replace("\n", " ")
            bar_issues.append({"file": cf.name, "line": line_no, "snippet": snippet})
        chap_stats.append({
            "file": cf.name,
            "chars": len(txt),
            "has_answer_summary": ("answer-summary" in txt) or ("答案汇总" in txt),
        })

    # 2. Compile PDF via Typst
    try:
        typst.compile(str(main_typ), output=str(out_pdf))
    except Exception as exc:
        die(f"Typst compilation failed:\n{exc}")

    # 3. Audit physical PDF structure, bookmarks, odd-page starts, and U+FFFD
    doc = pymupdf.open(str(out_pdf))
    total_pages = len(doc)
    bookmarks = doc.get_toc()
    unit_checks = []
    odd_failures = []
    for level, title, pg in bookmarks:
        if level == 1:
            is_odd = (pg % 2 == 1)
            prev_blank = (pg > 1 and doc[pg - 2].get_text().strip() == "")
            item = {
                "title": title,
                "physical_page": pg,
                "is_odd_right_hand": is_odd,
                "preceded_by_blank_verso": prev_blank,
            }
            unit_checks.append(item)
            if args.require_odd and not is_odd:
                odd_failures.append(item)

    tofu_pages = [i for i, p in enumerate(doc, 1) if "\ufffd" in p.get_text()]

    # Render representative preview pages (cover, TOC, first/middle/last unit openers)
    sample_pages = {1}
    if total_pages >= 3:
        sample_pages.add(3)
    if unit_checks:
        picks = [unit_checks[0], unit_checks[len(unit_checks) // 2], unit_checks[-1]]
        for u in picks:
            p = u["physical_page"]
            sample_pages.add(p)
            if p + 1 <= total_pages:
                sample_pages.add(p + 1)

    rendered_previews = []
    for p in sorted(pg for pg in sample_pages if 1 <= pg <= total_pages):
        png = preview_dir / f"page_{p:03d}.png"
        doc[p - 1].get_pixmap(dpi=150).save(str(png))
        rendered_previews.append(str(png))
    doc.close()

    passed = (len(bar_issues) == 0) and (len(odd_failures) == 0) and (len(tofu_pages) == 0)
    report = {
        "passed": passed,
        "pdf_path": str(out_pdf.resolve()),
        "pdf_bytes": out_pdf.stat().st_size,
        "total_pages": total_pages,
        "chapter_files_checked": len(chap_files),
        "chapter_stats": chap_stats,
        "bar_syntax_issues": bar_issues,
        "require_odd_page_starts": args.require_odd,
        "unit_start_checks": unit_checks,
        "odd_page_failures": odd_failures,
        "replacement_char_pages": tofu_pages,
        "rendered_previews": rendered_previews,
    }
    report_path = Path(args.output)
    write_json(report_path, report)

    print(
        f"Build & audit {'PASSED' if passed else 'FAILED'} -> {out_pdf} "
        f"({total_pages} pages, {len(unit_checks)} units, odd_failures={len(odd_failures)}, "
        f"bar_issues={len(bar_issues)}, tofu={len(tofu_pages)}) | report: {report_path}"
    )
    if not passed:
        sys.exit(1)


# ---------------------------------------------------------------------------
# Subcommand: deliver
# ---------------------------------------------------------------------------
def cmd_deliver(args: argparse.Namespace) -> None:
    proj = Path(args.project)
    src_pdf = proj / args.pdf_name
    if not src_pdf.exists():
        die(f"Compiled PDF not found: {src_pdf}")

    dest_dir = Path(args.dest)
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_pdf = dest_dir / src_pdf.name

    # Copy PDF if destination differs from project directory
    if src_pdf.resolve() != dest_pdf.resolve():
        shutil.copy2(src_pdf, dest_pdf)

    kept_extras = []
    removed = []

    if args.retention == "keep-source":
        if proj.resolve() != dest_dir.resolve():
            src_bundle = dest_dir / f"{src_pdf.stem}_source"
            src_bundle.mkdir(exist_ok=True)
            for fname in ("main.typ", "template.typ"):
                fp = proj / fname
                if fp.exists():
                    shutil.copy2(fp, src_bundle / fname)
            chap_dir = proj / "chapters"
            if chap_dir.exists():
                target_ch = src_bundle / "chapters"
                if target_ch.exists():
                    shutil.rmtree(target_ch)
                shutil.copytree(chap_dir, target_ch)
            kept_extras.append(str(src_bundle))
            # Always remove entire working/temp directory after copying PDF + clean sources
            shutil.rmtree(proj)
            removed.append(str(proj))
        else:
            # Same directory: remove all pure intermediate/temporary files & folders
            keep_names = {dest_pdf.name, "main.typ", "template.typ", "chapters"}
            for item in list(proj.iterdir()):
                if item.name in keep_names:
                    continue
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
                removed.append(str(item))
    elif args.retention == "pdf-only":
        if proj.resolve() != dest_dir.resolve():
            shutil.rmtree(proj)
            removed.append(str(proj))
        else:
            for item in list(proj.iterdir()):
                if item.resolve() == dest_pdf.resolve():
                    continue
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
                removed.append(str(item))
    elif args.retention == "keep-all":
        # Even in keep-all, remove pure scratch/preview caches unless explicitly kept in project
        kept_extras.append(str(proj.resolve()))

    report = {
        "delivered_pdf": str(dest_pdf.resolve()),
        "retention": args.retention,
        "kept_extras": kept_extras,
        "removed": removed,
    }
    if args.output:
        write_json(Path(args.output), report)
    print(f"Delivered PDF -> {dest_pdf} (retention={args.retention}, removed={len(removed)})")


# ---------------------------------------------------------------------------
# Main CLI parser
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CLI helper for exam-solution-maker skill (extract, index/search refs, init, build & audit)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_env = sub.add_parser("check-env", help="Check installed Python & Typst dependencies.")
    p_env.add_argument("--output", required=True, help="Output JSON report path.")
    p_env.set_defaults(func=cmd_check_env)

    p_ext = sub.add_parser("extract", help="Extract text & detect figures/scanned pages from PDF/DOCX/image/TXT.")
    p_ext.add_argument("--input", required=True, help="Input file or image directory.")
    p_ext.add_argument("--output", required=True, help="Output directory for manifest.json and extracted text.")
    p_ext.add_argument("--split-pattern", default=None, help="Optional regex to split multi-unit PDF into separate unit text files.")
    p_ext.add_argument("--render-flagged", type=str2bool, default=True, help="Render scanned/figure PDF pages to PNG (default true).")
    p_ext.set_defaults(func=cmd_extract)

    p_idx = sub.add_parser("index-ref", help="Index an optional reference textbook (PDF/DOCX/TXT).")
    p_idx.add_argument("--input", required=True, help="Reference textbook path.")
    p_idx.add_argument("--name", required=True, help="Short alias for this textbook (e.g. primary, supp).")
    p_idx.add_argument("--output", required=True, help="Directory to store reference index files.")
    p_idx.set_defaults(func=cmd_index_ref)

    p_srch = sub.add_parser("search-ref", help="Search indexed reference by keyword or fetch/render page range.")
    p_srch.add_argument("--ref-dir", required=True, help="Directory containing <name>_index.json.")
    p_srch.add_argument("--name", required=True, help="Reference alias used during index-ref.")
    p_srch.add_argument("--query", default=None, help="Keyword to search (requires text layer).")
    p_srch.add_argument("--pages", default=None, help="Page number or range (e.g. '12' or '12-15').")
    p_srch.add_argument("--limit", type=int, required=True, help="Maximum matches or pages to return (required).")
    p_srch.add_argument("--output", required=True, help="Output file path (.json or .txt).")
    p_srch.set_defaults(func=cmd_search_ref)

    p_init = sub.add_parser("init-project", help="Scaffold a Typst solution manual project with template.typ and main.typ.")
    p_init.add_argument("--output", required=True, help="Project output directory.")
    p_init.add_argument("--title", required=True, help="Main title of the solution manual.")
    p_init.add_argument("--subtitle", default="", help="Optional subtitle.")
    p_init.add_argument("--kicker", default="学习辅导 · 试题与习题精解", help="Top kicker text on cover.")
    p_init.add_argument("--refs", default="", help="Optional reference textbooks line for cover.")
    p_init.add_argument("--with-cover", type=str2bool, default=True, help="Include cover page (default true).")
    p_init.add_argument("--with-toc", type=str2bool, default=True, help="Include Table of Contents (default true).")
    p_init.add_argument("--double-sided", type=str2bool, default=True, help="Double-sided book margins & headers (default true).")
    p_init.add_argument("--open-right", type=str2bool, default=True, help="Start each unit on odd right-hand page (default true).")
    p_init.set_defaults(func=cmd_init_project)

    p_bld = sub.add_parser("build-audit", help="Compile Typst project to PDF, audit odd-page parity, and render previews.")
    p_bld.add_argument("--project", required=True, help="Project directory containing main.typ.")
    p_bld.add_argument("--pdf-name", required=True, help="Output PDF filename (e.g. solutions.pdf).")
    p_bld.add_argument("--require-odd", type=str2bool, default=True, help="Assert all level-1 units start on odd pages (default true).")
    p_bld.add_argument("--output", required=True, help="Output JSON audit report path.")
    p_bld.set_defaults(func=cmd_build_audit)

    p_del = sub.add_parser("deliver", help="Copy final PDF to confirmed destination and clean up non-PDF files per retention choice.")
    p_del.add_argument("--project", required=True, help="Working project directory containing the compiled PDF.")
    p_del.add_argument("--pdf-name", required=True, help="Compiled PDF filename inside --project.")
    p_del.add_argument("--dest", required=True, help="User-confirmed destination directory (e.g., same folder as source file or Desktop).")
    p_del.add_argument(
        "--retention",
        choices=("keep-source", "pdf-only", "keep-all"),
        default="keep-source",
        help="Default 'keep-source' keeps the lightweight editable Typst sources alongside the PDF while deleting all intermediate temp files; 'pdf-only' keeps only the PDF.",
    )
    p_del.add_argument("--output", default=None, help="Optional JSON delivery report path.")
    p_del.set_defaults(func=cmd_deliver)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
