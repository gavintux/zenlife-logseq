#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Logseq 2.0.4 DB Graph 每日靈感彙整腳本 (對齊 logseq-daily-review/SKILL.md v2.0.0)
- 掃描外部收件匣（預設 ~/logseq/00inbox，不含 _archive/）符合 target_date 的 .md 筆記
- 透過官方 Logseq 2.0.4 CLI (`logseq`) 直接寫入 DB Graph：
  * `logseq upsert tag` 確保 DailySummary 標籤存在
  * `logseq upsert page` 建立或更新 `DailySummary {target_date}` 並綁定 DailySummary 標籤
  * `logseq upsert block --blocks-file` 寫入或增量追加大綱樹（不覆蓋既有區塊）
  * `logseq upsert task --status todo` 建立原生結構化 Task（不在 content 寫 TODO）
- 驗證 DB 寫入成功後，安全封存外部 00inbox/ 原始筆記至 <inbox>/_archive/{YYYY-MM}/
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from datetime import datetime
from pathlib import Path

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "rule")  # rule | openai | ollama
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")


def find_logseq_bin() -> str:
    found = shutil.which("logseq")
    if found:
        return found
    cand = Path.home() / ".local" / "bin" / "logseq"
    if cand.is_file():
        return str(cand)
    raise RuntimeError("找不到 `logseq` CLI，請確認已安裝 Logseq 2.0.4 並加入 PATH。")


def run_logseq(
    logseq_bin: str,
    args: list[str],
    root_dir: str = "",
    output_json: bool = True,
) -> dict | list | str:
    cmd = [logseq_bin]
    if root_dir:
        cmd.extend(["--root-dir", root_dir])
    cmd.extend(args)
    if output_json:
        cmd.extend(["-o", "json"])
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    stdout = proc.stdout.strip()
    if proc.returncode != 0:
        raise RuntimeError(f"logseq CLI error ({proc.returncode}): {' '.join(cmd)}\n{stdout}\n{proc.stderr.strip()}")
    if not output_json:
        return stdout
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


def parse_note_metadata(content: str) -> tuple[dict, str]:
    metadata = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            for line in parts[1].strip().splitlines():
                if ":" in line and not line.lstrip().startswith("-"):
                    k, v = line.split(":", 1)
                    metadata[k.strip()] = v.strip().strip('"').strip("'")
            return metadata, parts[2].strip()
    lines = content.splitlines()
    body_start = 0
    for i, line in enumerate(lines):
        m = re.match(r"^([A-Za-z0-9_\-]+)::\s*(.*)$", line.strip())
        if m:
            metadata[m.group(1).strip()] = m.group(2).strip()
            body_start = i + 1
        elif not line.strip():
            body_start = i + 1
        else:
            break
    return metadata, "\n".join(lines[body_start:]).strip()


def scan_inbox_notes(inbox_path: str, target_date: str, process_all: bool = False) -> list[dict]:
    notes: list[dict] = []
    if not os.path.exists(inbox_path):
        print(f"[提示] 找不到外部收件匣目錄：{inbox_path}")
        return notes

    files = sorted(glob.glob(os.path.join(inbox_path, "*.md")))
    print(f"[掃描] 在 {inbox_path} 根目錄找到 {len(files)} 個 Markdown 檔案（目標日期：{target_date}）。")

    for filepath in files:
        if not os.path.isfile(filepath):
            continue
        filename = os.path.basename(filepath)
        raw_text = Path(filepath).read_text(encoding="utf-8", errors="replace")
        meta, body = parse_note_metadata(raw_text)
        note_date = str(meta.get("created") or meta.get("date") or "")
        file_mtime = datetime.fromtimestamp(os.path.getmtime(filepath)).strftime("%Y-%m-%d")

        if process_all or (target_date in filename) or (target_date in note_date) or (file_mtime == target_date):
            stem = os.path.splitext(filename)[0]
            notes.append({
                "source": "inbox",
                "path": filepath,
                "filename": filename,
                "stem": stem,
                "date": note_date.strip("[]") or file_mtime,
                "content": body if body else raw_text,
            })
            print(f"  -> 納入彙整：{filename}")
    return notes


def build_summary_bullets(notes: list[dict]) -> list[str]:
    bullets: list[str] = []
    for n in notes:
        clean_text = re.sub(r"\s+", " ", n["content"]).strip()
        snippet = (clean_text[:55] + "...") if len(clean_text) > 58 else (clean_text or "（空白內容）")
        category = "生活雜記"
        if any(k in clean_text for k in ("專案", "任務", "會議", "進度", "待辦", "企劃", "研習")):
            category = "專案/任務"
        elif any(k in clean_text for k in ("思維", "原則", "方法", "反思", "察覺", "AI", "Logseq")):
            category = "創意/洞見"
        bullets.append(f"  - **{n['stem']}**（{category}）：{snippet}")
    return bullets


