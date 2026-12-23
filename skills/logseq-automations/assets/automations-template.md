- # Logseq 2.0.4 Automations 設定檔
  - 本頁（`automations`）為 Logseq 2.0.4 DB Graph 自動化排程的**單一設定來源（Single Source of Truth）**。
  - 在對話中輸入「**啟用｜修改｜停用｜重啟｜start｜restart｜stop｜查看 自動服務**」，AI 會依本頁內容套用至本機 Antigravity 或遠端 Linux 伺服器。
- ## 環境設定
  - **預設執行環境**：本機端 Antigravity
  - **目標 Logseq 2.0.4 DB Graph 名稱**：`MyGraph`
  - **時區（IANA）**：`Asia/Taipei`
  - **本機 Antigravity**：
    - 工作區路徑：`/path/to/your-workspace`
    - Sidecar 設定目錄：`~/.gemini/config/sidecars`
    - 命名規則：`logseq-<id>`
  - **遠端 Linux 伺服器（選用）**：
    - SSH 目標：`user@your-server-ip`
    - 共用執行腳本：`$HOME/bin/run-logseq-job.sh`
    - Prompt 目錄：`$HOME/bin/prompts`
- ## 自動服務清單
  - | 服務名稱 | 啟用時間 | 執行動作 | 狀態 |
    | :--- | :--- | :--- | :--- |
    | 每日資料庫備份 | 每日 03:00 (`0 3 * * *`) | 執行 `logseq graph backup create --graph "MyGraph" --name daily` 建立 SQLite DB 備份 | 啟用 |
    | 導入wiki | 每日 16:00 (`0 16 * * *`) | 掃描 DB 內 `Clipping` 頁面待處理素材，依 `agent.md` 增量編譯至 `Wiki` 標籤條目 | 啟用 |
    | 每日自動匯入名片 | 每日 16:30 (`30 16 * * *`) | 執行 `logseq-import-card`，掃描 `~/logseq/00inbox/cards/` 名片照並寫入 DB `Contact` 頁面 | 啟用 |
    | 每日靈感彙整 | 每日 21:00 (`0 21 * * *`) | 執行 `logseq-daily-review`，彙整今日 `~/logseq/00inbox/` 與 DB `Inbox` 區塊至 `DailySummary YYYY-MM-DD` | 啟用 |
    | 每日復盤 | 每日 21:09 (`9 21 * * *`) | 執行 `logseq-review` 日誌模式，寫入 DB 頁面 `Review YYYY-MM-DD`（Tag `DailyReview`） | 啟用 |
    | 每週復盤 | 每週一 06:00 (`0 6 * * 1`) | 執行 `logseq-review` 週復盤模式，統整過去一週 DB 變更、未完成 Task 與行事曆 | 啟用 |
    | 每月復盤 | 每月 1 日 06:06 (`6 6 1 * *`) | 執行 `logseq-review` 月復盤模式，回顧上月成長、專案進度與目標校準 | 啟用 |
    | 深夜語音補跑 | 每日 23:53 (`53 23 * * *`) | 檢查 `~/logseq/00inbox/` 是否有當日語音筆記，若有才依序執行「彙整今日」與「復盤今日」 | 停用 |
- ## 服務對照表（選填）
  - | 服務名稱 | ID | 遠端執行指令 | 本機 Sidecar ID |
    | :--- | :--- | :--- | :--- |
    | 每日資料庫備份 | `db-backup` | `logseq graph backup create --graph "MyGraph" --name daily` | `logseq-db-backup` |
    | 導入wiki | `import-wiki` | `$HOME/bin/run-logseq-job.sh "import-wiki" "$HOME/bin/prompts/import-wiki.txt"` | `logseq-import-wiki` |
    | 每日自動匯入名片 | `import-cards` | `$HOME/bin/run-logseq-job.sh "import-cards" "$HOME/bin/prompts/import-cards.txt"` | `logseq-import-cards` |
    | 每日靈感彙整 | `daily-summary` | `$HOME/bin/run-logseq-job.sh "daily-summary" "$HOME/bin/prompts/daily-summary.txt"` | `logseq-daily-summary` |
    | 每日復盤 | `daily-review` | `$HOME/bin/run-logseq-job.sh "daily-review" "$HOME/bin/prompts/daily-review.txt"` | `logseq-daily-review` |
    | 每週復盤 | `weekly-review` | `$HOME/bin/run-logseq-job.sh "weekly-review" "$HOME/bin/prompts/weekly-review.txt"` | `logseq-weekly-review` |
    | 每月復盤 | `monthly-review` | `$HOME/bin/run-logseq-job.sh "monthly-review" "$HOME/bin/prompts/monthly-review.txt"` | `logseq-monthly-review` |
    | 深夜語音補跑 | `late-voice-check` | `$HOME/bin/run-late-voice-check.sh` | `logseq-late-voice-check` |
