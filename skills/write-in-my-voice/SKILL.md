---
name: write-in-my-voice
description: Write and refine articles in the user's authentic personal voice using their Logseq 2.0.4 DB Graph living style constitution (pages `我的寫作風格憲法`, `我的決策原則`, `我的簡歷`, `我的個性` tagged `AboutMe`, read/written via official `logseq` CLI) through a "Draft -> 6-Point Self-Gap Audit -> Rewritten V2" workflow, with automatic first-time AboutMe bootstrap, public social posts (with de-identification risk protection), private daily journal entries written directly into today's Logseq 2.0.4 Journal via `logseq upsert block`, long-form essays, and final-draft gap writeback. 專為 Logseq 2.0.4 DB Graph 打造的個人風格寫作與差距審計技能：透過官方 logseq CLI 讀寫 AboutMe 4 份基準頁，支援「初稿 → 6 項審計 → 二稿」流程、社群短文自動去識別化、對內日誌一鍵寫入今日 Journal，以及定稿差距回寫持續演化文風。當使用者提到「初始化個人寫作基準」「建立 AboutMe 基準檔」「幫我寫社群短文」「寫臉書／Threads 貼文」「用我的風格寫」「幫我改寫／潤飾這篇」「幫我寫日誌」「寫入今天日誌」「記錄這件事進日記」「這是定稿」「幫我回寫風格憲法」「差距分析優化文章」時啟用。
version: 2.0.0
---

# Write In My Voice（個人風格寫作與差距審計技能 · Logseq 2.0.4 DB 版）

將使用者的真實生活片段、工作觀察或閱讀心得，轉化為**去 AI 味、講誠、白話、明快且貼近個人真實語氣**的文章，並透過「定稿差距回寫」讓寫作風格隨時間持續對齊本人。所有個人基準皆透過 **Logseq 2.0.4 官方 CLI (`logseq`)** 直接讀寫 DB Graph。

---

## 第一步：從 Logseq 2.0.4 DB 載入個人基準（每次必讀）

```bash
logseq show --graph "<graph_name>" --page "我的寫作風格憲法"
logseq show --graph "<graph_name>" --page "我的決策原則"
logseq show --graph "<graph_name>" --page "我的簡歷"
logseq show --graph "<graph_name>" --page "我的個性"
```

### 首次使用自動建置引導（First-Time Auto-Bootstrap）

當使用者輸入「**初始化個人寫作基準**」／「**建立 AboutMe 基準檔**」，或偵測到 `我的寫作風格憲法` 尚未建立時（**絕不覆蓋已存在的個人頁面**；Logseq 2.0.4 頁面名稱不可含 `/`）：

1. 確保 `AboutMe` 標籤存在：`logseq upsert tag --graph "<graph_name>" --name "AboutMe"`。
2. 從本技能 `assets/` 的 4 份區塊範本，分別建立缺少的 DB 頁面並寫入區塊：
   ```bash
   logseq upsert page --graph "<graph_name>" --page "我的寫作風格憲法" --update-tags '["AboutMe"]'
   logseq upsert block --graph "<graph_name>" --target-page "我的寫作風格憲法" --blocks-file "<skill_dir>/assets/我的寫作風格憲法-範本.md"
   ```
   （其餘 3 頁 `我的決策原則`、`我的簡歷`、`我的個性` 同理處理）
3. 進行 3 個簡短提問（最討厭的語氣、目前角色與關注主題、語音常錯的 3～5 個專名），依回答透過 `logseq upsert block` 補寫進對應頁面。

---

## 第二步：判斷任務模式

### 模式 A｜對外社群短文（預設模式，250～500 字）
* 手機短段留白、一篇只講一件事、反社群小編油膩味。
* **風險防護（去識別化）**：涉及進行中爭議、未結案案件或敏感內部事務時，主動提醒風險並去識別化。

### 模式 B｜對內個人日誌（實名留痕模式，150～300 字）
* 完整保留真實人名、組織、職稱與脈絡，語氣精煉平實。
* **寫入 Logseq 2.0.4 今日 Journal（免猜日期檔名！）**：
  - 在 Logseq 2.0.4 CLI 中，`logseq upsert block` 在**未指定 `--target-page` 時預設直接寫入「今日 Journal」**！
  ```bash
  # 將整理好的實名日誌（2 空格階層清單）寫入暫存檔並直寫今日 Journal
  logseq upsert block --graph "<graph_name>" --blocks-file /tmp/daily_journal_entry.md
  ```
  - 若使用者指定補寫特定日期的 Journal，先以 `logseq list page --graph "<graph_name>" --journal-only --limit 14` 查出該日期的實際 Journal 頁面名稱，再帶入 `--target-page "<Journal名稱>"`。

### 模式 C｜長文、公開信或專欄（800 字以上）
* 依「直球破題 → 破除迷思 → 核心心法 → 真實拆解與低門檻起步 → 輕快收尾」展開。

### 模式 D｜定稿差距回寫（風格演化飛輪）
1. 逐字對照「AI 第二版」與「使用者定稿」，收斂為 **1～2 條精準新規則**。
2. 透過 `logseq upsert block --graph "<graph_name>" --target-page "我的寫作風格憲法"` 追加新規則與版本演進紀錄。
3. 回傳提煉摘要＋可直接複製的最終定稿。

---

## 第三步：標準產文與 6 項差距審計流程（模式 A／C 必跑）

1. 防編造確認 → 2. 草擬初稿 → 3. 對照 6 項審計表誠實抓差距 → 4. 改寫二稿。
- 預設精簡交付：「第二版（建議發文稿）」＋「本次修正重點（3 條以內）」。
- 核心紅線：絕不說謊杜撰、脈絡隱性化、務實去渲染、禁用顧問黑話（「賦能、抓手、閉環、定錨」）與 AI 排比／小編話術。
