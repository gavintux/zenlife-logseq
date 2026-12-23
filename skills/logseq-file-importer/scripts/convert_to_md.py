#!/usr/bin/env python3
"""
Universal document-to-Markdown converter for Logseq File Importer.

Supports:
- Documents: .pdf, .docx, .doc, .odt, .rtf
- Spreadsheets: .xlsx, .xls, .ods, .csv, .tsv
- Presentations: .pptx, .ppt, .odp
- Web / Text: .html, .htm, .md, .markdown, .txt

Design goals:
- Portable across macOS / Linux / Windows.
- Zero destructive modifications to source files.
- Faithful text preservation (no AI rewriting); deterministic formatting cleanup only.
- Optional `--logseq` flag converts standard Markdown into clean Tab-indented Logseq
  outliner blocks (`- ` / `\t- `) while preserving tables, code fences, and headings.
- Graceful fallback chain: native markitdown -> LibreOffice headless + XML/HTML -> pandoc / textutil.
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Optional
import xml.etree.ElementTree as ET


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".doc",
    ".odt",
    ".rtf",
    ".xlsx",
    ".xls",
    ".ods",
    ".csv",
    ".tsv",
    ".pptx",
    ".ppt",
    ".odp",
    ".html",
    ".htm",
    ".md",
    ".markdown",
    ".txt",
}


def find_soffice() -> Optional[str]:
    """Locate LibreOffice soffice binary across platforms."""
    for name in ("soffice", "libreoffice"):
        found = shutil.which(name)
        if found:
            return found
    mac_candidates = [
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        os.path.expanduser("~/Applications/LibreOffice.app/Contents/MacOS/soffice"),
    ]
    for path in mac_candidates:
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def find_markitdown_bin(graph_root: Optional[Path] = None) -> Optional[str]:
    """Locate markitdown CLI in PATH or graph .venv."""
    candidates = []
    if graph_root:
        candidates.append(graph_root / ".venv" / "bin" / "markitdown")
        candidates.append(graph_root / ".venv" / "Scripts" / "markitdown.exe")
    script_parents = Path(__file__).resolve().parents
    for parent in script_parents[:5]:
        candidates.append(parent / ".venv" / "bin" / "markitdown")
        candidates.append(parent / ".venv" / "Scripts" / "markitdown.exe")
    for c in candidates:
        if c.is_file() and os.access(c, os.X_OK):
            return str(c)
    return shutil.which("markitdown")


def read_text_with_fallback(path: Path) -> str:
    """Read plain text / CSV with Traditional Chinese encoding fallbacks."""
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp950", "big5", "gb18030", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def clean_markdown(text: str) -> str:
    """Deterministic formatting cleanup without altering factual content."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\x0c", "\n\n")
    text = re.sub(
        r"!\[([^\]]*)\]\(data:image/[^;]+;base64,[A-Za-z0-9+/=\s]+\)",
        lambda m: f"*[圖片：{m.group(1) or '內嵌圖片略'}]*",
        text,
    )
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


