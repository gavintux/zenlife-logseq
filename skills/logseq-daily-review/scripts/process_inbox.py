#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Logseq 每日靈感彙整腳本 (對齊 logseq-daily-review/SKILL.md v1.6.0)
- 掃描收件匣（預設 00inbox/）根目錄（不含 _archive/）符合 target_date 的 .md 筆記
- 選用掃描當日 Journal（自動從 logseq/config.edn 偵測格式）含 #inbox / #inbox/spark 之區塊
- 產出或增量追加至 Logseq 命名空間頁面：
  pages/01專案___DailySummaries___{target_date}_Daily_Synthesis.md
- 採用 Logseq 原生頁面屬性（key:: value）與 Tab 縮排大綱（- / TODO）
- 驗證產出非空後，安全封存 00inbox/ 原始筆記至 <inbox>/_archive/{YYYY-MM}/（重名自動加 _HHmm）
- 支援 --graph（相容 --vault）、--date YYYY-MM-DD、--all、--dry-run、--delete
"""

import argparse
import glob
import json
import os
import re
import shutil
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "rule")  # rule | openai | ollama
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def detect_journal_filename(graph_path: Path, target_date: str) -> Path:
    """從 logseq/config.edn 偵測 :journal/file-name-format，預設 yyyy_MM_dd。"""
    fmt = "yyyy_MM_dd"
    config_file = graph_path / "logseq" / "config.edn"
    if config_file.is_file():
        try:
            text = config_file.read_text(encoding="utf-8", errors="replace")
            m = re.search(r':journal/file-name-format\s+"([^"]+)"', text)
            if m:
                fmt = m.group(1).strip()
        except OSError:
            pass
    dt_obj = datetime.strptime(target_date, "%Y-%m-%d")
    py_fmt = (
        fmt.replace("yyyy", "%Y")
        .replace("YYYY", "%Y")
        .replace("MM", "%m")
        .replace("dd", "%d")
        .replace("DD", "%d")
    )
    return graph_path / "journals" / f"{dt_obj.strftime(py_fmt)}.md"


def parse_properties(content: str):
    """解析 YAML frontmatter 或 Logseq key:: value 頁面屬性，回傳 (metadata_dict, body_str)。"""
    metadata = {}
    body = content

    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            yaml_text = parts[1]
            body = parts[2].strip()
            for line in yaml_text.strip().split("\n"):
                if ":" in line and not line.lstrip().startswith("-"):
                    k, v = line.split(":", 1)
                    metadata[k.strip()] = v.strip().strip('"').strip("'")
            return metadata, body

    lines = content.splitlines()
    body_start = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            body_start = i + 1
            continue
        m = re.match(r"^([A-Za-z0-9_\-]+)::\s*(.*)$", stripped)
        if m:
            metadata[m.group(1).strip()] = m.group(2).strip()
            body_start = i + 1
        else:
            break
    body = "\n".join(lines[body_start:]).strip()
    return metadata, body


def scan_inbox_notes(inbox_path: str, target_date: str, process_all: bool = False):
    """僅掃描收件匣根目錄（不含 _archive/）符合目標日期之 .md 檔案。"""
    notes = []
    if not os.path.exists(inbox_path):
        print(f"[提示] 找不到收件匣目錄：{inbox_path}")
        return notes

    files = sorted(glob.glob(os.path.join(inbox_path, "*.md")))
    print(f"[掃描] 在 {inbox_path} 根目錄找到 {len(files)} 個 Markdown 檔案（目標日期：{target_date}）。")

    for filepath in files:
        if not os.path.isfile(filepath):
            continue
        filename = os.path.basename(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            raw_text = f.read()

        meta, body = parse_properties(raw_text)
        note_date = str(meta.get("created") or meta.get("date") or "")
        file_mtime = datetime.fromtimestamp(os.path.getmtime(filepath)).strftime("%Y-%m-%d")

        matches_date = (
            process_all
            or (target_date in filename)
            or (target_date in note_date)
            or (file_mtime == target_date)
        )
        if matches_date:
            stem = os.path.splitext(filename)[0]
            title = meta.get("title") or stem
            notes.append({
                "source": "inbox",
                "path": filepath,
                "filename": filename,
                "stem": stem,
                "title": title,
                "date": note_date.strip("[]") or file_mtime,
                "content": body if body else raw_text,
            })
            print(f"  -> 納入彙整（00inbox）：{filename}")

    return notes


def scan_journal_inbox_blocks(graph_path: Path, target_date: str):
    """選用掃描當日 Logseq Journal 中含 #inbox 或 #inbox/spark 標籤的區塊（不刪除原區塊）。"""
    notes = []
    journal_file = detect_journal_filename(graph_path, target_date)
    if not journal_file.is_file():
        return notes

    lines = journal_file.read_text(encoding="utf-8", errors="replace").splitlines()
    idx = 0
    block_no = 0
    while idx < len(lines):
        line = lines[idx]
        if re.search(r"(^|\s)#inbox(/spark)?(\s|$)", line):
            indent_match = re.match(r"^(\s*)- ", line)
            base_indent = len(indent_match.group(1).expandtabs(2)) if indent_match else 0
            block_lines = [line.strip()]
            idx += 1
            while idx < len(lines):
                nxt = lines[idx]
                if not nxt.strip():
                    idx += 1
                    continue
                nxt_match = re.match(r"^(\s*)- ", nxt)
                if nxt_match:
                    nxt_indent = len(nxt_match.group(1).expandtabs(2))
                    if nxt_indent <= base_indent:
                        break
                block_lines.append(nxt.strip())
                idx += 1
            block_no += 1
            text = "\n".join(block_lines)
            notes.append({
                "source": "journal",
                "path": None,
                "filename": journal_file.name,
                "stem": f"{target_date}#inbox-{block_no}",
                "title": f"Journal {target_date} 隨記 #{block_no}",
                "date": target_date,
                "content": text,
            })
            print(f"  -> 納入彙整（Journal）：{journal_file.name} (#inbox 區塊 #{block_no})")
        else:
            idx += 1

    return notes


