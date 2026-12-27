#!/usr/bin/env python3
"""
CLI utility for the `exam-workbook-maker` skill.

Supports scanning & rendering exercise pages (using PDF TOC section boundaries
so black-banner exercise headers missed by OCR are never skipped), scaffolding
minimalist double-sided Typst workbook projects, compiling & auditing odd-page
chapter starts + body-only page numbering, and delivering final PDF + lightweight
Typst sources while automatically cleaning up all intermediate/temporary files.
"""

import argparse
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_SRC = SKILL_ROOT / "resources" / "workbook_template.typ"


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
        "typst": "Typst PDF compiler (required)",
        "pymupdf": "PDF extraction, page rendering, and parity auditing (required)",
        "docx": "Word (.docx) reader (python-docx, required for DOCX input)",
    }
    status = {m: {"installed": importlib.util.find_spec(m) is not None, "purpose": d} for m, d in pkgs.items()}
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
    print(f"Environment check written to: {out_path} (ready={report['ready_for_pdf_build']})")
    if missing_core:
        print(f"Missing core packages: {', '.join(missing_core)} (install: pip install {' '.join(missing_core)})")


# ---------------------------------------------------------------------------
# Subcommand: scan-extract
# ---------------------------------------------------------------------------
def cmd_scan_extract(args: argparse.Namespace) -> None:
    inp = Path(args.input)
    out_dir = Path(args.output)
    if not inp.exists():
        die(f"Input path not found: {inp}")
    out_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "input": str(inp.resolve()),
        "input_type": None,
        "total_pages_or_files": 0,
        "chapters": [],
        "rendered_pages": [],
        "text_files": [],
        "warnings": [],
    }

    if inp.is_dir():
        files = sorted(p for p in inp.iterdir() if p.is_file())
        imgs = [p for p in files if p.suffix.lower() in IMAGE_EXTS]
        manifest["input_type"] = "directory"
        manifest["total_pages_or_files"] = len(files)
        manifest["image_files"] = [str(p.resolve()) for p in imgs]
        write_json(out_dir / "manifest.json", manifest)
        print(f"Directory manifest written to: {out_dir / 'manifest.json'} ({len(imgs)} images)")
        return

    ext = inp.suffix.lower()
    if ext in IMAGE_EXTS:
        manifest["input_type"] = "image"
        manifest["total_pages_or_files"] = 1
        manifest["image_files"] = [str(inp.resolve())]
        write_json(out_dir / "manifest.json", manifest)
        print(f"Image manifest written to: {out_dir / 'manifest.json'}")
        return

    if ext in {".txt", ".md"}:
        dest = out_dir / "extracted_all.txt"
        dest.write_text(inp.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")
        manifest["input_type"] = "text"
        manifest["total_pages_or_files"] = 1
        manifest["text_files"] = [str(dest)]
        write_json(out_dir / "manifest.json", manifest)
        print(f"Text extracted to: {dest}")
        return

    if ext == ".docx":
        try:
            import docx  # type: ignore
        except ImportError:
            die("python-docx is required for .docx inputs. Install with: pip install python-docx")
        doc = docx.Document(str(inp))
        lines = [p.text for p in doc.paragraphs if p.text.strip()]
        for ti, tbl in enumerate(doc.tables, 1):
            lines.append(f"\n[Table {ti}]")
            for row in tbl.rows:
                lines.append(" | ".join(c.text.strip().replace("\n", " ") for c in row.cells))
        dest = out_dir / "extracted_all.txt"
        dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
        manifest["input_type"] = "docx"
        manifest["total_pages_or_files"] = 1
        manifest["text_files"] = [str(dest)]
        write_json(out_dir / "manifest.json", manifest)
        print(f"DOCX extracted to: {dest}")
        return

    if ext == ".pdf":
        try:
            import pymupdf  # type: ignore
        except ImportError:
            die("pymupdf is required for PDF extraction. Install with: pip install pymupdf")
        doc = pymupdf.open(str(inp))
        total = len(doc)
        toc = doc.get_toc()
        manifest["input_type"] = "pdf"
        manifest["total_pages_or_files"] = total
        manifest["toc_count"] = len(toc)

        # Build chapter ranges from level-1 TOC entries if present
        l1 = [(title.strip(), pg) for lv, title, pg in toc if lv == 1]
        img_dir = out_dir / "pages"
        txt_dir = out_dir / "text"
        img_dir.mkdir(exist_ok=True)
        txt_dir.mkdir(exist_ok=True)

        pages_to_render = set()

        if l1 and args.render_all_sections:
            for idx, (ctitle, spg) in enumerate(l1):
                epg = (l1[idx + 1][1] - 1) if idx + 1 < len(l1) else total
                if epg < spg:
                    epg = spg
                # Filter non-chapter front/back matter only for reporting; still keep in manifest
                sec_starts = [(t.strip(), pg) for lv, t, pg in toc if lv == 2 and spg <= pg <= epg]
                cand = set()
                # Every section's last 3 pages before next section starts (catches black-banner 习题 X.Y!)
                for si, (_, s_pg) in enumerate(sec_starts):
                    nxt = sec_starts[si + 1][1] if si + 1 < len(sec_starts) else epg
                    for p in range(max(s_pg, nxt - 2), min(epg, nxt) + 1):
                        cand.add(p)
                # Always include last 5 pages of chapter (catches multi-page 总练习题)
                if sec_starts:
                    for p in range(max(spg, epg - 5), epg + 1):
                        cand.add(p)
                # Also text-cue hits inside chapter
                ch_chunks = []
                for p in range(spg, epg + 1):
                    t = doc[p - 1].get_text() or ""
                    ch_chunks.append(f"=== PDF PAGE {p} ===\n{t}")
                    if re.search(r"习\s*题|总练习题|练习题", t):
                        cand.add(p)
                        if p + 1 <= epg:
                            cand.add(p + 1)

                safe = re.sub(r'[\\/:*?"<>|\s]+', "_", ctitle)[:36] or f"unit_{idx+1:02d}"
                tf = txt_dir / f"{idx+1:02d}_{safe}.txt"
                tf.write_text("\n\n".join(ch_chunks) + "\n", encoding="utf-8")
                manifest["text_files"].append(str(tf))
                pages_to_render.update(cand)
                manifest["chapters"].append({
                    "index": idx + 1,
                    "title": ctitle,
                    "page_range": [spg, epg],
                    "sections": sec_starts,
                    "candidate_exercise_pages": sorted(cand),
                    "text_file": str(tf),
                })
        else:
            # Flat PDF without bookmarks (e.g. exam paper or problem sheet): dump all text & render all/flagged pages
            chunks = []
            for p in range(1, total + 1):
                t = doc[p - 1].get_text() or ""
                chunks.append(f"=== PDF PAGE {p} ===\n{t}")
                if args.render_all_sections or total <= 30 or re.search(r"习\s*题|练习|第.+题", t) or len(t.strip()) < 40:
                    pages_to_render.add(p)
            all_tf = txt_dir / "extracted_all.txt"
            all_tf.write_text("\n\n".join(chunks) + "\n", encoding="utf-8")
            manifest["text_files"].append(str(all_tf))

        for p in sorted(pages_to_render):
            png = img_dir / f"p{p:03d}.png"
            if not png.exists():
                doc[p - 1].get_pixmap(dpi=args.dpi).save(str(png))
            manifest["rendered_pages"].append(str(png))

        doc.close()
        write_json(out_dir / "manifest.json", manifest)
        print(
            f"Scanned PDF ({total} pages, {len(manifest['chapters'])} TOC chapters) -> "
            f"{out_dir / 'manifest.json'} | rendered {len(manifest['rendered_pages'])} candidate pages at {args.dpi} DPI"
        )
        return

    die(f"Unsupported file extension: {ext}")


# ---------------------------------------------------------------------------
# Subcommand: init-project
# ---------------------------------------------------------------------------
def cmd_init_project(args: argparse.Namespace) -> None:
    proj = Path(args.output)
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "chapters").mkdir(exist_ok=True)
    (proj / "figures").mkdir(exist_ok=True)

    if not TEMPLATE_SRC.exists():
        die(f"Workbook template not found at: {TEMPLATE_SRC}")
    shutil.copy2(TEMPLATE_SRC, proj / "workbook_template.typ")

    def typ_str(s: str) -> str:
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

    double_sided = "true" if args.double_sided else "false"
    has_cover = "true" if args.with_cover else "false"
    open_right = "true" if args.open_right else "false"
    edition_arg = typ_str(args.edition) if args.edition else "none"
    subtitle_arg = typ_str(args.subtitle) if args.subtitle else "none"

    parts = [
        '#import "workbook_template.typ": *',
        "#show: workbook-setup.with(",
        f"  book-title: {typ_str(args.title + ' · ' + (args.subtitle or '做题本'))},",
        f"  has-cover: {has_cover},",
        f"  double-sided: {double_sided},",
        ")",
        "",
    ]
    if args.with_cover:
        parts += [
            "#make-clean-cover(",
            f"  kicker: {typ_str(args.kicker)},",
            f"  title: {typ_str(args.title)},",
            f"  subtitle: {subtitle_arg},",
            f"  edition: {edition_arg},",
            f"  double-sided: {double_sided},",
            ")",
            "",
        ]
    if args.with_toc:
        parts += [
            f"#make-hep-toc(depth: {args.toc_depth})",
            "",
        ]
    if args.body_page_one:
        parts += [
            f"#start-body(open-right: {open_right})",
        ]
    parts += [
        "// Include chapter files in order below:",
        '// #include "chapters/ch01.typ"',
        "",
    ]

    main_typ = proj / args.main_name
    main_typ.write_text("\n".join(parts), encoding="utf-8")
    print(f"Workbook project initialized at: {proj} (main={args.main_name}, open_right={open_right}, body_page_one={args.body_page_one})")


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
    main_typ = proj / args.main
    if not main_typ.exists():
        die(f"Main Typst file not found: {main_typ}")

    out_pdf = proj / args.pdf_name
    preview_dir = proj / "previews"
    preview_dir.mkdir(exist_ok=True)

    # 1. Static syntax checks across all .typ files in chapters* directories
    ch_files = sorted(proj.glob("chapters*/ch*.typ")) + sorted(proj.glob("chapters/*.typ"))
    seen = set()
    unique_ch = []
    for f in ch_files:
        if f.resolve() not in seen:
            seen.add(f.resolve())
            unique_ch.append(f)

    syntax_issues = []
    chap_stats = []
    for cf in unique_ch:
        txt = cf.read_text(encoding="utf-8")
        for pat, label in (
            (r"(?<![a-zA-Z])bar\(", "bar(...) renders |x| instead of overline"),
            (r"\bvarphi\b", "varphi is invalid in Typst (use phi)"),
            (r"image\.decode\(", "image.decode removed in Typst 0.13+ (use external SVG + #image)"),
        ):
            for m in re.finditer(pat, txt):
                ln = txt[: m.start()].count("\n") + 1
                syntax_issues.append({"file": cf.name, "line": ln, "issue": label})
        prob_cnt = len(re.findall(r"#prob(?:-list)?\(", txt))
        chap_stats.append({"file": cf.name, "chars": len(txt), "problems": prob_cnt})

    # 2. Compile PDF
    try:
        typst.compile(str(main_typ), output=str(out_pdf))
    except Exception as exc:
        die(f"Typst compilation failed:\n{exc}")

    # 3. Audit physical odd-page starts, bookmarks, tofu, and body page 1
    doc = pymupdf.open(str(out_pdf))
    total_pages = len(doc)
    bookmarks = doc.get_toc()
    ch_checks = []
    odd_failures = []
    for lv, title, pg in bookmarks:
        if lv == 1:
            is_odd = (pg % 2 == 1)
            prev_blank = (pg > 1 and doc[pg - 2].get_text().strip() == "")
            item = {
                "title": title,
                "physical_page": pg,
                "is_odd_right_hand": is_odd,
                "preceded_by_blank_verso": prev_blank,
            }
            ch_checks.append(item)
            if args.require_odd and not is_odd:
                odd_failures.append(item)

    tofu_pages = [i for i, p in enumerate(doc, 1) if "\ufffd" in p.get_text()]

    first_ch_footer = None
    if ch_checks:
        fp = ch_checks[0]["physical_page"]
        flines = doc[fp - 1].get_text().strip().splitlines()
        first_ch_footer = flines[-1].strip() if flines else ""

    # Render representative preview PNGs
    picks = {1}
    if total_pages >= 3:
        picks.add(3)
    if total_pages >= 4:
        picks.add(4)
    if ch_checks:
        picks.add(ch_checks[0]["physical_page"])
        picks.add(ch_checks[len(ch_checks) // 2]["physical_page"])
        picks.add(ch_checks[-1]["physical_page"])

    rendered_previews = []
    for p in sorted(pg for pg in picks if 1 <= pg <= total_pages):
        png = preview_dir / f"page_{p:03d}.png"
        doc[p - 1].get_pixmap(dpi=150).save(str(png))
        rendered_previews.append(str(png))
    doc.close()

    passed = (len(syntax_issues) == 0) and (len(odd_failures) == 0) and (len(tofu_pages) == 0)
    report = {
        "passed": passed,
        "pdf_path": str(out_pdf.resolve()),
        "pdf_bytes": out_pdf.stat().st_size,
        "total_pages": total_pages,
        "chapters_checked": len(ch_checks),
        "first_chapter_footer": first_ch_footer,
        "chapter_stats": chap_stats,
        "syntax_issues": syntax_issues,
        "chapter_start_checks": ch_checks,
        "odd_page_failures": odd_failures,
        "replacement_char_pages": tofu_pages,
        "rendered_previews": rendered_previews,
    }
    write_json(Path(args.output), report)
    print(
        f"Build & audit {'PASSED' if passed else 'FAILED'} -> {out_pdf} "
        f"({total_pages} pages, {len(ch_checks)} chapters, first_footer={first_ch_footer!r}, "
        f"odd_failures={len(odd_failures)}, syntax_issues={len(syntax_issues)}, tofu={len(tofu_pages)})"
    )
    if not passed:
        sys.exit(1)


# ---------------------------------------------------------------------------
# Subcommand: deliver
# ---------------------------------------------------------------------------
def cmd_deliver(args: argparse.Namespace) -> None:
    proj = Path(args.project)
    dest_dir = Path(args.dest)
    dest_dir.mkdir(parents=True, exist_ok=True)

    pdf_names = [x.strip() for x in args.pdf_names.split(",") if x.strip()]
    delivered_pdfs = []
    for name in pdf_names:
        src_pdf = proj / name
        if not src_pdf.exists():
            die(f"Compiled PDF not found: {src_pdf}")
        dest_pdf = dest_dir / src_pdf.name
        if src_pdf.resolve() != dest_pdf.resolve():
            shutil.copy2(src_pdf, dest_pdf)
        delivered_pdfs.append(str(dest_pdf.resolve()))

    kept_extras = []
    removed = []

    if args.retention == "keep-source":
        src_bundle = dest_dir / (args.source_folder_name or f"{Path(pdf_names[0]).stem}_Typst源码")
        if proj.resolve() != dest_dir.resolve():
            src_bundle.mkdir(exist_ok=True)
            for fp in proj.glob("*.typ"):
                shutil.copy2(fp, src_bundle / fp.name)
            for dname in ("chapters", "chapters_v1", "chapters_v2", "figures"):
                dp = proj / dname
                if dp.exists() and dp.is_dir():
                    target = src_bundle / dname
                    if target.exists():
                        shutil.rmtree(target)
                    shutil.copytree(dp, target)
            kept_extras.append(str(src_bundle.resolve()))
            shutil.rmtree(proj)
            removed.append(str(proj))
        else:
            keep = set(pdf_names) | {"chapters", "chapters_v1", "chapters_v2", "figures"}
            for item in list(proj.iterdir()):
                if item.name in keep or item.suffix == ".typ":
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
            keep = set(pdf_names)
            for item in list(proj.iterdir()):
                if item.name in keep:
                    continue
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
                removed.append(str(item))

    report = {
        "delivered_pdfs": delivered_pdfs,
        "retention": args.retention,
        "kept_extras": kept_extras,
        "removed": removed,
    }
    if args.output:
        write_json(Path(args.output), report)
    print(f"Delivered {len(delivered_pdfs)} PDF(s) -> {dest_dir} (retention={args.retention}, cleaned={len(removed)})")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="CLI utility for exam-workbook-maker (scan-extract, init, build-audit, deliver)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_env = sub.add_parser("check-env", help="Check installed Python & Typst dependencies.")
    p_env.add_argument("--output", required=True, help="Output JSON report path.")
    p_env.set_defaults(func=cmd_check_env)

    p_sc = sub.add_parser("scan-extract", help="Extract text & render section-end exercise pages to PNGs.")
    p_sc.add_argument("--input", required=True, help="Input PDF, DOCX, image, or directory.")
    p_sc.add_argument("--output", required=True, help="Output directory for manifest.json, text, and PNGs.")
    p_sc.add_argument("--dpi", type=int, default=165, help="Render DPI for scanned/exercise pages (default 165).")
    p_sc.add_argument("--render-all-sections", type=str2bool, default=True, help="Render all TOC section-end pages (default true).")
    p_sc.set_defaults(func=cmd_scan_extract)

    p_init = sub.add_parser("init-project", help="Scaffold a minimalist Typst workbook project.")
    p_init.add_argument("--output", required=True, help="Project directory.")
    p_init.add_argument("--title", required=True, help="Main cover title.")
    p_init.add_argument("--subtitle", default="课后习题与总练习题做题本", help="Cover subtitle.")
    p_init.add_argument("--kicker", default="经典教材配套练习 · 极简做题本", help="Top kicker text.")
    p_init.add_argument("--edition", default="", help="Optional edition line on cover (e.g. 华师第五版).")
    p_init.add_argument("--main-name", default="main.typ", help="Main Typst filename (default main.typ).")
    p_init.add_argument("--with-cover", type=str2bool, default=True)
    p_init.add_argument("--with-toc", type=str2bool, default=True)
    p_init.add_argument("--toc-depth", type=int, default=2, choices=(1, 2))
    p_init.add_argument("--double-sided", type=str2bool, default=True)
    p_init.add_argument("--open-right", type=str2bool, default=True)
    p_init.add_argument("--body-page-one", type=str2bool, default=True)
    p_init.set_defaults(func=cmd_init_project)

    p_bld = sub.add_parser("build-audit", help="Compile workbook PDF, audit odd-page parity & body page 1, render previews.")
    p_bld.add_argument("--project", required=True, help="Project directory.")
    p_bld.add_argument("--main", default="main.typ", help="Main Typst filename inside --project.")
    p_bld.add_argument("--pdf-name", required=True, help="Output PDF filename.")
    p_bld.add_argument("--require-odd", type=str2bool, default=True)
    p_bld.add_argument("--output", required=True, help="Output JSON audit report path.")
    p_bld.set_defaults(func=cmd_build_audit)

    p_del = sub.add_parser("deliver", help="Copy final PDF(s) & optional lightweight Typst sources to destination and delete all temp files.")
    p_del.add_argument("--project", required=True, help="Working project directory.")
    p_del.add_argument("--pdf-names", required=True, help="Comma-separated compiled PDF filename(s) inside --project.")
    p_del.add_argument("--dest", required=True, help="Confirmed destination directory (source folder or Desktop).")
    p_del.add_argument("--retention", choices=("keep-source", "pdf-only"), default="keep-source")
    p_del.add_argument("--source-folder-name", default="", help="Optional custom name for the retained Typst source folder.")
    p_del.add_argument("--output", default=None, help="Optional JSON delivery report path.")
    p_del.set_defaults(func=cmd_deliver)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