def markdown_to_logseq_outliner(md_text: str) -> str:
    """Convert standard document Markdown into clean Tab-indented Logseq Outliner blocks.

    - Headings (`#`..`######`) establish block nesting levels (`- # ...`, `\t- ## ...`).
    - Lists become child blocks under the active heading level.
    - Markdown tables and fenced code blocks stay intact as single multiline blocks.
    - Preserves all factual content faithfully without summarizing or rewriting.
    """
    lines = md_text.splitlines()
    out: list[str] = []
    heading_stack: list[int] = []  # heading levels currently open
    i = 0
    n = len(lines)

    def content_depth() -> int:
        return len(heading_stack)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block: keep together inside one block
        if stripped.startswith("```"):
            depth = content_depth()
            indent = "\t" * depth
            fence_lines = [stripped]
            i += 1
            while i < n:
                fence_lines.append(lines[i])
                if lines[i].strip().startswith("```"):
                    i += 1
                    break
                i += 1
            out.append(f"{indent}- {fence_lines[0]}")
            for fl in fence_lines[1:]:
                out.append(f"{indent}  {fl}")
            continue

        # Heading line
        hm = re.match(r"^(#{1,6})\s+(.+)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            while heading_stack and heading_stack[-1] >= lvl:
                heading_stack.pop()
            depth = len(heading_stack)
            indent = "\t" * depth
            out.append(f"{indent}- {stripped}")
            heading_stack.append(lvl)
            i += 1
            continue

        # Markdown table block: keep contiguous pipe lines together in one block
        if stripped.startswith("|") and i + 1 < n and re.match(r"^\|[\s:\-|]+\|$", lines[i + 1].strip()):
            depth = content_depth()
            indent = "\t" * depth
            table_lines = [stripped]
            i += 1
            while i < n and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            out.append(f"{indent}- {table_lines[0]}")
            for tl in table_lines[1:]:
                out.append(f"{indent}  {tl}")
            continue

        # Bullet list item
        bm = re.match(r"^(\s*)[-*+]\s+(.+)$", line)
        if bm:
            raw_spaces = len(bm.group(1).expandtabs(2))
            extra_depth = raw_spaces // 2
            depth = content_depth() + extra_depth
            indent = "\t" * depth
            text = bm.group(2).strip()
            text = re.sub(r"^\[\s*\]\s+", "TODO ", text)
            text = re.sub(r"^\[[xX]\]\s+", "DONE ", text)
            out.append(f"{indent}- {text}")
            i += 1
            continue

        # Horizontal rule -> skip in outliner (Logseq blocks already provide structure)
        if re.match(r"^([-*_])\1{2,}$", stripped):
            i += 1
            continue

        # Regular paragraph / blockquote / numbered item
        depth = content_depth()
        indent = "\t" * depth
        out.append(f"{indent}- {stripped}")
        i += 1

    return "\n".join(out) + "\n"


def run_markitdown(src: Path, markitdown_bin: Optional[str]) -> Optional[str]:
    if not markitdown_bin:
        return None
    try:
        proc = subprocess.run(
            [markitdown_bin, str(src)],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout
    except (subprocess.SubprocessError, OSError):
        pass
    return None


def libreoffice_convert(src: Path, target_ext: str, out_dir: Path, soffice: str) -> Optional[Path]:
    profile_dir = out_dir / "lo_profile"
    profile_dir.mkdir(parents=True, exist_ok=True)
    profile_uri = profile_dir.resolve().as_uri()
    cmd = [
        soffice,
        f"-env:UserInstallation={profile_uri}",
        "--headless",
        "--norestore",
        "--convert-to",
        target_ext,
        "--outdir",
        str(out_dir),
        str(src),
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if proc.returncode != 0:
            return None
    except (subprocess.SubprocessError, OSError):
        return None

    expected = out_dir / f"{src.stem}.{target_ext}"
    if expected.is_file():
        return expected
    matches = sorted(out_dir.glob(f"*.{target_ext}"))
    return matches[0] if matches else None


def html_to_markdown(html_text: str) -> str:
    try:
        from bs4 import BeautifulSoup
        from markdownify import markdownify as md_convert

        soup = BeautifulSoup(html_text, "html.parser")
        for tag in soup(["script", "style", "meta", "link"]):
            tag.decompose()
        for img in soup.find_all("img"):
            src = img.get("src", "")
            if src.startswith("data:image/"):
                alt = img.get("alt", "").strip()
                img.replace_with(f" [圖片：{alt or '內嵌圖片略'}] ")
        table_placeholders: dict[str, str] = {}
        for idx, tbl in enumerate(soup.find_all("table")):
            rows: list[list[str]] = []
            for tr in tbl.find_all("tr"):
                cells = [c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])]
                if any(cells):
                    rows.append(cells)
            if rows:
                token = f"LFI_TABLE_PLACEHOLDER_{idx}_TOKEN"
                table_placeholders[token] = "\n\n" + render_md_table(rows) + "\n\n"
                tbl.replace_with(soup.new_string(f"\n\n{token}\n\n"))
        converted = md_convert(str(soup), heading_style="ATX", bullets="-")
        for token, md_tbl in table_placeholders.items():
            converted = converted.replace(token, md_tbl)
            converted = converted.replace(token.replace("_", "\\_"), md_tbl)
        return clean_markdown(converted)
    except ImportError:
        cleaned = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html_text, flags=re.S | re.I)
        cleaned = re.sub(r"<br\s*/?>", "\n", cleaned, flags=re.I)
        cleaned = re.sub(r"</(p|div|tr|li|h[1-6])>", "\n", cleaned, flags=re.I)
        cleaned = re.sub(r"<[^>]+>", "", cleaned)
        return clean_markdown(html.unescape(cleaned))


