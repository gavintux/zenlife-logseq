---
name: logseq-daily-review
description: Scan an external inbox folder (00inbox/) and Logseq 2.0.4 DB blocks tagged Inbox/Spark to synthesize daily fleeting notes and voice transcripts into a structured Logseq 2.0.4 DB page (DailySummary YYYY-MM-DD, tagged DailySummary; no '/' in page names) using official logseq CLI (upsert page, upsert block --blocks-file, upsert task --status todo, explicit --update-tags), with proper-noun calibration, semantic synthesis, SOP candidate tagging, 1-3 high-leverage tasks, incremental same-day appending, and safe archiving. 專為 Logseq 2.0.4 DB Graph 打造的每日靈感彙整技能：掃描外部語音收件匣（00inbox/）與 DB 內標記 Inbox/Spark 的區塊，透過官方 logseq CLI 寫入結構化大綱區塊與原生 Task（不在內容硬寫 TODO），並支援同日增量追加與安全封存。當使用者輸入「彙整今日」「整理今日靈感」「整理收件匣」「daily review」時啟用。
version: 2.0.0
triggers:
  - 彙整今日
  - 整理今日靈感
  - daily review
  - 整理收件匣
  - 彙整 [YYYY-MM-DD]
  - 整理 [昨天/前天/指定日期]
---

# 每日靈感彙整 Skill (Logseq 2.0.4 DB Daily Review)

當使用者輸入觸發語句或由 `logseq-review` Skill／排程喚醒時，透過 **Logseq 2.0.4 官方 CLI (`logseq`)** 直接讀寫 SQLite DB Graph（不依賴單向唯讀的 Markdown Mirror），依序執行下列標準作業流程（SOP）。

## 環境與預設參數 (Environment & Defaults)

- **Logseq 2.0.4 Graph 名稱 (`<graph_name>`)**：由使用者指定、環境變數 `LOGSEQ_GRAPH`，或透過 `logseq graph list` 偵測目前使用中的 DB Graph。
- **外部收件匣目錄 (`<inbox_dir>`)**：預設 `~/logseq/00inbox`（可透過環境變數 `ZENLIFE_INBOX_DIR` 或 `--inbox` 覆寫），用於承接 Apple 捷徑語音聽寫與手機快速筆記。
- **DB 內隨記來源（選用）**：同時透過 `logseq list node --graph "<graph_name>" --tags Inbox,Spark -o json` 查詢當日建立或更新的 Inbox／Spark 區塊。
- **輸出頁面與標籤**：
  - 頁面名稱：`DailySummary {target_date}`
  - 顯式標籤：`--update-tags '["DailySummary"]'`（確保 `DailySummary` 標籤存在，不存在先 `logseq upsert tag --name "DailySummary"`）。
- **選用個人脈絡與風格頁（從 DB 讀取）**：
  - `logseq show --graph "<graph_name>" --page "我的寫作風格憲法"`
  - `logseq show --graph "<graph_name>" --page "我的簡歷"`

## 執行流程 (Workflow)

### 步驟 0：解析目標日期 (Date Resolution)
1. 將使用者輸入（如 `彙整 2026-12-23`、`整理昨天`）解析為 `YYYY-MM-DD` 作為 `target_date`（預設今日）。
2. 確認目標 Graph 名稱（必要時先執行 `logseq graph list`）。

### 步驟 1：掃描與前置檢查 (Scan & Verify)
1. 掃描外部收件匣 `<inbox_dir>` 根目錄（排除 `_archive/` 與 `cards/`）符合 `target_date` 的 `.md` 筆記。
2. 透過 `logseq list node --graph "<graph_name>" --tags Inbox,Spark -o json` 檢查 DB 內當日是否有待彙整區塊（選用）。
3. **空值防呆**：若兩邊皆無符合 `target_date` 的靈感內容，直接回報「`{target_date}` 暫存收件匣內無符合條件的靈感筆記」並終止流程。

