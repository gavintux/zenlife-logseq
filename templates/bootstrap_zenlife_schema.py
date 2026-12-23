#!/usr/bin/env python3
"""Bootstrap zenLife Typed Properties and Schema Tags into a Logseq 2.0.4 DB Graph.

Automatically inspects existing & built-in properties via `logseq list property --include-built-in`
so built-in properties (such as `status`, `type`, `url`, `description`, etc.) are reused cleanly
without triggering "Can't change the given attributes for a built-in property".

Usage (免 clone 單檔即可執行，內建預設 Schema；若同目錄存在 zenlife-schema.json 則優先讀取):
  # 方式 A：免 clone 單檔下載並執行
  curl -fsSL https://raw.githubusercontent.com/gavintux/zenlife-logseq/main/templates/bootstrap_zenlife_schema.py -o /tmp/bootstrap_zenlife_schema.py
  python3 /tmp/bootstrap_zenlife_schema.py --graph "zenlife" --init-wiki --dry-run
  python3 /tmp/bootstrap_zenlife_schema.py --graph "zenlife" --init-wiki

  # 方式 B：已 clone 倉庫時直接執行
  python3 templates/bootstrap_zenlife_schema.py --graph "zenlife" --init-wiki
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

DEFAULT_SCHEMA: dict[str, Any] = {
    "version": "2.0.4",
    "description": "zenLife for Logseq 2.0.4 DB Graph — 強型別屬性與標籤 Schema 定義（內建預設值）",
    "properties": [
        {"name": "categories", "type": "default", "cardinality": "many"},
        {"name": "type", "type": "default", "cardinality": "many"},
        {"name": "status", "type": "default", "cardinality": "one"},
        {"name": "source-type", "type": "default", "cardinality": "one"},
        {"name": "source", "type": "url", "cardinality": "one"},
        {"name": "sources", "type": "default", "cardinality": "many"},
        {"name": "url", "type": "url", "cardinality": "one"},
        {"name": "website", "type": "url", "cardinality": "one"},
        {"name": "topics", "type": "default", "cardinality": "many"},
        {"name": "related", "type": "default", "cardinality": "many"},
        {"name": "created-date", "type": "date", "cardinality": "one"},
        {"name": "updated-date", "type": "date", "cardinality": "one"},
        {"name": "published", "type": "date", "cardinality": "one"},
        {"name": "start-date", "type": "date", "cardinality": "one"},
        {"name": "end-date", "type": "date", "cardinality": "one"},
        {"name": "first-met", "type": "date", "cardinality": "one"},
        {"name": "last-met", "type": "date", "cardinality": "one"},
        {"name": "met-dates", "type": "date", "cardinality": "many"},
        {"name": "met-context", "type": "default", "cardinality": "one"},
        {"name": "org", "type": "default", "cardinality": "many"},
        {"name": "department", "type": "default", "cardinality": "one"},
        {"name": "job-title", "type": "default", "cardinality": "one"},
        {"name": "mobile", "type": "default", "cardinality": "one"},
        {"name": "phone", "type": "default", "cardinality": "one"},
        {"name": "email", "type": "default", "cardinality": "one"},
        {"name": "line-id", "type": "default", "cardinality": "one"},
        {"name": "loc", "type": "default", "cardinality": "many"},
        {"name": "address", "type": "default", "cardinality": "one"},
        {"name": "coordinates", "type": "default", "cardinality": "one"},
        {"name": "introduced-by", "type": "default", "cardinality": "many"},
        {"name": "people", "type": "default", "cardinality": "many"},
        {"name": "author", "type": "default", "cardinality": "many"},
        {"name": "speaker", "type": "default", "cardinality": "many"},
        {"name": "mood", "type": "default", "cardinality": "one"},
        {"name": "rating", "type": "number", "cardinality": "one"},
        {"name": "review-period", "type": "default", "cardinality": "one"},
        {"name": "processed-notes-count", "type": "number", "cardinality": "one"},
        {"name": "run-count", "type": "number", "cardinality": "one"},
        {"name": "year", "type": "number", "cardinality": "one"},
        {"name": "isbn", "type": "default", "cardinality": "one"},
        {"name": "pages-count", "type": "number", "cardinality": "one"},
        {"name": "genre", "type": "default", "cardinality": "many"},
        {"name": "birthday", "type": "date", "cardinality": "one"},
    ],
    "tags": [
        {
            "name": "Contact",
            "properties": [
                "type", "org", "department", "job-title",
                "mobile", "phone", "email", "line-id", "website",
                "loc", "address", "topics", "introduced-by",
                "first-met", "last-met", "met-dates", "met-context", "related",
            ],
        },
        {"name": "DailySummary", "properties": ["created-date", "updated-date", "processed-notes-count", "run-count", "topics"]},
        {"name": "DailyReview", "properties": ["created-date", "review-period", "status", "mood", "rating"]},
        {"name": "WeeklyReview", "properties": ["created-date", "review-period", "status"]},
        {"name": "MonthlyReview", "properties": ["created-date", "review-period", "status"]},
        {"name": "Wiki", "properties": ["status", "topics", "sources", "created-date", "updated-date"]},
        {"name": "Note", "properties": ["status", "source-type", "source", "author", "topics", "created-date"]},
        {"name": "Zettelkasten", "properties": ["status", "topics", "source", "created-date"]},
        {"name": "Spark", "properties": ["status", "created-date", "topics"]},
        {"name": "Inbox", "properties": ["created-date"]},
        {"name": "Project", "properties": ["type", "org", "status", "start-date", "end-date", "year", "url"]},
        {"name": "Meeting", "properties": ["type", "created-date", "org", "loc", "people", "topics"]},
        {"name": "Event", "properties": ["type", "start-date", "end-date", "loc", "speaker", "topics"]},
        {"name": "Clipping", "properties": ["author", "source", "source-type", "published", "created-date", "topics"]},
        {"name": "Book", "properties": ["author", "genre", "year", "isbn", "pages-count", "rating", "topics", "status"]},
        {"name": "Author", "properties": ["topics"]},
        {"name": "Person", "properties": ["org", "birthday", "topics"]},
        {"name": "Trip", "properties": ["start-date", "end-date", "loc", "coordinates"]},
        {"name": "Attraction", "properties": ["loc", "coordinates", "rating"]},
        {"name": "Place", "properties": ["type", "loc", "address", "coordinates", "rating"]},
        {"name": "Movie", "properties": ["genre", "year", "rating", "topics"]},
        {"name": "Podcast", "properties": ["author", "url", "published", "rating", "topics"]},
        {"name": "Recipe", "properties": ["type", "rating", "url"]},
        {"name": "Post", "properties": ["status", "published", "url", "topics"]},
        {"name": "Quote", "properties": ["author", "source", "topics"]},
        {"name": "AboutMe", "properties": ["created-date", "updated-date"]},
        {"name": "Rules", "properties": ["status", "created-date", "updated-date"]},
    ],
}


def find_logseq_bin() -> str:
    found = shutil.which("logseq")
    if found:
        return found
    candidate = Path.home() / ".local" / "bin" / "logseq"
    if candidate.is_file():
        return str(candidate)
    raise RuntimeError("找不到 `logseq` CLI，請確認已安裝 Logseq 2.0.4 並將 `~/.local/bin/logseq` 加入 PATH。")


def edn_vec(items: list[str]) -> str:
    escaped = ['"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"' for s in items]
    return "[" + " ".join(escaped) + "]"


def parse_json_output(stdout: str) -> Any:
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
        return {"raw": stdout}


def run_cli(logseq_bin: str, args: list[str], dry_run: bool, output_json: bool = True) -> Any:
    cmd = [logseq_bin, *args]
    if output_json:
        cmd.extend(["-o", "json"])
    if dry_run:
        print("DRY-RUN:", " ".join(cmd))
        return None
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    stdout = proc.stdout.strip()
    stderr = proc.stderr.strip()
    if proc.returncode != 0:
        raise RuntimeError(f"CLI failed ({proc.returncode}): {' '.join(cmd)}\n{stdout}\n{stderr}")
    return parse_json_output(stdout) if output_json else stdout


def unwrap_items(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        for k in ("data", "items", "properties", "tags", "pages", "result", "results"):
            v = payload.get(k)
            if isinstance(v, list):
                return [x for x in v if isinstance(x, dict)]
            if isinstance(v, dict):
                for sk in ("items", "properties", "tags", "pages", "rows"):
                    if isinstance(v.get(sk), list):
                        return [x for x in v[sk] if isinstance(x, dict)]
    return []


def list_existing_properties(logseq_bin: str, global_opts: list[str], graph: str) -> set[str]:
    """Return lowercase display titles of all existing (built-in + user) properties in the graph.

    Matches strictly by display `title`/`name` (never by ident suffix, so internal built-ins
    like `:logseq.property.user/email` don't shadow user property `email`).
    """
    try:
        resp = run_cli(
            logseq_bin,
            [*global_opts, "list", "property", "--graph", graph, "--include-built-in", "--with-type", "--limit", "500"],
            dry_run=False,
        )
    except Exception:
        return set()
    names: set[str] = set()
    for item in unwrap_items(resp):
        for field in ("title", "name"):
            val = str(item.get(field) or "").strip().lower()
            if val:
                names.add(val)
    return names


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Bootstrap zenLife Schema Tags & Typed Properties in Logseq 2.0.4 DB Graph."
    )
    parser.add_argument(
        "--graph",
        "-g",
        default=os.getenv("LOGSEQ_GRAPH", ""),
        required=not os.getenv("LOGSEQ_GRAPH"),
        help="Logseq 2.0.4 DB Graph 名稱（或設定 LOGSEQ_GRAPH）",
    )
    parser.add_argument("--root-dir", default=os.getenv("LOGSEQ_CLI_ROOT_DIR", ""), help="選用：Logseq CLI root-dir（預設 ~/logseq）")
    parser.add_argument("--schema", default="", help="選用：自訂 Schema JSON 路徑（未指定時優先讀取同目錄 zenlife-schema.json，否則自動使用內建預設 Schema）")
    parser.add_argument("--init-wiki", action="store_true", help="同時建立 `Wiki Index` 與 `Wiki Log` 初始頁面（已存在不重複寫入）")
    parser.add_argument("--dry-run", action="store_true", help="僅印出預計執行的 logseq CLI 指令，不寫入資料庫")
    args = parser.parse_args()

    logseq_bin = find_logseq_bin()

    if args.schema:
        schema_path = Path(os.path.expanduser(args.schema))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        schema_source = str(schema_path)
    else:
        sibling = Path(__file__).resolve().parent / "zenlife-schema.json" if "__file__" in globals() else None
        if sibling and sibling.is_file():
            schema = json.loads(sibling.read_text(encoding="utf-8"))
            schema_source = str(sibling)
        else:
            schema = DEFAULT_SCHEMA
            schema_source = "built-in DEFAULT_SCHEMA"

    global_opts: list[str] = []
    if args.root_dir:
        global_opts.extend(["--root-dir", args.root_dir])

    props = schema.get("properties", [])
    tags = schema.get("tags", [])

    print(f"🚀 準備初始化 zenLife 2.0 Schema 至 Graph `{args.graph}`（{len(props)} 個強型別屬性、{len(tags)} 個標籤；來源：{schema_source}）")

    existing_props = set() if args.dry_run else list_existing_properties(logseq_bin, global_opts, args.graph)
    if existing_props:
        print(f"🔎 偵測到 Graph 既有／內建屬性共 {len(existing_props)} 個（將自動沿用不覆蓋）。")

    created_props = 0
    skipped_props = 0
    for p in props:
        pname = p["name"]
        if pname.lower() in existing_props:
            skipped_props += 1
            print(f"  ⏭️  略過既有／內建屬性：{pname}")
            continue
        cmd_args = [
            *global_opts,
            "upsert", "property",
            "--graph", args.graph,
            "--name", pname,
            "--type", p.get("type", "default"),
            "--cardinality", p.get("cardinality", "one"),
        ]
        try:
            run_cli(logseq_bin, cmd_args, args.dry_run)
            created_props += 1
        except RuntimeError as exc:
            err_msg = str(exc)
            if "built-in property" in err_msg or "already exists" in err_msg.lower():
                skipped_props += 1
                print(f"  ⏭️  略過內建／既有屬性：{pname}")
            else:
                raise
    print(f"✅ 強型別屬性完成（新建／更新 {created_props} 個，沿用既有／內建 {skipped_props} 個）")

    created_tags = 0
    for t in tags:
        tname = t["name"]
        tprops = t.get("properties") or []
        cmd_args = [
            *global_opts,
            "upsert", "tag",
            "--graph", args.graph,
            "--name", tname,
        ]
        if tprops:
            cmd_args.extend(["--add-properties", edn_vec(tprops)])
        try:
            run_cli(logseq_bin, cmd_args, args.dry_run)
            created_tags += 1
        except RuntimeError as exc:
            # Fallback: create tag first, then attach properties individually so one incompatible built-in doesn't block the rest
            print(f"  ⚠️  標籤 `{tname}` 批次綁定屬性失敗（{str(exc).splitlines()[-1]}），改逐一綁定...")
            run_cli(logseq_bin, [*global_opts, "upsert", "tag", "--graph", args.graph, "--name", tname], args.dry_run)
            for tp in tprops:
                try:
                    run_cli(
                        logseq_bin,
                        [*global_opts, "upsert", "tag", "--graph", args.graph, "--name", tname, "--add-properties", edn_vec([tp])],
                        args.dry_run,
                    )
                except RuntimeError as sub_exc:
                    print(f"    ⏭️  略過 `{tname}` 無法綁定的屬性 `{tp}`：{str(sub_exc).splitlines()[-1]}")
            created_tags += 1
    print(f"✅ Schema 標籤完成（共處理 {created_tags} 個標籤）")

    if args.init_wiki:
        for page_title, init_blocks in [
            (
                "Wiki Index",
                "- # 🧠 LLM-Wiki 全域知識地圖 (MOC)\n"
                "  - 本頁為 LLM-Wiki 的主題索引入口，所有百科條目皆標記 `Wiki` 標籤（Logseq 2.0 頁面名稱不含 `/`）。\n"
                "- ## 主題分類\n"
                "  - 專業領域\n"
                "  - 系統思考\n"
                "  - 資訊科技\n"
                "  - 閱讀筆記\n"
                "  - 生活觀察\n",
            ),
            (
                "Wiki Log",
                "- # 📜 LLM-Wiki 變更日誌\n"
                "  - 記錄每次資料注入（Ingest）、增量綜合與知識編譯歷程。\n",
            ),
        ]:
            already_has_content = False
            if not args.dry_run:
                try:
                    shown = run_cli(
                        logseq_bin,
                        [*global_opts, "show", "--graph", args.graph, "--page", page_title],
                        dry_run=False,
                        output_json=False,
                    )
                    already_has_content = len(str(shown).strip().splitlines()) > 1
                except Exception:
                    already_has_content = False

            run_cli(
                logseq_bin,
                [*global_opts, "upsert", "page", "--graph", args.graph, "--page", page_title, "--update-tags", '["Wiki"]'],
                args.dry_run,
            )
            if already_has_content:
                print(f"  ⏭️  頁面 `{page_title}` 已有內容，保留不重複寫入。")
            else:
                with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as tf:
                    tf.write(init_blocks)
                    tmp_path = tf.name
                try:
                    run_cli(
                        logseq_bin,
                        [*global_opts, "upsert", "block", "--graph", args.graph, "--target-page", page_title, "--blocks-file", tmp_path],
                        args.dry_run,
                    )
                finally:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
        print("✅ 已初始化 `Wiki Index` 與 `Wiki Log`")

    print("\n🎉 完成！你現在可以在 Logseq 2.0.4 點擊任一標籤（如 Contact、DailyReview、Wiki、Project）直接切換原生 Table 視圖。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