def render_md_table(rows: list[list[str]]) -> str:
    if not rows:
        return ""
    max_cols = max(len(r) for r in rows)
    if max_cols == 0:
        return ""
    norm = [
        [cell.replace("\n", " ").replace("|", "\\|").strip() for cell in r]
        + [""] * (max_cols - len(r))
        for r in rows
    ]
    header = norm[0]
    sep = ["---"] * max_cols
    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join(sep) + " |",
    ]
    for row in norm[1:]:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def convert_csv_tsv(src: Path, delimiter: str = ",") -> str:
    text = read_text_with_fallback(src)
    reader = csv.reader(io.StringIO(text), delimiter=delimiter)
    rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        return ""
    return clean_markdown(f"# {src.stem}\n\n{render_md_table(rows)}")


def extract_pptx_xml(pptx_path: Path) -> str:
    ns_a = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    ns_p = "{http://schemas.openxmlformats.org/presentationml/2006/main}"

    def slide_num(name: str) -> int:
        m = re.search(r"slide(\d+)\.xml$", name)
        return int(m.group(1)) if m else 0

    output_parts = [f"# {pptx_path.stem}"]
    with zipfile.ZipFile(pptx_path, "r") as zf:
        slide_files = sorted(
            [n for n in zf.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)],
            key=slide_num,
        )
        for idx, sfile in enumerate(slide_files, start=1):
            root = ET.fromstring(zf.read(sfile))
            slide_title = ""
            body_lines: list[str] = []
            tables_md: list[str] = []

            for sp in root.findall(f".//{ns_p}sp"):
                ph = sp.find(f".//{ns_p}ph")
                ph_type = ph.attrib.get("type", "") if ph is not None else ""
                paragraphs = []
                for p in sp.findall(f".//{ns_a}p"):
                    p_text = "".join(t.text or "" for t in p.findall(f".//{ns_a}t")).strip()
                    if p_text:
                        ppr = p.find(f"{ns_a}pPr")
                        lvl = int(ppr.attrib.get("lvl", "0")) if ppr is not None else 0
                        paragraphs.append((lvl, p_text))
                if not paragraphs:
                    continue
                if ph_type in ("title", "ctrTitle") and not slide_title:
                    slide_title = " ".join(text for _, text in paragraphs)
                else:
                    for lvl, p_text in paragraphs:
                        indent = "  " * lvl
                        body_lines.append(f"{indent}- {p_text}")

            for tbl in root.findall(f".//{ns_a}tbl"):
                t_rows: list[list[str]] = []
                for tr in tbl.findall(f".//{ns_a}tr"):
                    row_cells: list[str] = []
                    for tc in tr.findall(f".//{ns_a}tc"):
                        cell_text = " ".join(
                            "".join(t.text or "" for t in p.findall(f".//{ns_a}t")).strip()
                            for p in tc.findall(f".//{ns_a}p")
                        ).strip()
                        row_cells.append(cell_text)
                    if any(row_cells):
                        t_rows.append(row_cells)
                if t_rows:
                    tables_md.append(render_md_table(t_rows))

            notes_file = f"ppt/notesSlides/notesSlide{idx}.xml"
            notes_lines: list[str] = []
            if notes_file in zf.namelist():
                nroot = ET.fromstring(zf.read(notes_file))
                for sp in nroot.findall(f".//{ns_p}sp"):
                    ph = sp.find(f".//{ns_p}ph")
                    ph_type = ph.attrib.get("type", "") if ph is not None else ""
                    if ph_type == "body":
                        for p in sp.findall(f".//{ns_a}p"):
                            ntext = "".join(t.text or "" for t in p.findall(f".//{ns_a}t")).strip()
                            if ntext:
                                notes_lines.append(ntext)

            heading = f"## Slide {idx}" + (f"：{slide_title}" if slide_title else "")
            section = [heading]
            if body_lines:
                section.append("\n".join(body_lines))
            if tables_md:
                section.extend(tables_md)
            if notes_lines:
                section.append("> **講者備註**：" + " ".join(notes_lines))
            output_parts.append("\n\n".join(section))

    return clean_markdown("\n\n".join(output_parts))