### 步驟 2：專名校準、語意分析與白話提煉
先透過 `logseq show` 讀取《我的寫作風格憲法》與《我的簡歷》（若存在）：
1. **專名與人名校準**：優先對齊 DB 內既有頁面名稱（`logseq list page`）與簡歷專名詞表；同音疑義加註 `[待核對]`。
2. **類型分類**：歸類為【專案/任務】、【知識/概念】、【創意/洞見】或【生活雜記】。
3. **跨筆記關聯**：以 `[[頁面名稱]]` 連結 DB 內既有概念與專案。
4. **SOP 候選標註**：標註具備可重複使用價值的洞察，供晚間 `logseq-review` 承接。
5. **白話風格對齊**：每條核心主題限 **2～4 句白話短段**、先講重點，禁用「賦能、抓手、閉環、蒸餾、定錨」等顧問黑話與 AI 排比。
6. **1～3 項高槓桿行動（嚴守 Logseq 2.0 Task 規範）**：
   - **禁止**在區塊文字內手寫 `TODO` / `DONE`。
   - 一律透過 `logseq upsert task --graph "<graph_name>" --target-page "DailySummary {target_date}" --content "<行動內容>" --status todo --priority high|medium` 建立結構化 Task！

### 步驟 3：透過 `logseq` CLI 寫入或增量追加至 DB Graph

1. **確保標籤與頁面存在**：
   ```bash
   logseq upsert tag --graph "<graph_name>" --name "DailySummary"
   logseq upsert page --graph "<graph_name>" --page "DailySummary {target_date}" --update-tags '["DailySummary"]'
   ```
2. **檢查是否為當日第 2 批以上（Idempotency）**：
   - 執行 `logseq show --graph "<graph_name>" --page "DailySummary {target_date}" -o json`。
   - **首次建立（Batch #1）**：將完整大綱樹寫入暫存檔後執行 `logseq upsert block --graph "<graph_name>" --target-page "DailySummary {target_date}" --blocks-file /tmp/daily_synthesis.md`。
   - **同日增量追加（Batch #N）**：嚴禁刪除既有區塊，直接以 `--blocks-file` 追加 `- ## 🔄 第 N 批補充彙整（HH:mm）` 子樹至頁面末尾。
3. **建立高槓桿行動任務**：逐條執行 `logseq upsert task --graph "<graph_name>" --target-page "DailySummary {target_date}" --content "..." --status todo --priority high`。

* **結構化大綱區塊範本（供 `--blocks-file` 使用）**：
```markdown
- # 📅 {target_date} 每日靈感彙整
- ## 💡 原始筆記摘要（第 1 批 · HH:mm）
  - **來源 1**：{分類} — {50字內核心摘要}
  - **來源 2**：{分類} — {50字內核心摘要}
- ## 🧠 深度洞察與關聯矩陣
  - **核心主題提煉**：{2~4 句白話短段，先講重點、去顧問黑話}
  - **關聯網絡延伸**：{連結至 DB 既有 [[頁面]] 或 [[Wiki Index]]}
  - **SOP／原則沉澱候選**：{值得標準化或寫入既有規則頁的洞見；若無填「無」}
- ## 🚀 高槓桿建議行動（由 `logseq upsert task` 附加於下方）
```

### 步驟 4：安全歸檔外部收件匣檔案 (Safe Archive)
1. 驗證 DB 寫入成功（`logseq show --page "DailySummary {target_date}"` 有回傳內容）。
2. 僅將 `<inbox_dir>` 內的外部原始 `.md` 移至 `<inbox_dir>/_archive/{YYYY-MM}/`（重名自動附加 `_HHmm`）；DB 內的 Inbox 區塊保留不刪除（可選移除 `Inbox` 標籤）。
3. 回報本次彙整摘要與建立的 Task 清單。

## 獨立 CLI 腳本（選用）

```bash
python3 <skill_dir>/scripts/process_inbox.py \
  --graph "<graph_name>" \
  --inbox "$HOME/logseq/00inbox" \
  --date YYYY-MM-DD \
  --dry-run
```
