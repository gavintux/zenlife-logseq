# Logseq 2.0.4 DB Graph 類型對應、強型別屬性與命名空間指南

本檔案協助 Agent 在「不寫死特定 Graph」的前提下，將常見匯入文件類型正確對應到目標 Logseq 2.0.4 DB Graph 既有的 Schema Tags、強型別 Properties 與頁面命名階層。

---

## 1. 常見文件類型 → Schema Tag 與頁面命名參考

實際執行時，一律以 `scripts/inspect_graph.py` 掃描到的**實際 Tags 與 Properties**為準：

| 常見匯入文件類型 | 內容特徵 | 優先對應 Schema Tag | 建議頁面名稱（Logseq 2.0.4 不可含 `/`） |
| :--- | :--- | :--- | :--- |
| **會議記錄** | 議程、主席、與會人員、討論事項、決議 | `Meeting` | `YYYY-MM-DD <會議主題>` |
| **研習資料 / 講座講義** | 講師、課程大綱、研習日期、場次 | `Event` | `YYYY-MM-DD <活動或課程名>` |
| **專案文件 / 計畫書** | 明確目標、期程、預算、里程碑 | `Project` | `<專案名稱>` |
| **外部文章 / 論文 / 公文** | 他人著作、研究報告、簡報、統計表 | `Clipping` | `<文章或文件標題>` |
| **隨手札記 / 心得** | 個人想法、零散草稿、閱讀心得 | `Note` / `Spark` | `<筆記主題>` |

---

## 2. Logseq 2.0.4 CLI 寫入規則（必守）

1. **顯式標籤關聯**：永遠使用 `logseq upsert page --update-tags '["Meeting"]'`（EDN 向量），不在文字內容硬塞 `#Meeting`。
2. **確認標籤已存在**：若欲關聯的標籤尚未出現在 `inspect_graph.py` 報告中，先詢問使用者同意後執行 `logseq upsert tag --graph "<graph>" --name "<Tag>"`。
3. **動態對應屬性 `:ident`**：執行 `logseq upsert page --update-properties '{...}'` 時，鍵名務必對齊 `inspect_graph.py` 查出的真實 `:ident`（例如 `:logseq.property/description` 或 `:user.property/...`）。
4. **結構化區塊寫入**：一律使用 `--blocks-file <path>` 寫入 2 空格階層清單，保留原文標題與條列階層；若文內有明確待辦事項需要追蹤，可於寫入後詢問使用者是否用 `logseq upsert task --status todo` 獨立建任務。