def extract_docx_xml(docx_path: Path) -> str:
    ns_w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    parts: list[str] = []
    with zipfile.ZipFile(docx_path, "r") as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
        body = root.find(f"{ns_w}body")
        if body is None:
            return ""
        for child in body:
            if child.tag == f"{ns_w}p":
                text = "".join(t.text or "" for t in child.findall(f".//{ns_w}t")).strip()
                if not text:
                    continue
                pstyle = child.find(f".//{ns_w}pStyle")
                val = pstyle.attrib.get(f"{ns_w}val", "") if pstyle is not None else ""
                m = re.match(r"Heading(\d)", val, flags=re.I)
                if m:
                    level = min(int(m.group(1)), 6)
                    parts.append(f"{'#' * level} {text}")
                else:
                    parts.append(text)
            elif child.tag == f"{ns_w}tbl":
                rows: list[list[str]] = []
                for tr in child.findall(f"{ns_w}tr"):
                    row = []
                    for tc in tr.findall(f"{ns_w}tc"):
                        cell = " ".join(
                            "".join(t.text or "" for t in p.findall(f".//{ns_w}t")).strip()
                            for p in tc.findall(f"{ns_w}p")
                        ).strip()
                        row.append(cell)
                    if any(row):
                        rows.append(row)
                if rows:
                    parts.append(render_md_table(rows))
    return clean_markdown("\n\n".join(parts))


def extract_spreadsheet_html(html_text: str, stem: str) -> str:
    try:
        from bs4 import BeautifulSoup
    except ImportError:
        return html_to_markdown(html_text)

    soup = BeautifulSoup(html_text, "html.parser")
    tables = soup.find_all("table")
    if not tables:
        return html_to_markdown(html_text)

    sheet_names = [h.get_text(strip=True) for h in soup.find_all(["h1", "h2"]) if h.get_text(strip=True)]
    parts = [f"# {stem}"]
    for idx, tbl in enumerate(tables):
        rows: list[list[str]] = []
        for tr in tbl.find_all("tr"):
            cells = [td.get_text(" ", strip=True) for td in tr.find_all(["th", "td"])]
            if any(cells):
                rows.append(cells)
        if not rows:
            continue
        title = sheet_names[idx] if idx < len(sheet_names) else f"工作表 {idx + 1}"
        parts.append(f"## {title}\n\n{render_md_table(rows)}")
    return clean_markdown("\n\n".join(parts))


