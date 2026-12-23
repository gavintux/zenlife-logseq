#!/usr/bin/env python3
"""
Dynamic Logseq 2.0.4 DB Graph Inspector for logseq-file-importer.

Queries ANY Logseq 2.0.4 DB Graph via official `logseq` CLI to discover:
1. Graph metadata (`logseq graph info`)
2. Existing Typed Properties (`logseq list property --with-type --include-built-in`)
3. Existing Schema Tags & their bound properties (`logseq list tag --with-properties`)
4. Page namespace hierarchy (`logseq list page --limit 200`)

Pure Python stdlib — zero third-party dependencies.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def find_logseq_bin() -> str:
    found = shutil.which("logseq")
    if found:
        return found
    cand = Path.home() / ".local" / "bin" / "logseq"
    if cand.is_file():
        return str(cand)
    raise RuntimeError("找不到 `logseq` CLI，請確認已安裝 Logseq 2.0.4 並加入 PATH。")


def run_logseq_json(logseq_bin: str, args: list[str], root_dir: str = "") -> Any:
    cmd = [logseq_bin]
    if root_dir:
        cmd.extend(["--root-dir", root_dir])
    cmd.extend([*args, "-o", "json"])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    stdout = proc.stdout.strip()
    if proc.returncode != 0:
        raise RuntimeError(f"logseq CLI failed ({proc.returncode}): {stdout or proc.stderr.strip()}")
    if not stdout:
        return {}
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        for line in reversed(stdout.splitlines()):
            s = line.strip()
            if s.startswith(("{", "[")):
                try:
                    return json.loads(s)
                except json.JSONDecodeError:
                    pass
        return {}


def unwrap_list(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        for k in ("data", "items", "pages", "tags", "properties", "nodes", "result"):
            v = payload.get(k)
            if isinstance(v, list):
                return [x for x in v if isinstance(x, dict)]
            if isinstance(v, dict):
                for sk in ("items", "pages", "tags", "properties", "nodes", "rows"):
                    if isinstance(v.get(sk), list):
                        return [x for x in v[sk] if isinstance(x, dict)]
    return []


def extract_namespaces(pages: list[dict[str, Any]]) -> dict[str, list[str]]:
    ns: dict[str, set[str]] = {}
    for p in pages:
        title = str(p.get("title") or p.get("name") or "").strip()
        if "/" in title:
            parts = title.split("/")
            ns.setdefault(parts[0], set())
            if len(parts) >= 3:
                ns[parts[0]].add(parts[1])
    return {k: sorted(v) for k, v in sorted(ns.items())}


def format_markdown(report: dict[str, Any]) -> str:
    lines = [f"# Logseq 2.0.4 DB Graph Inspection Report: `{report['graph']}`", ""]

    lines.append("## 1. Graph Metadata (`logseq graph info`)")
    info = report.get("graph_info") or {}
    if isinstance(info, dict) and info:
        for k, v in list(info.items())[:12]:
            lines.append(f"- **{k}**: `{v}`")
    else:
        lines.append("- *(無法讀取 graph info)*")
    lines.append("")

    props = report.get("properties", [])
    lines.append(f"## 2. Existing Typed Properties ({len(props)} user properties)")
    if props:
        lines.append("| Name | Type | Cardinality | Ident |")
        lines.append("| :--- | :--- | :--- | :--- |")
        for p in props[:80]:
            lines.append(f"| `{p['title']}` | `{p['type']}` | `{p['cardinality']}` | `{p['ident']}` |")
    else:
        lines.append("- *(尚無自訂屬性；可執行 `templates/bootstrap_zenlife_schema.py` 一鍵初始化)*")
    lines.append("")

    tags = report.get("tags", [])
    lines.append(f"## 3. Existing Schema Tags ({len(tags)} tags)")
    if tags:
        lines.append("| Tag Name | Bound Properties |")
        lines.append("| :--- | :--- |")
        for t in tags[:80]:
            p_str = ", ".join(f"`{x}`" for x in t["properties"]) if t["properties"] else "*(無綁定屬性)*"
            lines.append(f"| `{t['title']}` | {p_str} |")
    else:
        lines.append("- *(尚無自訂標籤；可執行 `templates/bootstrap_zenlife_schema.py` 一鍵初始化)*")
    lines.append("")

    lines.append("## 4. Page Namespace Hierarchy")
    namespaces = report.get("namespaces", {})
    if namespaces:
        for top, subs in namespaces.items():
            sub_str = ", ".join(f"`{s}`" for s in subs[:20]) if subs else ""
            lines.append(f"- `{top}/`" + (f": {sub_str}" if sub_str else ""))
    else:
        lines.append("- *(尚無分層命名空間頁面)*")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect a Logseq 2.0.4 DB Graph via official `logseq` CLI.")
    parser.add_argument(
        "--graph",
        "-g",
        default=os.getenv("LOGSEQ_GRAPH", ""),
        required=not os.getenv("LOGSEQ_GRAPH"),
        help="Logseq 2.0.4 DB Graph name (or LOGSEQ_GRAPH env var).",
    )
    parser.add_argument("--root-dir", default=os.getenv("LOGSEQ_CLI_ROOT_DIR", ""), help="Optional Logseq CLI root dir.")
    parser.add_argument("--format", choices=("md", "json"), default="md", help="Output format (default: md).")
    args = parser.parse_args()

    logseq_bin = find_logseq_bin()

    graph_info = run_logseq_json(logseq_bin, ["graph", "info", "--graph", args.graph], args.root_dir)
    raw_props = unwrap_list(
        run_logseq_json(logseq_bin, ["list", "property", "--graph", args.graph, "--with-type"], args.root_dir)
    )
    raw_tags = unwrap_list(
        run_logseq_json(logseq_bin, ["list", "tag", "--graph", args.graph, "--with-properties"], args.root_dir)
    )
    raw_pages = unwrap_list(
        run_logseq_json(logseq_bin, ["list", "page", "--graph", args.graph, "--limit", "200"], args.root_dir)
    )

    props = [
        {
            "title": str(p.get("title") or p.get("name") or ""),
            "type": str(p.get("type") or "default"),
            "cardinality": str(p.get("cardinality") or "one"),
            "ident": str(p.get("ident") or ""),
        }
        for p in raw_props
    ]
    tags = []
    for t in raw_tags:
        raw_tp = t.get("properties") or []
        tp_names = [
            str(x.get("title") or x.get("name") or x) if isinstance(x, dict) else str(x)
            for x in (raw_tp if isinstance(raw_tp, list) else [])
        ]
        tags.append({"title": str(t.get("title") or t.get("name") or ""), "properties": tp_names})

    report = {
        "graph": args.graph,
        "graph_info": graph_info,
        "properties": props,
        "tags": tags,
        "page_count_sampled": len(raw_pages),
        "namespaces": extract_namespaces(raw_pages),
    }

    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
