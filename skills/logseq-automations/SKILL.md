---
name: logseq-automations
description: Manage scheduled Logseq 2.0.4 DB Graph automations from a single DB page source of truth (`automations` page tagged `Rules`, read/written via official `logseq` CLI), supporting both local Antigravity Automations (sidecar.json) and remote Linux servers (SSH + crontab with backup and managed block markers), including scheduled `logseq graph backup create`, first-time auto-bootstrap, and anti-duplicate guards. 依據 Logseq 2.0.4 DB Graph 內的 `automations` 頁面（服務名稱、啟用時間、執行動作）統一管理排程自動服務，支援「本機端 Antigravity Automations」或「遠端 Linux 伺服器（crontab）」，內建定期 `logseq graph backup create` 資料庫備份、crontab 備份納管與跨端防重複提醒。當使用者說「初始化自動服務」「啟用自動服務」「修改自動服務」「停用自動服務」「重啟自動服務」「查看自動服務」「start 自動服務」「restart 自動服務」「stop 自動服務」「同步 automations」「切換自動服務環境」時啟用。
version: 2.0.0
triggers:
  - 初始化自動服務
  - 啟用自動服務
  - 修改自動服務
  - 停用自動服務
  - 重啟自動服務
  - 查看自動服務
  - start 自動服務
  - restart 自動服務
  - stop 自動服務
  - 同步 automations
---

# Logseq 2.0.4 Automations（自動化排程總控技能 · DB Graph 版）

本技能以 Logseq 2.0.4 DB Graph 內的 **`automations`** 頁面（透過 `logseq show --graph "<graph_name>" --page "automations"` 讀取，掛載 `Rules` 標籤）作為**單一設定來源（Single Source of Truth）**，依據每筆服務的「**服務名稱**、**啟用時間**、**執行動作**」，將排程同步並操作於：
- **本機端 Antigravity Automations**（`~/.gemini/config/sidecars/<sidecar-id>/sidecar.json`）
- **遠端 Linux 伺服器**（SSH + `crontab`）

---

## 執行流程（Workflow）

### 步驟 0：首次使用自動建置（First-Time Auto-Bootstrap）
當使用者說「**初始化自動服務**」，或 `logseq show --graph "<graph_name>" --page "automations"` 尚未建立時（**絕不覆蓋既有設定**）：
1. 呼叫 `logseq upsert tag --graph "<graph_name>" --name "Rules"` 與 `logseq upsert page --graph "<graph_name>" --page "automations" --update-tags '["Rules"]'`。
2. 透過 `logseq upsert block --graph "<graph_name>" --target-page "automations" --blocks-file "<skill_dir>/assets/automations-template.md"` 寫入初始排程清單（含每日 `logseq graph backup create` 資料庫備份、導入 wiki、匯入名片、每日靈感彙整與日／週／月復盤）。
3. 詢問使用者 3 個簡短設定：預設執行環境（本機 Antigravity／遠端 Linux）、時區（如 `Asia/Taipei`）、目標 Graph 名稱（如 `MyGraph`）與選用 SSH 目標，並同步更新至 `automations` 頁面。

### 步驟 1：解析意圖、目標環境與服務範圍
- 解析動作（`start`/`modify`/`stop`/`restart`/`status`）、目標環境（未指定時以 `ask_question` 詢問）與服務範圍。

### 步驟 2：從 DB 讀取並驗證 `automations` 頁面
- 透過 `logseq show --graph "<graph_name>" --page "automations"` 讀取環境設定、自動服務清單與服務對照表。
- 驗證每筆服務皆含有效名稱、5 欄 cron（或自然語言自動換算）與執行動作。

### 步驟 3：同步更新 `automations` 頁面（若有變更）
- 透過 `logseq upsert block` 更新對應設定區塊，確保 DB 內 `automations` 頁面永遠是單一真理來源。

### 步驟 4：防重複執行提醒與變更預覽
- 提醒本機與遠端避免對同一個已啟用 RTC Sync 的 DB Graph 重複排程同一任務，並呈現受影響服務與 Cron 摘要待確認。

### 步驟 5：載入對應手冊執行
- **本機端 Antigravity**：讀取 [references/local-antigravity.md](./references/local-antigravity.md)（更新 `sidecar.json`，保留既有 `agent_permissions`，嚴禁修改 `user_config.json`，提供 `[Open Automations Dashboard](sidecar://dashboard)`）。
- **遠端 Linux 伺服器**：讀取 [references/remote-linux.md](./references/remote-linux.md)（修改 `crontab` 前強制備份、僅操作 `# >>> LOGSEQ-AUTOMATIONS-BEGIN >>>` 受控區塊、保護既有遠端 Prompt、使用非互動 SSH）。

### 步驟 6：驗證與表格回報
以簡潔表格回報所有受影響服務之名稱、ID、排程時間（含時區）、狀態與驗證結果。