def generate_insights_and_tasks(
    notes: list[dict],
    provider: str = "rule",
    profile_text: str = "",
    style_text: str = "",
) -> tuple[list[str], list[tuple[str, str]]]:
    """回傳 (insights_bullet_lines, [(priority, task_text), ...])。Task 內容不含 TODO 字樣。"""
    if provider == "rule":
        titles = "、".join(n["stem"] for n in notes[:5])
        insights = [
            f"  - **核心主題提煉**：本次共收錄 {len(notes)} 則碎片紀錄（{titles}），建議於晚間復盤聚焦最觸動的 1 件事做深盤。",
            "  - **關聯網絡延伸**：請於 Logseq 檢視並連結至對應專案、領域頁面或 `[[Wiki Index]]` 條目。",
            "  - **SOP／原則沉澱候選**：無（如需 AI 語意整理與專名校準，請透過 Agent 執行 `彙整今日` 或指定 `--provider openai/ollama`）。",
        ]
        tasks = [
            ("high", f"檢視 {notes[0]['date']} 靈感彙整，挑出 1 則最具槓桿的觀察於晚間復盤中深盤並決定下一步"),
        ]
        return insights, tasks

    ideas_text = "\n\n".join(f"### {n['stem']} ({n['date']})\n{n['content']}" for n in notes)
    prompt = f"""你是 Logseq 2.0.4 每日靈感彙整專家。
背景與專名詞表（若有，用於校準語音同音字，不確定標註 [待核對]）：
{profile_text[:1500]}

個人寫作風格基準（對內個人日誌模式：實名留痕、每條 2~4 句白話短段、先講重點、禁用「賦能／抓手／閉環／蒸餾／定錨」等顧問黑話與 AI 排比）：
{style_text[:2500]}

今日碎片筆記：
---
{ideas_text}
---

嚴格輸出以下 JSON（繁體中文、純 JSON 無 markdown code fence）：
{{
  "core_theme": "核心主題提煉（2~4 句白話短段）",
  "connections": "關聯網絡延伸（使用 [[頁面]]）",
  "sop_candidate": "SOP／原則沉澱候選（無則填「無」）",
  "tasks": [
    {{"priority": "high", "content": "具體高槓桿行動（純行動描述，絕不含 TODO/DONE 字樣）"}}
  ]
}}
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
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {OPENAI_API_KEY}"},
        )
        with urllib.request.urlopen(req, timeout=60) as res:
            raw_output = json.loads(res.read().decode("utf-8"))["choices"][0]["message"]["content"]
    elif provider == "ollama":
        req_data = {"model": OLLAMA_MODEL, "prompt": prompt, "stream": False}
        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL}/api/generate",
            data=json.dumps(req_data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=120) as res:
            raw_output = json.loads(res.read().decode("utf-8")).get("response", "")

    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_output.strip())
    parsed = json.loads(cleaned)
    insights = [
        f"  - **核心主題提煉**：{parsed.get('core_theme', '')}",
        f"  - **關聯網絡延伸**：{parsed.get('connections', '')}",
        f"  - **SOP／原則沉澱候選**：{parsed.get('sop_candidate', '無')}",
    ]
    tasks: list[tuple[str, str]] = []
    for t in (parsed.get("tasks") or [])[:3]:
        prio = str(t.get("priority") or "medium").lower()
        if prio not in ("high", "medium", "low"):
            prio = "medium"
        txt = re.sub(r"^(?:TODO|DOING|DONE|LATER|NOW)\s+", "", str(t.get("content") or "").strip(), flags=re.I)
        if txt:
            tasks.append((prio, txt))
    return insights, tasks


def archive_notes(notes: list[dict], target_date: str, archive_root: str) -> None:
    hhmm = datetime.now().strftime("%H%M")
    dest_dir = os.path.join(archive_root, target_date[:7])
    os.makedirs(dest_dir, exist_ok=True)
    for n in notes:
        src = n.get("path")
        if not src or not os.path.exists(src):
            continue
        base = os.path.basename(src)
        dest = os.path.join(dest_dir, base)
        if os.path.exists(dest):
            stem, ext = os.path.splitext(base)
            dest = os.path.join(dest_dir, f"{stem}_{hhmm}{ext}")
        shutil.move(src, dest)
        print(f"[安全封存至 _archive/{target_date[:7]}] {base} -> {os.path.basename(dest)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Logseq 2.0.4 DB Graph 每日靈感彙整腳本 (v2.0.0)")
    parser.add_argument(
        "--graph",
        "-g",
        default=os.getenv("LOGSEQ_GRAPH", ""),
        required=not os.getenv("LOGSEQ_GRAPH"),
        help="Logseq 2.0.4 DB Graph 名稱（或設定環境變數 LOGSEQ_GRAPH）",
    )
    parser.add_argument("--root-dir", default=os.getenv("LOGSEQ_CLI_ROOT_DIR", ""), help="Logseq CLI root-dir（預設 ~/logseq）")
    parser.add_argument(
        "--inbox",
        default=os.getenv("ZENLIFE_INBOX_DIR", str(Path.home() / "logseq" / "00inbox")),
        help="外部收件匣目錄（預設 ~/logseq/00inbox）",
    )
    parser.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"), help="目標日期 YYYY-MM-DD（預設今日）")
    parser.add_argument("--all", action="store_true", help="彙整收件匣根目錄內所有 .md 筆記")
    parser.add_argument("--provider", default=LLM_PROVIDER, choices=["rule", "openai", "ollama"], help="分析模式（預設 rule）")
    parser.add_argument("--dry-run", action="store_true", help="僅掃描與預覽，不寫入 DB 也不移動檔案")
    args = parser.parse_args()

    try:
        datetime.strptime(args.date, "%Y-%m-%d")
    except ValueError:
        print(f"❌ 日期格式錯誤：{args.date}（請使用 YYYY-MM-DD）", file=sys.stderr)
        return 1

    inbox_dir = os.path.abspath(os.path.expanduser(args.inbox))
    archive_root = os.path.join(inbox_dir, "_archive")
    notes = scan_inbox_notes(inbox_dir, target_date=args.date, process_all=args.all)

    if not notes:
        print(f"[完成] {args.date} 暫存收件匣內無符合條件的靈感筆記。")
        return 0

    target_page = f"DailySummary {args.date}"
    hhmm = datetime.now().strftime("%H:%M")

    if args.dry_run:
        print(f"\n🧪 DRY-RUN 完成：將透過 `logseq` CLI 寫入 Graph `{args.graph}` 的頁面 `{target_page}`（共 {len(notes)} 則）")
        print(f"   完成後外部筆記預計封存至：{archive_root}/{args.date[:7]}/")
        return 0

    logseq_bin = find_logseq_bin()

    # Optional personal context from DB
    style_text = ""
    profile_text = ""
    if args.provider != "rule":
        try:
            style_text = str(run_logseq(logseq_bin, ["show", "--graph", args.graph, "--page", "我的寫作風格憲法"], args.root_dir, output_json=False))
        except Exception:
            pass
        try:
            profile_text = str(run_logseq(logseq_bin, ["show", "--graph", args.graph, "--page", "我的簡歷"], args.root_dir, output_json=False))
        except Exception:
            pass

    summary_bullets = build_summary_bullets(notes)
    insights_bullets, tasks = generate_insights_and_tasks(
        notes, provider=args.provider, profile_text=profile_text, style_text=style_text
    )

    # Check if page already has blocks (idempotent batch append)
    existing_blocks = False
    try:
        shown = run_logseq(logseq_bin, ["show", "--graph", args.graph, "--page", target_page], args.root_dir, output_json=False)
        existing_blocks = bool(str(shown).strip())
    except Exception:
        existing_blocks = False

    # 1. Ensure DailySummary tag & page
    run_logseq(logseq_bin, ["upsert", "tag", "--graph", args.graph, "--name", "DailySummary"], args.root_dir)
    run_logseq(
        logseq_bin,
        ["upsert", "page", "--graph", args.graph, "--page", target_page, "--update-tags", '["DailySummary"]'],
        args.root_dir,
    )

    # 2. Build structured blocks markdown for --blocks-file
    if not existing_blocks:
        md_lines = [
            f"- # 📅 {args.date} 每日靈感彙整",
            f"- ## 💡 原始筆記摘要（第 1 批 · {hhmm}）",
            *summary_bullets,
            "- ## 🧠 深度洞察與關聯矩陣",
            *insights_bullets,
            "- ## 🚀 高槓桿建議行動",
        ]
    else:
        md_lines = [
            f"- ## 🔄 補充彙整（{hhmm}）",
            "  - ### 💡 新增筆記摘要",
            *["  " + ln for ln in summary_bullets],
            "  - ### 🧠 新增洞察",
            *["  " + ln for ln in insights_bullets],
        ]

    with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as tf:
        tf.write("\n".join(md_lines) + "\n")
        tmp_blocks_path = tf.name

    try:
        run_logseq(
            logseq_bin,
            ["upsert", "block", "--graph", args.graph, "--target-page", target_page, "--blocks-file", tmp_blocks_path],
            args.root_dir,
        )
    finally:
        if os.path.exists(tmp_blocks_path):
            os.remove(tmp_blocks_path)

    # 3. Create structured tasks via `logseq upsert task` (no TODO marker inside content!)
    for prio, task_content in tasks:
        run_logseq(
            logseq_bin,
            [
                "upsert", "task",
                "--graph", args.graph,
                "--target-page", target_page,
                "--content", task_content,
                "--status", "todo",
                "--priority", prio,
            ],
            args.root_dir,
        )

    # 4. Safe archive external inbox files
    archive_notes(notes, target_date=args.date, archive_root=archive_root)
    print(f"\n✅ 已完成 {args.date} 靈感彙整並寫入 Logseq 2.0.4 DB Graph `{args.graph}` 頁面 `{target_page}`（處理 {len(notes)} 則、建立 {len(tasks)} 項 Task）。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