def convert_file(src: Path, graph_root: Optional[Path] = None, logseq_outliner: bool = False) -> tuple[str, str, list[str]]:
    ext = src.suffix.lower()
    warnings: list[str] = []
    markitdown_bin = find_markitdown_bin(graph_root)
    soffice = find_soffice()

    def finalize(md: str, method: str) -> tuple[str, str, list[str]]:
        if logseq_outliner:
            return markdown_to_logseq_outliner(md), f"{method}+logseq", warnings
        return md, method, warnings

    if ext in (".md", ".markdown", ".txt"):
        return finalize(clean_markdown(read_text_with_fallback(src)), "direct-text")

    if ext == ".csv":
        return finalize(convert_csv_tsv(src, ","), "stdlib-csv")
    if ext == ".tsv":
        return finalize(convert_csv_tsv(src, "\t"), "stdlib-tsv")

    if ext in (".html", ".htm"):
        return finalize(html_to_markdown(read_text_with_fallback(src)), "html-to-md")

    if ext == ".pdf":
        md = run_markitdown(src, markitdown_bin)
        if md is not None:
            cleaned = clean_markdown(md)
            if len(cleaned.strip()) < 40:
                warnings.append("PDF 擷取文字極少，可能為掃描圖片檔（需先進行 OCR 辨識）。")
            return finalize(cleaned, "markitdown-pdf")
        try:
            import pdfplumber

            pages = []
            with pdfplumber.open(str(src)) as pdf:
                for i, page in enumerate(pdf.pages, start=1):
                    txt = (page.extract_text() or "").strip()
                    if txt:
                        pages.append(f"<!-- Page {i} -->\n{txt}")
            cleaned = clean_markdown("\n\n".join(pages))
            if len(cleaned.strip()) < 40:
                warnings.append("PDF 擷取文字極少，可能為掃描圖片檔（需先進行 OCR 辨識）。")
            return finalize(cleaned, "pdfplumber")
        except ImportError as exc:
            raise RuntimeError(
                "無法轉換 PDF：找不到 markitdown 或 pdfplumber。請安裝 pip install 'markitdown[pdf]'。"
            ) from exc

    if ext in (".pptx", ".ppt", ".odp"):
        if ext == ".pptx":
            md = run_markitdown(src, markitdown_bin)
            if md is not None:
                return finalize(clean_markdown(md), "markitdown-pptx")
            return finalize(extract_pptx_xml(src), "stdlib-pptx-xml")
        if soffice:
            with tempfile.TemporaryDirectory(prefix="logseq_imp_") as tmp:
                converted = libreoffice_convert(src, "pptx", Path(tmp), soffice)
                if converted:
                    md = run_markitdown(converted, markitdown_bin)
                    if md is not None:
                        return finalize(clean_markdown(md), "libreoffice+markitdown")
                    return finalize(extract_pptx_xml(converted), "libreoffice+pptx-xml")
        raise RuntimeError(f"無法轉換 {ext} 簡報：需要 LibreOffice (soffice) 進行格式轉換。")

    if ext in (".xlsx", ".xls", ".ods"):
        if ext in (".xlsx", ".xls"):
            md = run_markitdown(src, markitdown_bin)
            if md is not None:
                return finalize(clean_markdown(md), "markitdown-spreadsheet")
        if soffice:
            with tempfile.TemporaryDirectory(prefix="logseq_imp_") as tmp:
                converted_html = libreoffice_convert(src, "html", Path(tmp), soffice)
                if converted_html:
                    html_text = read_text_with_fallback(converted_html)
                    return finalize(extract_spreadsheet_html(html_text, src.stem), "libreoffice-html-table")
        raise RuntimeError(
            f"無法轉換 {ext} 試算表：需要 LibreOffice (soffice) 或 pip install 'markitdown[xlsx,xls]'。"
        )

    if ext in (".docx", ".doc", ".odt", ".rtf"):
        if ext == ".docx":
            md = run_markitdown(src, markitdown_bin)
            if md is not None:
                return finalize(clean_markdown(md), "markitdown-docx")
        if soffice:
            with tempfile.TemporaryDirectory(prefix="logseq_imp_") as tmp:
                converted_html = libreoffice_convert(src, "html", Path(tmp), soffice)
                if converted_html:
                    html_text = read_text_with_fallback(converted_html)
                    return finalize(html_to_markdown(html_text), "libreoffice-html-md")
        pandoc = shutil.which("pandoc")
        if pandoc and ext in (".docx", ".odt", ".rtf"):
            proc = subprocess.run(
                [pandoc, str(src), "-t", "gfm", "--wrap=none"],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return finalize(clean_markdown(proc.stdout), "pandoc")
        textutil = shutil.which("textutil")
        if textutil:
            with tempfile.TemporaryDirectory(prefix="logseq_imp_") as tmp:
                out_html = Path(tmp) / f"{src.stem}.html"
                proc = subprocess.run(
                    [textutil, "-convert", "html", "-output", str(out_html), str(src)],
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                if proc.returncode == 0 and out_html.is_file():
                    return finalize(html_to_markdown(read_text_with_fallback(out_html)), "macos-textutil")
        if ext == ".docx":
            return finalize(extract_docx_xml(src), "stdlib-docx-xml")
        raise RuntimeError(
            f"無法轉換 {ext} 文件：需要 LibreOffice (soffice)、pandoc 或 markitdown[docx]。"
        )

    raise RuntimeError(f"不支援的檔案格式：{ext}")


def is_ignored_file(path: Path) -> bool:
    name = path.name
    return (
        name.startswith(".")
        or name.startswith("~$")
        or name.startswith(".~lock.")
        or name == "Thumbs.db"
    )


def convert_directory(
    src_dir: Path,
    graph_root: Optional[Path],
    output_dir: Optional[Path],
    recursive: bool,
    logseq_outliner: bool,
) -> dict:
    iterator = src_dir.rglob("*") if recursive else src_dir.iterdir()
    files = sorted(p for p in iterator if p.is_file() and not is_ignored_file(p))

    converted_items = []
    skipped_files = []
    failed_files = []

    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

    for f in files:
        rel_str = f.relative_to(src_dir).as_posix()
        ext = f.suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            skipped_files.append({"relative_path": rel_str, "reason": f"不支援的格式 {ext or '(無副檔名)'}"})
            continue
        try:
            md_content, method, warnings = convert_file(f, graph_root, logseq_outliner=logseq_outliner)
            out_file: Optional[Path] = None
            if output_dir:
                rel_out = f.relative_to(src_dir).with_suffix(".md")
                out_file = output_dir / rel_out
                out_file.parent.mkdir(parents=True, exist_ok=True)
                out_file.write_text(md_content, encoding="utf-8")
            converted_items.append(
                {
                    "source_path": str(f),
                    "relative_path": rel_str,
                    "source_name": f.name,
                    "extension": ext,
                    "method": method,
                    "char_count": len(md_content),
                    "line_count": md_content.count("\n"),
                    "warnings": warnings,
                    "output_path": str(out_file) if out_file else None,
                    "markdown": None if out_file else md_content,
                }
            )
        except Exception as exc:
            failed_files.append({"source_path": str(f), "relative_path": rel_str, "error": str(exc)})

    return {
        "mode": "directory",
        "source_dir": str(src_dir),
        "recursive": recursive,
        "logseq_outliner": logseq_outliner,
        "converted_count": len(converted_items),
        "skipped_count": len(skipped_files),
        "failed_count": len(failed_files),
        "converted": converted_items,
        "skipped_files": skipped_files,
        "failed_files": failed_files,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert a file or directory of documents, PDFs, spreadsheets, and slides to clean Logseq Outliner Markdown."
    )
    parser.add_argument("input_path", help="Path to the source file or directory to convert.")
    parser.add_argument(
        "-o",
        "--output",
        help="Optional output Markdown file path (for single file) or output directory (for batch directory).",
    )
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="When input_path is a directory, recursively scan subdirectories.",
    )
    parser.add_argument("--graph", "--vault", dest="graph", help="Optional Logseq graph root path (helps locate .venv).")
    parser.add_argument(
        "--logseq",
        action="store_true",
        help="Convert Markdown output into Tab-indented Logseq Outliner blocks (- / \\t-).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output metadata + markdown as JSON instead of raw Markdown.",
    )
    args = parser.parse_args()

    src = Path(args.input_path).expanduser().resolve()
    graph_root = Path(args.graph).expanduser().resolve() if args.graph else None

    if src.is_dir():
        out_dir = Path(args.output).expanduser().resolve() if args.output else None
        result = convert_directory(src, graph_root, out_dir, args.recursive, args.logseq)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(
                f"Directory scan complete: {result['converted_count']} converted, "
                f"{result['skipped_count']} skipped, {result['failed_count']} failed."
            )
            for item in result["converted"]:
                dest = f" -> {item['output_path']}" if item["output_path"] else ""
                print(f"  [OK] {item['relative_path']} ({item['method']}, {item['char_count']} chars){dest}")
                for w in item["warnings"]:
                    print(f"       [WARNING] {w}")
            for sk in result["skipped_files"]:
                print(f"  [SKIP] {sk['relative_path']}: {sk['reason']}")
            for fl in result["failed_files"]:
                print(f"  [FAIL] {fl['relative_path']}: {fl['error']}", file=sys.stderr)
        return 0 if result["failed_count"] == 0 else 2

    if not src.is_file():
        print(f"Error: 找不到檔案或目錄：{src}", file=sys.stderr)
        return 1

    try:
        md_content, method, warnings = convert_file(src, graph_root, logseq_outliner=args.logseq)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.output:
        out_path = Path(args.output).expanduser().resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md_content, encoding="utf-8")

    if args.json:
        payload = {
            "mode": "file",
            "source_path": str(src),
            "source_name": src.name,
            "extension": src.suffix.lower(),
            "method": method,
            "logseq_outliner": args.logseq,
            "char_count": len(md_content),
            "line_count": md_content.count("\n"),
            "warnings": warnings,
            "output_path": str(Path(args.output).expanduser().resolve()) if args.output else None,
            "markdown": None if args.output else md_content,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif not args.output:
        sys.stdout.write(md_content)
        if warnings:
            for w in warnings:
                print(f"[WARNING] {w}", file=sys.stderr)
    else:
        print(f"Converted via {method} ({len(md_content)} chars) -> {args.output}")
        for w in warnings:
            print(f"[WARNING] {w}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