def build_summary_table(notes):
    """依標準表格格式產生原始筆記摘要。"""
    rows = [
        "| 原筆記來源 | 分類 | 核心摘要（50字內） | 關鍵標籤 |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for n in notes:
        clean_text = re.sub(r"\s+", " ", n["content"]).strip()
        snippet = (clean_text[:47] + "...") if len(clean_text) > 50 else (clean_text or "（空白內容）")
        snippet = snippet.replace("|", "／")
        category = "生活雜記"
        tag = "#inbox/processed"
        if any(k in clean_text for k in ("專案", "任務", "會議", "進度", "待辦", "企劃", "研習")):
            category = "專案/任務"
            tag = "#project/task"
        elif any(k in clean_text for k in ("思維", "原則", "方法", "反思", "察覺", "AI", "Logseq")):
            category = "創意/洞見"
            tag = "#inbox/spark"
        src_label = f"[[{n['date']}]]（Journal）" if n["source"] == "journal" else n["stem"]
        rows.append(f"| {src_label} | {category} | {snippet} | {tag} |")
    return "\n".join(rows)


def indent_block_multiline(text: str, prefix: str = "\t  ") -> str:
    """讓多行內容（如 Markdown 表格）正確對齊於 Logseq 單一 Outliner 區塊內。"""
    lines = text.splitlines()
    if not lines:
        return ""
    return "\t- " + lines[0] + ("\n" + "\n".join(prefix + ln for ln in lines[1:]) if len(lines) > 1 else "")


def generate_insights_block(notes, provider="rule", profile_path=None, style_guide_path=None):
    """產生深度洞察、SOP 候選與 1~3 項高槓桿 TODO 行動（Logseq Tab 縮排大綱格式）。"""
    if provider == "rule":
        titles = "、".join([n["stem"] for n in notes[:5]])
        return (
            f"\t- **核心主題提煉**：本次共收錄 {len(notes)} 則碎片紀錄（{titles}），建議於晚間復盤聚焦最觸動的 1 件事做深盤。\n"
            f"\t- **關聯網絡延伸**：請於 Logseq 檢視並串聯至對應專案、領域頁面或既有 `[[wiki/index]]` 概念卡片。\n"
            f"\t- **SOP／原則沉澱候選**：無（如需 AI 語意整理與專名校準，請透過 Agent 執行 `彙整今日` 或指定 `--provider openai/ollama`）。\n",
            "\t- TODO **[優先級 - 高]** 檢視上述摘要，挑出 1 則最具槓桿的觀察於晚間 `復盤今日` 中深盤並決定下一步。\n",
        )

    profile_hint = ""
    if profile_path and os.path.exists(profile_path):
        with open(profile_path, "r", encoding="utf-8") as pf:
            profile_hint = pf.read()[:1500]

    style_hint = ""
    if style_guide_path and os.path.exists(style_guide_path):
        with open(style_guide_path, "r", encoding="utf-8") as sf:
            style_hint = sf.read()[:2500]

    ideas_text = "\n\n".join([
        f"### {n['stem']} ({n['date']})\n{n['content']}" for n in notes
    ])
    prompt = f"""你是 Logseq 每日靈感彙整專家（v1.6.0）。
請參考以下背景詞彙（若有）校準語音同音字（不確定請標註 [待核對]）：
{profile_hint}

請遵守以下個人寫作風格基準（若有；套用「對內個人日誌模式」：完整實名留痕、每條主題限 2~4 句白話短段、先講重點、禁用「賦能／抓手／閉環／蒸餾／定錨」等顧問黑話與連續排比）：
{style_hint}

以下是今日碎片筆記：
---
{ideas_text}
---

請嚴格輸出以下兩個區塊（繁體中文、Logseq Tab 縮排大綱格式，不加多餘開場白）：
### INSIGHTS
\t- **核心主題提煉**：...（每條 2~4 句白話短段）
\t- **關聯網絡延伸**：...（使用 [[雙向連結]]）
\t- **SOP／原則沉澱候選**：...（若無填「無」）

### ACTIONS
（限 1~3 項高槓桿行動，格式為 `\t- TODO **[優先級 - 高/中]** ...`）
"""

    raw_output = ""
    if provider == "openai":
        if not OPENAI_API_KEY:
            raise RuntimeError("未設定 OPENAI_API_KEY 環境變數。")
        req_data = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.4,
        }
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(req_data).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {OPENAI_API_KEY}",
            },
        )
        with urllib.request.urlopen(req, timeout=60) as res:
            res_json = json.loads(res.read().decode("utf-8"))
            raw_output = res_json["choices"][0]["message"]["content"]
    elif provider == "ollama":
        req_data = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}
        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL}/api/generate",
            data=json.dumps(req_data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as res:
            res_json = json.loads(res.read().decode("utf-8"))
            raw_output = res_json.get("response", "")

    def normalize_outliner(block: str, is_action: bool = False) -> str:
        out_lines = []
        for raw_ln in block.strip().splitlines():
            s = raw_ln.strip()
            if not s:
                continue
            s = re.sub(r"^-\s*\[\s*\]\s*", "- TODO ", s)
            if not s.startswith("- "):
                s = f"- TODO {s}" if is_action else f"- {s}"
            out_lines.append("\t" + s)
        return "\n".join(out_lines) + "\n"

    if "### ACTIONS" in raw_output:
        part_ins, part_act = raw_output.split("### ACTIONS", 1)
        part_ins = normalize_outliner(part_ins.replace("### INSIGHTS", ""), is_action=False)
        part_act = normalize_outliner(part_act, is_action=True)
        return part_ins, part_act
    return (
        normalize_outliner(raw_output, is_action=False),
        "\t- TODO **[優先級 - 高]** 檢視本次靈感摘要並確認明日最小行動。\n",
    )


def update_logseq_property_counts(existing_text: str, add_count: int, updated_date: str):
    """安全更新既有 Logseq 彙整頁面的頂部屬性（processed-notes-count、run-count、updated）。"""
    lines = existing_text.splitlines()
    prop_end = 0
    for i, ln in enumerate(lines):
        if re.match(r"^[A-Za-z0-9_\-]+::", ln.strip()):
            prop_end = i + 1
        elif ln.strip() == "":
            continue
        else:
            break

    prop_lines = lines[:prop_end]
    rest_lines = lines[prop_end:]
    new_props = []
    run_count = 1
    found_processed = False
    found_run = False
    found_updated = False

    for ln in prop_lines:
        stripped = ln.strip()
        if stripped.startswith(("processed-notes-count::", "processed_notes_count::")):
            old_val = int(re.findall(r"\d+", stripped)[0]) if re.findall(r"\d+", stripped) else 0
            new_props.append(f"processed-notes-count:: {old_val + add_count}")
            found_processed = True
        elif stripped.startswith(("run-count::", "run_count::")):
            old_run = int(re.findall(r"\d+", stripped)[0]) if re.findall(r"\d+", stripped) else 1
            run_count = old_run + 1
            new_props.append(f"run-count:: {run_count}")
            found_run = True
        elif stripped.startswith("updated::"):
            new_props.append(f"updated:: [[{updated_date}]]")
            found_updated = True
        else:
            new_props.append(ln)

    if not found_updated:
        new_props.append(f"updated:: [[{updated_date}]]")
    if not found_processed:
        new_props.append(f"processed-notes-count:: {add_count}")
    if not found_run:
        run_count = 2
        new_props.append(f"run-count:: {run_count}")

    rebuilt = "\n".join(new_props) + "\n" + "\n".join(rest_lines)
    return rebuilt, run_count


def write_or_append_synthesis(pages_dir: str, namespace_prefix: str, notes, target_date: str, table_md: str, insights_md: str, actions_md: str):
    """情境 A 建立新 Logseq 頁面；情境 B 嚴禁覆蓋，採增量追加。"""
    os.makedirs(pages_dir, exist_ok=True)
    prefix = f"{namespace_prefix}___" if namespace_prefix else ""
    output_path = os.path.join(pages_dir, f"{prefix}{target_date}_Daily_Synthesis.md")
    now = datetime.now()
    hhmm = now.strftime("%H:%M")
    today_date = now.strftime("%Y-%m-%d")

    table_block = indent_block_multiline(table_md, prefix="\t  ")

    if not os.path.exists(output_path):
        content = (
            f"categories:: [[Journal]]\n"
            f"type:: [[Daily Summaries]]\n"
            f"created:: [[{target_date}]]\n"
            f"updated:: [[{today_date}]]\n"
            f"description:: {target_date} 每日靈感與語音隨記彙整（共 {len(notes)} 則）\n"
            f"tags:: #review/daily, #inbox/processed\n"
            f"processed-notes-count:: {len(notes)}\n"
            f"run-count:: 1\n\n"
            f"- # 📅 {target_date} 每日靈感彙整\n"
            f"- ## 💡 原始筆記摘要（第 1 批 · {hhmm}）\n"
            f"{table_block}\n"
            f"- ## 🧠 深度洞察與關聯矩陣\n"
            f"{insights_md.rstrip()}\n"
            f"- ## 🚀 高槓桿建議行動（限 1~3 項）\n"
            f"{actions_md.rstrip()}\n"
            f"- #+BEGIN_NOTE\n"
            f"  本摘要由 Logseq Daily Review Agent 自動提煉完成。\n"
            f"  #+END_NOTE\n"
        )
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        return output_path, 1

    with open(output_path, "r", encoding="utf-8") as f:
        existing = f.read()

    updated_doc, batch_num = update_logseq_property_counts(existing, len(notes), today_date)
    nested_table = indent_block_multiline(table_md, prefix="\t\t  ").replace("\t- ", "\t\t- ", 1)
    nested_insights = "\n".join("\t" + ln for ln in insights_md.rstrip().splitlines())
    nested_actions = "\n".join("\t" + ln for ln in actions_md.rstrip().splitlines())

    append_block = (
        f"\n- ## 🔄 第 {batch_num} 批補充彙整（{hhmm}）\n"
        f"\t- ### 💡 新增筆記摘要\n"
        f"{nested_table}\n"
        f"\t- ### 🧠 新增洞察與補充行動\n"
        f"{nested_insights}\n"
        f"{nested_actions}\n"
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(updated_doc.rstrip() + append_block)
    return output_path, batch_num


def archive_notes(notes, target_date: str, archive_root: str, recycle_dir: str, delete_mode: bool = False):
    """僅封存來自 00inbox/ 的實體檔案（Journal 區塊保持原位不移動）。"""
    inbox_notes = [n for n in notes if n.get("source") == "inbox" and n.get("path")]
    if not inbox_notes:
        return

    hhmm = datetime.now().strftime("%H%M")
    if delete_mode:
        dest_dir = recycle_dir
        action_label = "移至資源回收區"
    else:
        dest_dir = os.path.join(archive_root, target_date[:7])
        action_label = f"安全封存至 _archive/{target_date[:7]}"

    os.makedirs(dest_dir, exist_ok=True)
    for n in inbox_notes:
        src = n["path"]
        base = os.path.basename(src)
        dest = os.path.join(dest_dir, base)
        if os.path.exists(dest):
            stem, ext = os.path.splitext(base)
            dest = os.path.join(dest_dir, f"{stem}_{hhmm}{ext}")
        shutil.move(src, dest)
        print(f"[{action_label}] {base} -> {os.path.basename(dest)}")


def main():
    parser = argparse.ArgumentParser(description="Logseq 每日靈感彙整腳本 (v1.6.0)")
    parser.add_argument(
        "--graph",
        "--vault",
        dest="graph",
        default=os.getenv("LOGSEQ_GRAPH", os.getcwd()),
        help="Logseq Graph 根目錄（預設讀取 LOGSEQ_GRAPH 環境變數或當前目錄）",
    )
    parser.add_argument("--inbox", default="00inbox", help="外部收件匣相對路徑（預設 00inbox）")
    parser.add_argument(
        "--namespace",
        default="01專案___DailySummaries",
        help="輸出頁面命名空間前綴（預設 01專案___DailySummaries，寫入 pages/）",
    )
    parser.add_argument("--include-journal", action="store_true", help="一併掃描當日 Journal 含 #inbox / #inbox/spark 區塊")
    parser.add_argument("--profile", default=None, help="選用：個人背景或專名詞表檔案路徑")
    parser.add_argument("--style-guide", default=None, help="選用：個人寫作風格憲法路徑")
    parser.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"), help="目標日期 YYYY-MM-DD（預設今日）")
    parser.add_argument("--all", action="store_true", help="彙整收件匣根目錄內所有 .md 筆記")
    parser.add_argument("--provider", default=LLM_PROVIDER, choices=["rule", "openai", "ollama"], help="分析模式（預設 rule）")
    parser.add_argument("--dry-run", action="store_true", help="僅掃描預覽，不寫入也不移動檔案")
    parser.add_argument("--delete", action="store_true", help="刪除模式：將 00inbox 原始筆記移至 logseq/.recycle（預設安全封存至 _archive）")
    args = parser.parse_args()

    try:
        datetime.strptime(args.date, "%Y-%m-%d")
    except ValueError:
        print(f"❌ 日期格式錯誤：{args.date}（請使用 YYYY-MM-DD）", file=sys.stderr)
        sys.exit(1)

    graph_path = Path(os.path.abspath(os.path.expanduser(args.graph)))
    inbox_dir = os.path.join(str(graph_path), args.inbox)
    archive_root = os.path.join(inbox_dir, "_archive")
    pages_dir = os.path.join(str(graph_path), "pages")
    recycle_dir = os.path.join(str(graph_path), "logseq", ".recycle")

    notes = scan_inbox_notes(inbox_dir, target_date=args.date, process_all=args.all)
    if args.include_journal:
        notes.extend(scan_journal_inbox_blocks(graph_path, args.date))

    if not notes:
        print(f"[完成] {args.date} 暫存收件匣內無符合條件的靈感筆記。")
        return

    prefix = f"{args.namespace}___" if args.namespace else ""
    target_out = os.path.join(pages_dir, f"{prefix}{args.date}_Daily_Synthesis.md")

    if args.dry_run:
        mode_str = "增量追加" if os.path.exists(target_out) else "新建頁面"
        print(f"\n🧪 DRY-RUN 完成：將以「{mode_str}」處理 {len(notes)} 則靈感至 {target_out}")
        print(f"   完成後 00inbox 檔案預計移至：{'logseq/.recycle/' if args.delete else f'{args.inbox}/_archive/{args.date[:7]}/'}")
        return

    default_style = graph_path / "pages" / "02領域___AboutMe___Judgment___我的寫作風格憲法.md"
    style_guide_path = args.style_guide or (str(default_style) if default_style.is_file() else None)
    default_profile = graph_path / "pages" / "02領域___AboutMe___Context___我的簡歷.md"
    profile_path = args.profile or (str(default_profile) if default_profile.is_file() else None)

    table_md = build_summary_table(notes)
    insights_md, actions_md = generate_insights_block(
        notes,
        provider=args.provider,
        profile_path=profile_path,
        style_guide_path=style_guide_path,
    )
    output_path, batch_num = write_or_append_synthesis(
        pages_dir, args.namespace, notes, args.date, table_md, insights_md, actions_md
    )

    if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
        print("❌ 寫入彙整頁面失敗或檔案為空，中止歸檔以保護原始筆記。", file=sys.stderr)
        sys.exit(1)

    archive_notes(notes, target_date=args.date, archive_root=archive_root, recycle_dir=recycle_dir, delete_mode=args.delete)
    print(f"\n✅ 已完成 {args.date} 靈感彙整（第 {batch_num} 批，本次處理 {len(notes)} 則）：{output_path}")


if __name__ == "__main__":
    main()
