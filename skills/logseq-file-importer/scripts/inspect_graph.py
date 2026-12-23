#!/usr/bin/env python3
"""
Dynamic Logseq Graph Inspector for logseq-file-importer.

Scans ANY Logseq Markdown Graph to discover:
1. `logseq/config.edn` settings (journal file-name-format, page-title-format, preferred-workflow, hidden dirs).
2. Existing Logseq page properties (`key:: value`) aggregated across `pages/` (with usage counts & sample values).
3. Existing Logseq Templates (blocks defining `template:: <Name>` in `pages/Templates.md` or `pages/Templates___*.md`).
4. Namespace taxonomy decoded from `pages/` filenames (`___` -> `/`), highlighting PARA namespaces (`01專案/`, `02領域/`, `03資料/`, `wiki/`).
5. Style guides / rules files (`agent.md`, `AGENTS.md`, `pages/*屬性*指南*.md`, `pages/*Style*Guide*.md`).

Pure Python stdlib — zero third-party dependencies so the skill is 100% portable and shareable.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

RESERVED_OR_SYSTEM_PROPS = {
    "template",
    "template-including-parent",
    "collapsed",
    "id",
    "heading",
    "background-color",
    "logseq.order-list-type",
    "query-table",
    "query-sort-by",
    "query-sort-desc",
    "query-properties",
    "public",
    "exclude-from-graph-view",
}

SKIP_DIRS = {
    ".git",
    ".venv",
    ".trash",
    ".agents",
    "logseq",
    "node_modules",
    "__pycache__",
}


def inspect_config_edn(graph: Path) -> dict[str, Any]:
    """Extract key settings from logseq/config.edn via lightweight regex."""
    cfg_path = graph / "logseq" / "config.edn"
    info: dict[str, Any] = {
        "exists": cfg_path.is_file(),
        "journal_file_name_format": "yyyy_MM_dd",
        "journal_page_title_format": "yyyy-MM-dd",
        "preferred_workflow": "now",
        "hidden": [],
    }
    if not cfg_path.is_file():
        return info

    text = cfg_path.read_text(encoding="utf-8", errors="replace")
    m_fn = re.search(r':journal/file-name-format\s+"([^"]+)"', text)
    if m_fn:
        info["journal_file_name_format"] = m_fn.group(1).strip()
    m_pt = re.search(r':journal/page-title-format\s+"([^"]+)"', text)
    if m_pt:
        info["journal_page_title_format"] = m_pt.group(1).strip()
    m_wf = re.search(r':preferred-workflow\s+:([A-Za-z0-9_\-]+)', text)
    if m_wf:
        info["preferred_workflow"] = m_wf.group(1).strip()
    m_hid = re.search(r":hidden\s+\[([^\]]*)\]", text)
    if m_hid:
        info["hidden"] = re.findall(r'"([^"]+)"', m_hid.group(1))
    return info


def parse_top_page_properties(text: str) -> dict[str, str]:
    """Extract top-of-page `key:: value` properties from a Logseq page."""
    props: dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            if props:
                break
            continue
        m = re.match(r"^([A-Za-z0-9_\-\u4e00-\u9fff]+)::\s*(.*)$", stripped)
        if not m:
            break
        key = m.group(1).strip().lower()
        props[key] = m.group(2).strip()
    return props


def inspect_properties_and_namespaces(graph: Path) -> tuple[dict[str, Any], dict[str, list[str]], list[str]]:
    """Scan pages/ for property statistics, namespace hierarchy, and known categories."""
    pages_dir = graph / "pages"
    prop_counts: Counter[str] = Counter()
    prop_samples: dict[str, str] = {}
    namespaces: dict[str, set[str]] = {}
    categories_found: set[str] = set()

    if not pages_dir.is_dir():
        return {"user_properties": {}}, {}, []

    for md in sorted(pages_dir.glob("*.md")):
        stem = md.stem
        parts = stem.split("___")
        if len(parts) >= 2:
            top = parts[0]
            namespaces.setdefault(top, set())
            if len(parts) >= 3:
                namespaces[top].add(parts[1])

        try:
            text = md.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        props = parse_top_page_properties(text)
        for k, v in props.items():
            if k in RESERVED_OR_SYSTEM_PROPS:
                continue
            prop_counts[k] += 1
            if v and k not in prop_samples:
                prop_samples[k] = v[:60]
            if k == "categories" and v:
                for cat in re.findall(r"\[\[([^\]]+)\]\]", v):
                    categories_found.add(cat)

    user_props = {
        k: {"count": prop_counts[k], "sample": prop_samples.get(k, "")}
        for k in sorted(prop_counts.keys())
    }
    ns_sorted = {k: sorted(v) for k, v in sorted(namespaces.items())}
    return {"user_properties": user_props}, ns_sorted, sorted(categories_found)


def inspect_templates(graph: Path) -> list[dict[str, Any]]:
    """Find Logseq templates defined via `template:: <Name>` inside pages/."""
    pages_dir = graph / "pages"
    if not pages_dir.is_dir():
        return []

    templates: list[dict[str, Any]] = []
    for md in sorted(pages_dir.glob("*.md")):
        try:
            text = md.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if "template::" not in text:
            continue

        lines = text.splitlines()
        for idx, line in enumerate(lines):
            m = re.match(r"^\s*template::\s*(.+)$", line)
            if not m:
                continue
            tpl_name = m.group(1).strip()
            # Scan subsequent indented lines for property keys inside this template block
            prop_keys: list[str] = []
            cats: list[str] = []
            for sub in lines[idx + 1 : idx + 45]:
                if re.match(r"^- ", sub):
                    break
                pm = re.match(r"^\s*(?:-\s+)?([A-Za-z0-9_\-\u4e00-\u9fff]+)::\s*(.*)$", sub)
                if pm:
                    pk = pm.group(1).strip().lower()
                    pv = pm.group(2).strip()
                    if pk not in RESERVED_OR_SYSTEM_PROPS and pk not in prop_keys:
                        prop_keys.append(pk)
                    if pk == "categories" and pv:
                        cats.extend(re.findall(r"\[\[([^\]]+)\]\]", pv))
            templates.append(
                {
                    "name": tpl_name,
                    "path": md.relative_to(graph).as_posix(),
                    "categories": cats,
                    "properties": prop_keys,
                }
            )
    return templates


def find_style_guides(graph: Path) -> list[str]:
    """Find graph property/tag style guides or agent rules files."""
    guides: list[str] = []
    patterns = (
        "*屬性*指南*.md",
        "*標籤*指南*.md",
        "*Style*Guide*.md",
        "*style*guide*.md",
        "agent.md",
        "AGENTS.md",
    )
    seen: set[str] = set()
    for pat in patterns:
        for p in graph.rglob(pat):
            if any(part in SKIP_DIRS or part.startswith(".") for part in p.relative_to(graph).parts):
                continue
            rel = p.relative_to(graph).as_posix()
            if rel not in seen:
                seen.add(rel)
                guides.append(rel)
    return sorted(guides)


def format_markdown(report: dict[str, Any]) -> str:
    lines = [f"# Logseq Graph Inspection Report: `{report['graph_root']}`", ""]

    cfg = report["config"]
    lines.append("## 0. Logseq Config (`logseq/config.edn`)")
    if cfg["exists"]:
        lines.append(f"- **Journal 檔名格式**：`{cfg['journal_file_name_format']}`")
        lines.append(f"- **Journal 標題格式**：`{cfg['journal_page_title_format']}`")
        lines.append(f"- **任務模式**：`{cfg['preferred_workflow']}`")
        if cfg["hidden"]:
            lines.append("- **隱藏目錄 (`:hidden`)**：" + ", ".join(f"`{h}`" for h in cfg["hidden"]))
    else:
        lines.append("- *(未偵測到 `logseq/config.edn`，採用 Logseq 預設值 `yyyy_MM_dd`)*")
    lines.append("")

    lines.append("## 1. Style Guides / Rules Files")
    if report["style_guides"]:
        for g in report["style_guides"]:
            lines.append(f"- `{g}`")
    else:
        lines.append("- *(未偵測到屬性規範檔，請以既有頁面屬性與範本為準)*")
    lines.append("")

    lines.append("## 2. Existing Graph Page Properties (`key:: value` across `pages/`)")
    props = report["properties"]["user_properties"]
    if props:
        lines.append("| Property Key | Usage Count | Sample Value |")
        lines.append("| :--- | :---: | :--- |")
        for k, meta in props.items():
            sample = str(meta.get("sample") or "").replace("|", "\\|")
            lines.append(f"| `{k}` | {meta['count']} | {sample} |")
    else:
        lines.append("- *(尚無既有頁面屬性)*")
    lines.append("")

    lines.append("## 3. Existing Categories (`categories::`)")
    if report["categories"]:
        lines.append(", ".join(f"`[[{c}]]`" for c in report["categories"]))
    else:
        lines.append("*(尚無分類屬性紀錄)*")
    lines.append("")

    lines.append("## 4. Namespace Taxonomy (`pages/` decoded `___` -> `/`)")
    if report["namespaces"]:
        for top, subs in report["namespaces"].items():
            if subs:
                sub_str = ", ".join(f"`{s}`" for s in subs[:25])
                if len(subs) > 25:
                    sub_str += f" ... (+{len(subs) - 25})"
                lines.append(f"- `{top}/`: {sub_str}")
            else:
                lines.append(f"- `{top}/`")
    else:
        lines.append("- *(尚無命名空間頁面；將依需要建立如 `01專案/`、`02領域/`)*")
    lines.append("")

    lines.append(f"## 5. Existing Logseq Templates ({len(report['templates'])} found)")
    lines.append("| Template Name | Source File | Categories | Properties |")
    lines.append("| :--- | :--- | :--- | :--- |")
    for t in report["templates"]:
        cat_str = ", ".join(f"[[{c}]]" for c in t["categories"])
        keys = t["properties"]
        keys_str = ", ".join(keys[:12]) + (f" *(+{len(keys) - 12} more)*" if len(keys) > 12 else "")
        lines.append(f"| `{t['name']}` | `{t['path']}` | {cat_str} | {keys_str} |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspect a Logseq Graph's config.edn, page properties, templates, and namespaces."
    )
    parser.add_argument(
        "--graph",
        "--vault",
        dest="graph",
        default=".",
        help="Path to the Logseq graph root (default: current directory).",
    )
    parser.add_argument("--format", choices=("md", "json"), default="md", help="Output format (default: md).")
    args = parser.parse_args()

    graph = Path(args.graph).expanduser().resolve()
    if not graph.is_dir():
        print(f"Error: 找不到 Graph 目錄：{graph}", file=sys.stderr)
        return 1

    props, namespaces, categories = inspect_properties_and_namespaces(graph)
    report = {
        "graph_root": str(graph),
        "config": inspect_config_edn(graph),
        "style_guides": find_style_guides(graph),
        "properties": props,
        "categories": categories,
        "namespaces": namespaces,
        "templates": inspect_templates(graph),
    }

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
