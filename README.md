# zenLife for Logseq (`gavintux/zenlife-logseq`)

> A curated collection of **8 Agent Skills** and **starter Logseq Templates & Queries** for **Logseq (Markdown Graph)** workflows — multi-format file importing into outliner blocks, business card CRM with Datalog Queries, wikilink expansion, daily inbox synthesis, low-entropy periodic reviews, authentic personal-voice writing with self-gap auditing, publication-grade Excalidraw visual thinking diagrams natively integrated with Logseq `/Draw` (`draws/*.excalidraw`), and unified scheduled automation management (`pages/automations.md` for local Antigravity or remote Linux crontab).
>
> 一套專為 **Logseq（Markdown Graph）** 知識圖譜打造的 AI Agent Skills 與開箱範本／查詢集合，完整適配 Logseq 原生大綱區塊（Tab 縮排 `- `）、頁面屬性（`key:: value`）、命名空間編碼（`pages/A___B.md`）、`TODO`/`DONE` 任務關鍵字、原生 `/Draw` Excalidraw 畫板（`draws/*.excalidraw`）與 Datalog Queries，遵循 [Agent Skills](https://agentskills.io/) 開放標準，相容 Antigravity、Claude Code、Gemini CLI、Cursor 等 AI 工具。

**快速導覽**：[關於 zenLife](#關於-zenlife-about-zenlife) · [Logseq 原生適配亮點](#logseq-原生適配設計亮點) · [新手 5 步驟無痛安裝](#新手-5-步驟無痛安裝與設定-getting-started) · [收錄 8 個 Skills 一覽](#收錄-8-個-skills-一覽-included-skills) · [各 Skill 快速使用指南](#各-skill-快速使用指南-quick-start) · [建議 Graph 結構](#客製化與建議-logseq-graph-結構-customization) · [開箱範本與 Queries](#初學者開箱範本與-queries-starter-templates--queries) · [推薦 Logseq 外掛](#推薦搭配的-logseq-外掛程式-recommended-logseq-plugins) · [推薦延伸 Skills](#推薦搭配的其他-skills-recommended-companion-skills) · [升級與更新指南](#既有使用者升級與版本更新指南-upgrading)

---

## 關於 zenLife (About zenLife)

> **zenLife：記憶交給系統，當下留給自己。**
>
> *zenLife — Entrust memory to the system. Keep the present for yourself.*

我打造了一個叫 **zenLife** 的系統，核心很簡單：**記憶交給系統，當下留給自己。**

生活中任何想法、感受、見聞與人脈，我隨手餵給它；它會在我定好的時間裡，依我規劃的規格自動整理、彙整與復盤，像有機體一樣隨時間慢慢長厚。腦袋空出來了，人就能專注在眼前的思考、判斷與選擇，表裏如一，也更有底氣面對未來的變化。

### 理念核心

- **心法｜空才能載萬物**：不把人腦當硬碟，把記憶卸給系統，還自己一片清明當下。
- **運作｜依三道而行**：
  - **天道（時序節律）**：依定時自動化代謝、整理、復盤，不靠意志力硬撐。
  - **地道（厚載化育）**：系統承接日常一切碎片，沉澱為隨手可取用的養分與底氣。
  - **人道（表裏如一）**：不虛假、不內耗，專心活在當下，真誠面對每一個人事物與選擇。

---

## Logseq 原生適配設計亮點

相較於傳統資料夾式 Markdown 工具，本專案從底層完整重構以契合 **Logseq Markdown Graph** 哲學：

| 維度 | Logseq 原生實作方式 |
| :--- | :--- |
| **頁面與命名空間** | 扁平存放於 `pages/`，透過 Logseq 原生 `___` 編碼命名空間（如 `pages/02領域___人脈名片___王大明.md` → `[[02領域/人脈名片/王大明]]`） |
| **頁面屬性** | 採用頂部 `key:: value` 語法（不使用 YAML `---`）；日期統一為 `[[YYYY-MM-DD]]` 自動連回 Journal；名片職稱採用 `job-title::` **避開 Logseq 保留屬性 `title::` 覆寫頁面名稱的經典地雷** |
| **大綱與任務** | 全程輸出 Tab 縮排 Outliner 區塊（`- ` / `\t- `）、`TODO`/`DONE` 任務關鍵字、`collapsed:: true` 折疊區塊與 `#+BEGIN_TIP`/`#+BEGIN_NOTE` 提示框 |
| **動態資料庫視圖** | 以 Logseq 原生 Simple Queries（`{{query ...}}`）與 Advanced Datalog Queries（`#+BEGIN_QUERY ... #+END_QUERY`）提供表格視圖，免第三方外掛即可篩選名片、復盤、Wiki 與專案 |
| **視覺思考圖表** | 深度整合 Logseq **內建 Excalidraw（`/Draw`）**，四顆 Python 排版引擎預設直接輸出 `.excalidraw` 至 `draws/`，於任何頁面寫入 `[[draws/主題.mindmap.excalidraw]]` 即可頁內渲染編輯（免外掛！） |
| **收件匣雜訊隔離** | 外部語音／名片收件匣置於 `00inbox/` 並透過 `logseq/config.edn` `:hidden` 隱藏，避免原始語音稿污染圖譜；同時支援直接掃描當日 Journal 含 `#inbox` / `#inbox/spark` 的區塊 |

---

## 新手 5 步驟無痛安裝與設定 (Getting Started)

如果你是第一次使用 **Logseq + AI Agent**，照著以下 **5 個步驟由上而下**完成，大約 10–15 分鐘即可建立可運作的第二大腦工作流。

### 步驟 1：安裝基礎軟體並建立 Logseq Markdown Graph
1. **安裝 [Logseq](https://logseq.com/)**，開啟後建立一個本機 Markdown 圖譜資料夾（Graph，例如 `~/Logseq/MyGraph`）。
2. **安裝 AI 工具**：安裝 **Antigravity**（或 Claude Code、Gemini CLI、Cursor 等支援 Agent Skills 的工具），並**以你的 Logseq Graph 資料夾作為工作區開啟**。
3. **確認本機環境**：開啟終端機輸入以下指令，確認已安裝 **Python 3.9+** 與 **Node.js 18+**（供腳本與 `npx skills` CLI 使用）：
   ```bash
   python3 --version   # 需 >= 3.9
   node --version      # 需 >= 18.0
   ```

---

### 步驟 2：首次使用 Logseq 必做基礎設定（`logseq/config.edn`）

> [!IMPORTANT]
> 建議在開始建立頁面與執行 Skills 之前，先開啟 Graph 內的 **`logseq/config.edn`**（或在 Logseq 設定 → Edit `config.edn`），核對以下關鍵設定（完整片段可參考 [`templates/logseq-config-snippet.edn`](./templates/logseq-config-snippet.edn)）：

```clojure
{
 ;; 1. 統一採用 ISO 日期格式，讓 [[YYYY-MM-DD]] 與所有 Skills 完全對齊
 :journal/page-title-format "yyyy-MM-dd"
 :journal/file-name-format "yyyy_MM_dd"

 ;; 2. 使用 TODO / DOING / DONE 任務關鍵字
 :preferred-workflow :todo

 ;; 3. 每日 Journal 自動套用「Daily Note」範本（需先於步驟 5 複製範本至 pages/）
 :default-templates
 {:journals "Daily Note"}

 ;; 4. 隱藏外部暫存收件匣與 AI 技能目錄，避免原始語音雜訊污染圖譜索引
 :hidden ["00inbox" ".agents" ".venv"]
}
```

> **版本備份建議**：搭配 Logseq Sync、iCloud Drive、Syncthing 或 Git 定期備份整個 Graph，讓 AI Agent 協作更有安全感。

---

### 步驟 3：初始化 Graph 目錄與 LLM-Wiki 第二大腦架構

在 Antigravity（或你使用的 AI 工具）開啟你的 Logseq Graph 後，將以下 Prompt 完整貼給 Agent 執行，一鍵建立 Logseq 標準目錄、`agent.md` 權限規範與 `wiki/` 命名空間骨架：

```text
實作符合 Karpathy LLM-Wiki (https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) 理念的第二大腦系統，並完整適配 Logseq Markdown Graph 目錄與命名空間（___ 編碼）架構。

請依照以下具體步驟逐步引導我完成初始化：

【步驟 1：建立完整 Logseq Graph 目錄結構】
請檢查並在目前 Graph 根目錄下建立以下標準目錄架構（若目錄已存在則保留，僅補齊缺失部分）：
- journals/
- pages/
- assets/cards/
- draws/
- 00inbox/
- 00inbox/cards/
- 00inbox/_archive/

【步驟 2：建立核心規格檔 agent.md】
在 Graph 根目錄建立包含完整運作規則的 agent.md，明確規範以下核心原則：
1. 目錄與命名空間權限邊界：
   - 「讀寫區」：僅限 pages/wiki___*.md（包含 wiki___index.md、wiki___log.md、wiki___概念___*、wiki___綜合___*）。Agent 的所有百科生成、改寫與索引更新皆發生在此。
   - 「受質輸入區（Ingest Sources）」：00inbox/、pages/03資料___raw___*、pages/03資料___Clippings___*、journals/、其他個人 pages/。
   - 「嚴格唯讀」：pages/03資料___raw___* 與 pages/03資料___Clippings___* 保存原始文本，Agent 絕不修改或覆寫。01專案/ 與 02領域/ 命名空間除非我明確指示，否則不隨意變更。
2. Logseq 原生格式規範：
   - 所有頁面頂部採用 Logseq 原生 key:: value 屬性（不使用 YAML ---）；日期採 [[YYYY-MM-DD]]；多值採逗號分隔 [[雙向連結]]。
   - 內文一律採用 Tab 縮排 Outliner 區塊（- / \t- ），待辦使用 TODO / DONE，禁止使用 title:: 覆寫頁面顯示名稱。
   - 檔案存放於扁平 pages/，命名空間 `/` 以 `___` 編碼（例如 [[wiki/概念/第一性原理]] -> pages/wiki___概念___第一性原理.md）。
3. 知識注入（Ingest）規範：
   - 拒絕全文搬運：提煉核心定義、邏輯架構與概念本質，濃縮比率維持在原文 10%～25%。
   - 增量綜合（Incremental Synthesis）：先比對 pages/wiki___* 既有條目；若存在則增量整合，嚴禁無預警覆蓋舊脈絡。
   - 衝突避讓：若 pages/ 已有同名個人筆記，以個人頁面優先，wiki/ 應以 [[雙向連結]] 引用。
   - 溯源規範：所有 wiki 條目頂部屬性必含 sources::（指向來源頁面的雙向連結）、updated:: [[YYYY-MM-DD]] 與 categories:: [[Wiki]]。

【步驟 3：初始化 wiki/ 基礎頁面】
在 pages/ 下建立初始骨架（採 Logseq 屬性與大綱格式）：
1. pages/wiki___index.md（[[wiki/index]]）：作為全域知識地圖（MOC），建立主題分類架構並保留動態條目索引區。
2. pages/wiki___log.md（[[wiki/log]]）：建立變更日誌格式（包含日期、操作類型、來源頁面、新增/更新之 Wiki 條目摘要）。

請確認以上架構，並從「步驟 1：建立完整 Logseq Graph 目錄結構」開始執行。從現在起，每一次互動皆受此 agent.md 規範約束。
```

---

### 步驟 4：安裝本倉庫的 8 個 Skills

你可以選擇**方式 A（對 AI 說話安裝，最適合新手）**或**方式 B（終端機一鍵指令）**：

#### 方式 A：在 Antigravity Agent 中透過 `find-skills` 安裝（推薦新手）
1. 先安裝搜尋與下載幫手 `find-skills`，在 Agent 對話框中輸入：
   ```text
   到 skills.sh 網站幫我下載 find-skills (到目前資料夾)
   ```
   > 亦可於終端機直接安裝：`npx skills add vercel-labs/skills@find-skills`
2. 接著在對話框中輸入：
   ```text
   幫我從 gavintux/zenlife-logseq 安裝全部 8 個 Logseq skills 到目前資料夾
   ```

#### 方式 B：透過終端機 [Skills CLI (`npx skills`)](https://skills.sh/) 一鍵安裝
在你的 Logseq Graph 資料夾內開啟終端機執行：
```bash
# 1. 列出本倉庫所有可用 Skills
npx skills add gavintux/zenlife-logseq --list

# 2. 互動式安裝本倉庫 Skills（可一次全選安裝到目前專案）
npx skills add gavintux/zenlife-logseq

# 3. 或全域安裝單一 Skill（範例）
npx skills add gavintux/zenlife-logseq --skill logseq-file-importer -g
npx skills add gavintux/zenlife-logseq --skill logseq-import-card -g
npx skills add gavintux/zenlife-logseq --skill logseq-wikilink-expander -g
npx skills add gavintux/zenlife-logseq --skill logseq-daily-review -g
npx skills add gavintux/zenlife-logseq --skill logseq-review -g
npx skills add gavintux/zenlife-logseq --skill write-in-my-voice -g
npx skills add gavintux/zenlife-logseq --skill logseq-thinking-diagrams -g
npx skills add gavintux/zenlife-logseq --skill logseq-automations -g
```

---

### 步驟 5：建立個人寫作基準、匯入開箱範本並驗證

1. **一鍵建立 `AboutMe` 個人基準頁（推薦，免手動複製）**：
   安裝完成後，直接在 Agent 對話框中輸入：
   ```text
   幫我初始化個人寫作基準
   ```
   `write-in-my-voice` 會自動從隨附範本在 `pages/` 建立以下 4 份 Logseq 活文件頁面（已存在則保留不覆蓋），並透過 3 個簡短提問協助你填入個人基準：
   - `pages/02領域___AboutMe___Judgment___我的寫作風格憲法.md`（必備，三技能共用語氣基準）
   - `pages/02領域___AboutMe___Judgment___我的決策原則.md`（目標函數、溝通界線與去識別化紅線）
   - `pages/02領域___AboutMe___Context___我的簡歷.md`（背景摘要與語音轉寫常用專名詞表）
   - `pages/02領域___AboutMe___Context___我的個性.md`（性格優勢與 AI 互動偏好）
2. **匯入初學者開箱範本與 Queries（推薦）**：
   將本倉庫 [`templates/`](./templates/) 內的 `.md` 範本與 `Queries/` 複製到你 Graph 的 `pages/`（建議以命名空間前綴如 `Templates___`、`Queries___` 存放，複製後在 Logseq 內按下 `/template` 即可立即召喚使用！）：
   ```bash
   # 範例：將開箱範本以 Templates/ 命名空間複製至你的 Graph pages/（不覆蓋既有檔案）
   for f in templates/*.md; do cp -n "$f" "/path/to/YourGraph/pages/Templates___$(basename "$f")"; done
   for f in templates/Input/*.md; do cp -n "$f" "/path/to/YourGraph/pages/Templates___Input___$(basename "$f")"; done
   for f in templates/Queries/*.md; do cp -n "$f" "/path/to/YourGraph/pages/Queries___$(basename "$f")"; done
   ```
3. **驗證安裝成功（挑一句試試看）**：
   - 在 `00inbox/` 隨手寫一篇今天的小筆記（或在今日 Journal 寫一個帶 `#inbox` 的區塊），對 Agent 說：`彙整今日`
   - 丟幾句今天發生的事給 Agent，說：`幫我用我的風格寫一篇社群短文`
   - 晚間對 Agent 說：`復盤今日`
   - 挑一篇頁面對 Agent 說：`幫我把 @pages/某篇筆記.md 畫成心智圖`（產出至 `draws/`，直接用 `[[draws/...]]` 嵌入 Logseq！）
   - 想把日常彙整與復盤交給排程自動跑，對 Agent 說：`初始化自動服務`（建立 `pages/automations.md` 並選擇本機 Antigravity 或遠端 Linux 伺服器）

---

## 收錄 8 個 Skills 一覽 (Included Skills)

| Skill | 功能簡介 | 主要特色 | 適用情境 |
| :--- | :--- | :--- | :--- |
| **[`logseq-file-importer`](./skills/logseq-file-importer/SKILL.md)** | 外部文件／資料夾轉檔匯入 Logseq | 支援 PDF、DOC/DOCX、ODT、RTF、XLS/XLSX/ODS/CSV、PPT/PPTX/ODP、HTML；`--logseq` 自動轉為 Tab 縮排大綱，**動態偵測目標 Graph 的 `config.edn`、既有屬性、範本與命名空間** | 匯入會議紀錄、研習講義、公文、簡報與批次資料夾 |
| **[`logseq-import-card`](./skills/logseq-import-card/SKILL.md)** | 名片照片辨識與人脈管理 | 多模態辨識單張／雙面／批次名片照（支援 iPhone HEIC）；歸檔至 `assets/cards/` 並以 `job-title::` 避開 Logseq `title` 保留字；自動偵測重複聯絡人轉「再次見面」；附 Datalog Queries 總覽 | 手機拍名片同步收件匣、電腦批次建檔、人脈互動追蹤 |
| **[`logseq-wikilink-expander`](./skills/logseq-wikilink-expander/SKILL.md)** | 雙向連結詞條與空白頁面自動擴充 | 掃描頁面或 Journal 中未建立的 `[[Wikilinks]]` 或空白檔，全圖譜防重檢查（含 `___` 命名空間與大小寫正規化）後依類別套用 Logseq 範本建檔至 `pages/` | 快速補齊原子頁面與未建檔的雙向連結概念卡 |
| **[`logseq-daily-review`](./skills/logseq-daily-review/SKILL.md)** | 每日收件匣靈感與語音隨記彙整（v1.6） | 雙來源掃描 `00inbox/` 與當日 Journal `#inbox` 區塊，對齊風格憲法產出 Logseq 大綱白話短段彙整與 `TODO` 行動，支援同日增量追加與安全封存（另附 Apple 捷徑） | 每日清空 Inbox、整理語音轉文字碎片靈感 |
| **[`logseq-review`](./skills/logseq-review/SKILL.md)** | 日／週／月週期閉環復盤（v3.2） | 整合 Graph 近期異動頁面與 Journal、風格憲法與選用 Google Calendar / Tasks，產出 `[[Review/YYYY-MM-DD]]` 原生大綱復盤頁面與 `TODO` 行動 | 每日晚間復盤、每週／每月回顧與行動校準 |
| **[`write-in-my-voice`](./skills/write-in-my-voice/SKILL.md)** | 個人風格寫作、差距審計與演化（v1.1） | 內建一鍵初始化 `AboutMe` 4 份基準頁，經「初稿 → 6 項自我差距審計 → 改寫二稿」產出去 AI 味文章；支援社群短文（自動去識別化）、實名寫入 `journals/` 大綱、長文與定稿回寫演化 | 寫社群貼文、潤飾文章、記錄實名 Journal、持續養成專屬文風 |
| **[`logseq-thinking-diagrams`](./skills/logseq-thinking-diagrams/SKILL.md)** | 四大視覺思考 Excalidraw 繪圖引擎（v1.1） | 內建 4 顆零依賴 Python 3 排版引擎與 4 份繪圖規準，預設輸出至 Logseq 原生 `/Draw` `draws/*.excalidraw`，免外掛即可於頁內以 `[[draws/...]]` 嵌入編輯，並支援 `--strict` 零碰撞／極性奇偶驗證 | 讀書與知識架構視覺化、跨部門 SOP 泳道圖、複雜問題因果迴路與槓桿點剖析 |
| **[`logseq-automations`](./skills/logseq-automations/SKILL.md)** | 排程自動服務總控（v1.0） | 以 `pages/automations.md`（`[[automations]]`）為單一設定來源，一鍵**啟用／修改／停用／重啟／查看**自動服務，支援**本機端 Antigravity** 與**遠端 Linux 伺服器（crontab）** | 定時自動導入 Wiki、匯入名片、每日靈感彙整與日／週／月復盤 |

> **三技能連動亮點**：只要在 Graph 維護一份 `pages/02領域___AboutMe___Judgment___我的寫作風格憲法.md`，**`write-in-my-voice`**、**`logseq-daily-review`** 與 **`logseq-review`** 都會自動讀取同一份活文件作為語氣基準，實現「全圖譜去 AI 味、越用越像你」。

---

## 各 Skill 快速使用指南 (Quick Start)

### 1. `logseq-file-importer` — 外部檔案轉檔匯入

不綁定特定 Graph 結構，執行時會自動掃描你的 `logseq/config.edn`、全圖譜既有頁面屬性、`template::` 範本與命名空間架構，並自動轉為 Tab 縮排 Logseq 大綱，寫入前會顯示預覽供確認。

- **觸發指令範例**：
  - `匯入 ~/Downloads/會議記錄.docx`
  - `匯入 ~/Downloads/研習簡報.pptx`
  - `匯入 ~/Downloads/專案資料夾 所有檔案`
- **CLI 腳本範例**：
  ```bash
  python3 skills/logseq-file-importer/scripts/inspect_graph.py --graph "/path/to/your/graph" --format md
  python3 skills/logseq-file-importer/scripts/convert_to_md.py "~/Downloads/會議記錄.docx" --graph "/path/to/your/graph" --logseq --json
  ```

### 2. `logseq-import-card` — 名片辨識與人脈管理

支援手機拍照同步至收件匣（`00inbox/cards/`）或直接匯入電腦圖片，自動以 `pages/02領域___人脈名片___<姓名>.md` 命名空間建頁、歸檔影像至 `assets/cards/`，並內附 Logseq Queries 總覽頁。

- **觸發指令範例**：
  - `處理收件匣名片`
  - `匯入名片 ~/Downloads/card_front.heic ~/Downloads/card_back.heic`
  - `匯入名片 ~/Downloads/名片資料夾/`
  - `記錄再次見面：今天和王大明開會討論專案進度`
- **初始化資產**：將 [`skills/logseq-import-card/assets/00人脈名片總覽.md`](./skills/logseq-import-card/assets/00人脈名片總覽.md) 複製為 `pages/02領域___人脈名片___00人脈名片總覽.md`，將 [`Card Template.md`](./skills/logseq-import-card/assets/Card%20Template.md) 複製為 `pages/Templates___Card.md`。
- **詳細說明**：見 [`skills/logseq-import-card/README.md`](./skills/logseq-import-card/README.md)。

### 3. `logseq-wikilink-expander` — 雙向連結詞條擴充器

掃描目標頁面或 Journal 中的所有 `[[雙向連結]]`（自動忽略區塊參照 `((uuid))`、日期連結與附件連結），排除 Graph 內已存在的同名頁面與命名空間頁面後，自動判斷實體類別並套用對應 Logseq 範本建立原子頁面至 `pages/`。

- **觸發指令範例**：
  - `解釋 @pages/某篇筆記.md`
  - `解釋 某篇筆記`
  - `expand wikilinks in journals/2026_12_23.md`

### 4. `logseq-daily-review` — 每日收件匣靈感彙整（v1.6）

掃描 Graph 收件匣（`00inbox/`）與選用的當日 Journal `#inbox` 區塊，自動對齊《我的寫作風格憲法》產出 Logseq 大綱版 2–4 句白話短段彙整至 `pages/01專案___DailySummaries___YYYY-MM-DD_Daily_Synthesis.md`，並將 `00inbox/` 原始筆記安全封存至 `00inbox/_archive/YYYY-MM/`，支援同日多次增量追加。

- **觸發指令範例**：`彙整今日` / `整理今日靈感` / `daily review` / `彙整 2026-12-01`
- **選用 Apple 捷徑（iOS / iPadOS / macOS）**：[`shortcuts/靈感.shortcut`](./shortcuts/%E9%9D%88%E6%84%9F.shortcut)（匯入時填入你的 Gemini API Key 並選擇 Graph 的 `00inbox/` 資料夾）。
- **獨立 CLI 腳本**：
  ```bash
  python3 skills/logseq-daily-review/scripts/process_inbox.py --graph "/path/to/your/graph" --date 2026-12-01 --include-journal --dry-run
  ```

### 5. `logseq-review` — 日／週／月週期閉環復盤（v3.2）

結合 Graph 近期異動頁面與 Journal、前 3 期復盤頁面、個人寫作風格憲法與選用的 Google Calendar / Tasks，產出 3 分鐘可讀完的 Logseq 大綱復盤頁面（`[[Review/YYYY-MM-DD]]`、`[[Review/Weekly/YYYY-Www]]`、`[[Review/Monthly/YYYY-MM]]`）；執行日復盤時自動先串接 `logseq-daily-review`。

- **觸發指令範例**：`復盤今日` / `復盤本週` / `復盤本月`
- **內建範本與總覽**：位於 [`skills/logseq-review/assets/`](./skills/logseq-review/assets/)（含 `Daily-Review.md`、`Weekly-Review.md`、`Monthly-Review.md` 與 `Review-Queries.md`）。
- **選用整合（Google Calendar & Tasks）**：
  ```bash
  python3 -m venv skills/logseq-review/scripts/.venv
  skills/logseq-review/scripts/.venv/bin/pip install -r skills/logseq-review/scripts/requirements.txt
  skills/logseq-review/scripts/.venv/bin/python skills/logseq-review/scripts/fetch_google_data.py --reauth
  ```

### 6. `write-in-my-voice` — 個人風格寫作、差距審計與演化（v1.1）

以 `pages/02領域___AboutMe___Judgment___我的寫作風格憲法.md` 為單一真理來源，透過「草擬初稿 → 6 項自我差距審計 → 徹底改寫二稿」產出去 AI 味文章：
- **模式 A｜對外社群短文（預設，250–500 字）**：涉敏感爭議自動提醒風險並去識別化。
- **模式 B｜對內個人日誌（實名留痕）**：自動偵測 `logseq/config.edn` 日期格式，以 Tab 縮排大綱寫入 `journals/YYYY_MM_DD.md` 對應區塊。
- **模式 C｜長文、公開信或專欄（800 字以上）**
- **模式 D｜定稿差距回寫**：貼回親手改過的定稿，自動升級《我的寫作風格憲法》規則與版本！

### 7. `logseq-thinking-diagrams` — 四大視覺思考 Excalidraw 繪圖引擎（v1.1）

四顆零依賴 Python 3 排版引擎直接產出標準 `.excalidraw` 至 Logseq 內建 `/Draw` 資料夾 `draws/`（亦支援 `standard`、`animated` 與 `obsidian` 模式），於任何 Logseq 頁面貼上 `[[draws/<主題>.<type>.excalidraw]]` 即可頁內開啟、縮放與雙擊編輯，且可直接讀取含 `key:: value` 屬性的 Logseq 頁面作為大綱來源！

- **四大引擎**：心智圖（`mindmap_engine.py`）、概念圖（`conceptmap_engine.py`）、流程圖／泳道圖（`flowchart_engine.py`）、系統思考圖／因果迴路圖（`systems_map_engine.py`）。
- **觸發指令範例**：
  - `幫我把 @pages/某篇讀書筆記.md 畫成心智圖`
  - `繪製概念圖：概念圖如何促進有意義的學習？`
  - `把這份 SOP 畫成跨部門泳道流程圖`
  - `幫我用系統思考圖（因果迴路圖）剖析這個反覆發生的問題`

### 8. `logseq-automations` — 排程自動服務總控（v1.0）

以 `pages/automations.md`（在 Logseq 內直接開啟 `[[automations]]` 編輯！）作為單一設定來源，統一管理 **本機端 Antigravity Automations** 或 **遠端 Linux 伺服器（crontab）**。

- **觸發指令範例**：`初始化自動服務` / `啟用自動服務` / `查看自動服務狀態` / `修改 每日復盤 時間為 21:30` / `停用自動服務` / `重啟自動服務`。

---

## 客製化與建議 Logseq Graph 結構 (Customization)

本倉庫遵循 **Logseq 標準目錄 + PARA 命名空間（`___` 編碼）+ 統一小寫 kebab-case 頁面屬性** 慣例（亦可透過環境變數 `LOGSEQ_GRAPH` 彈性調整）：

```text
YourGraph/
├── agent.md                                                  # LLM-Wiki 運作規則與目錄權限規格
├── logseq/
│   └── config.edn                                            # Logseq Graph 設定（建議設 ISO 日期與 :hidden）
├── journals/                                                 # 每日 Journal（YYYY_MM_DD.md，write-in-my-voice 模式 B 寫入目標）
├── pages/                                                    # 所有非日記頁面（命名空間 / 以 ___ 編碼）
│   ├── automations.md                                        # 選用：自動化排程總控頁（[[automations]]）
│   ├── 01專案___DailySummaries___YYYY-MM-DD_Daily_Synthesis.md # logseq-daily-review 輸出
│   ├── 02領域___AboutMe___Context___我的簡歷.md               # 選用：個人脈絡與專名詞表
│   ├── 02領域___AboutMe___Context___我的個性.md               # 選用：性格優勢與互動偏好
│   ├── 02領域___AboutMe___Judgment___我的寫作風格憲法.md       # 選用：三技能共用語氣基準
│   ├── 02領域___AboutMe___Judgment___我的決策原則.md           # 選用：目標函數與溝通界線
│   ├── 02領域___人脈名片___00人脈名片總覽.md                   # 人脈名片 Queries 總覽頁
│   ├── 02領域___人脈名片___<姓名>.md                          # logseq-import-card 輸出
│   ├── 03資料___raw___<素材>.md                               # 原始素材（LLM-Wiki 唯讀）
│   ├── 03資料___Clippings___<文章>.md                         # 網頁剪藏（LLM-Wiki 唯讀）
│   ├── wiki___index.md                                       # LLM-Wiki 全域知識地圖（MOC）
│   ├── wiki___log.md                                         # LLM-Wiki 變更日誌
│   ├── wiki___概念___<詞條>.md                                # 概念條目
│   ├── wiki___綜合___<主題>.md                                # 跨主題綜合條目
│   ├── Review___YYYY-MM-DD.md                                # logseq-review 日／週／月復盤輸出
│   ├── Templates___*.md                                      # Logseq 範本頁面（含 template:: 屬性）
│   ├── Queries___*.md                                        # Logseq Queries 總覽儀表板
│   └── <原子概念詞彙>.md                                      # logseq-wikilink-expander 輸出
├── assets/
│   └── cards/                                                # 名片正反面原圖歸檔（YYYY-MM-DD_姓名_正.jpg）
├── draws/                                                    # Logseq 原生 Excalidraw 思考圖表（logseq-thinking-diagrams）
└── 00inbox/                                                  # 外部收件匣（建議加入 :hidden，避免原始語音雜訊進圖譜）
    ├── cards/                                                # 手機名片拍照收件匣
    └── _archive/                                             # 自動安全封存區
```

---

## 初學者開箱範本與 Queries (Starter Templates & Queries)

本倉庫在 [`templates/`](./templates/) 目錄中提供 **1 份推薦 `config.edn` 片段**、**22 份原生 Logseq `template::` 範本**與 **11 份開箱即用的 Logseq Queries 總覽頁**（完整取代 Obsidian Bases）：

### 1. 日常記錄與自我覺察
- [`Daily Note Template.md`](./templates/Daily%20Note%20Template.md) — 每日 Journal 範本（DayInfo、晨間八宮格、習慣 TODO、當日關聯筆記 Query）
- [`Daily-morning-writing.md`](./templates/Daily-morning-writing.md) / [`Daily-night-writing.md`](./templates/Daily-night-writing.md) — 晨間／晚間三問
- [`Awareness_覺知筆記.md`](./templates/Awareness_%E8%A6%BA%E7%9F%A5%E7%AD%86%E8%A8%98.md) / [`Reflection_反思筆記.md`](./templates/Reflection_%E5%8F%8D%E6%80%9D%E7%AD%86%E8%A8%98.md) — 一日覺知與結構化深度反思

### 2. 知識管理、專案、創作與多元學習輸入
- [`NoteTemplate.md`](./templates/NoteTemplate.md)、[`Zettelkasten.md`](./templates/Zettelkasten.md)、[`spark.md`](./templates/spark.md)、[`Project Template.md`](./templates/Project%20Template.md)、[`Meeting Template.md`](./templates/Meeting%20Template.md)、[`Clipping Template.md`](./templates/Clipping%20Template.md)、[`Quote Template.md`](./templates/Quote%20Template.md)、[`Post Template.md`](./templates/Post%20Template.md)
- [`templates/Input/`](./templates/Input/)：`Note01-YouTube`、`Note02-網路課程`、`Note03-AI筆記`、`Note04-書籍閱讀`、`Note05-研究論文`
- 生活興趣：[`Movie Template.md`](./templates/Movie%20Template.md)、[`Podcast Episode Template.md`](./templates/Podcast%20Episode%20Template.md)、[`Recipe Template.md`](./templates/Recipe%20Template.md)、[`Restaurant Template.md`](./templates/Restaurant%20Template.md)

### 3. 開箱即用 Logseq Queries 儀表板（[`templates/Queries/`](./templates/Queries/)）
- [`Daily.md`](./templates/Queries/Daily.md)、[`Notes.md`](./templates/Queries/Notes.md)、[`Wiki.md`](./templates/Queries/Wiki.md)、[`Projects.md`](./templates/Queries/Projects.md)、[`Clippings.md`](./templates/Queries/Clippings.md)、[`Zettelkasten.md`](./templates/Queries/Zettelkasten.md)、[`Journal.md`](./templates/Queries/Journal.md)、[`People.md`](./templates/Queries/People.md)、[`Backlinks.md`](./templates/Queries/Backlinks.md)、[`Places.md`](./templates/Queries/Places.md)、[`Everything.md`](./templates/Queries/Everything.md)

---

## 推薦搭配的 Logseq 外掛程式 (Recommended Logseq Plugins)

可在 Logseq 內建 **Plugins Marketplace** 搜尋以下精確名稱（括號內為 Marketplace Plugin ID）安裝：

| # | Marketplace 精確名稱（Plugin ID） | 推薦用途與說明 |
| :---: | :--- | :--- |
| 01 | **Journals calendar** (`logseq-journals-calendar`) | 側邊欄月曆檢視，點擊日期快速跳轉至對應 `journals/` 日誌，方便搭配 `logseq-review` 復盤工作流。 |
| 02 | **Agenda** (`logseq-plugin-agenda`) | 強化 Logseq `TODO` / `SCHEDULED` / `DEADLINE` 任務日曆、時間軸與看板管理，與每日復盤待辦相輔相成。 |
| 03 | **Bullet Threading** (`logseq-plugin-bullet-threading`) | 突顯目前游標所在的大綱階層導引線，讓深層大綱閱讀與編輯更清晰不迷航。 |
| 04 | **Awesome Styler** (`logseq-awesome-styler`) | 高度可客製的主題與版面微調外掛（字體、行距、配色、寬度），提升長文與表格 Query 閱讀體驗。 |
| 05 | **Awesome Links** (`logseq-awesome-links`) | 自動美化內部頁面連結與外部網址圖示（Favicon／頁面圖示），讓雙向連結與人脈頁一目了然。 |
| 06 | **SmartBlocks** (`logseq-smartblocks`) | 擴充 Logseq 原生 `/template` 範本引擎，支援動態日期運算、變數與自動化指令。 |
| 07 | **Heatmap** (`logseq-heatmap`) / **Habit Tracker** (`logseq-habit-tracker`) | 視覺化呈現每日書寫熱力圖，或追蹤靜心、運動與復盤等日常習慣連續紀錄。 |
| 08 | **Git** (`logseq-plugin-git`) 或 **GitSeq** (`gitseq`) | 在 Logseq 內直接整合 Git 自動提交與同步備份，讓 AI Agent 協作修改 Graph 更有安全感。 |

> **延伸推薦（選用）**：
> - **TOC Generator**（`logseq-plugin-tocgen`）：在長篇頁面（如 `wiki/` 百科或會議紀錄）自動產生可折疊目錄樹。
> - **數位花園公開發佈**：不需安裝客戶端外掛，直接使用 Logseq 內建 **Export public pages** 搭配官方 GitHub Action **`logseq/publish-spa`**（將想公開的頁面加上 `public:: true`），即可將 `wiki/` 發佈為靜態數位花園網站。
> - **內建免外掛功能**：Logseq 已**原生內建 Excalidraw（`/Draw`）**、**Whiteboards（白板）**、**PDF 標註**與 **Datalog Queries**，皆無須額外裝外掛即可搭配本倉庫 Skills 開箱使用。

---

## 推薦搭配的其他 Skills (Recommended Companion Skills)

除了本倉庫收錄的 8 個 Logseq Skills 外，推薦一併安裝以下跨平台通用 Skills，補齊網頁萃取、多格式轉檔、通用圖表與 LLM-Wiki 維運能力：

| # | Skill 名稱 | 功能與搭配 Logseq 情境 |
| :---: | :--- | :--- |
| 01 | **`find-skills`** | 透過對話搜尋與安裝 skills.sh 生態系中的各類 Agent Skills，新手必裝幫手。 |
| 02 | **`defuddle`** | 從 HTML 網頁精準萃取乾淨的 Markdown 正文，適合整理網頁剪藏素材至 `pages/03資料___Clippings___*.md`。 |
| 03 | **`markitdown`** | 將 PDF、Word、Excel、PowerPoint 等格式轉換為 Markdown，與 `logseq-file-importer` 相輔相成。 |
| 04 | **`excalidraw-diagram`** | 繪製通用自由布局、架構圖、時間軸與對比圖（輸出 `.excalidraw` 至 `draws/`），與本倉庫專精四大思考圖表的 `logseq-thinking-diagrams` 互補。 |
| 05 | **`mermaid-visualizer`** | 將流程、系統架構與時序圖轉化為語法正確的 Mermaid 程式碼塊，可直接貼入 Logseq 頁面（搭配 Logseq Mermaid 外掛或原生預覽）。 |
| 06 | **`wiki-manager`** | 專為 LLM-Wiki 知識庫打造的維運 Skill，支援來源注入（Ingest）、知識編譯（Compile）與品質巡檢（Lint / Audit），適合維護 `pages/wiki___*.md` 命名空間。 |

> **快速安裝提示**：可直接在 Agent 對話框中請 `find-skills` 協助搜尋安裝，或於終端機執行 `npx skills find <skill-name>` 查詢。

---

## 既有使用者升級與版本更新指南 (Upgrading)

1. **安全備份**：更新前先執行一次 Git commit 或確認 Logseq Sync／雲端硬碟已完成同步；若有啟用 `logseq-review` 的 Google 整合，建議將憑證長期存放於 Graph 外並設定環境變數：
   ```bash
   export GOOGLE_CREDENTIALS_PATH="$HOME/.config/logseq-review/credentials.json"
   export GOOGLE_TOKEN_PATH="$HOME/.config/logseq-review/token.json"
   ```
2. **更新 Skills**：
   ```bash
   npx skills update
   # 若倉庫新增全新 Skill，補跑：
   npx skills add gavintux/zenlife-logseq
   ```
3. **驗證升級**：
   ```bash
   python3 .agents/skills/logseq-daily-review/scripts/process_inbox.py --graph "." --dry-run
   python3 .agents/skills/logseq-file-importer/scripts/inspect_graph.py --graph "." --format md
   ```

---

## 倉庫結構 (Repository Layout)

```text
├── skills/
│   ├── logseq-automations/          # 排程自動服務總控（pages/automations.md，支援本機 Antigravity 與遠端 Linux）
│   ├── logseq-daily-review/         # 每日收件匣與 Journal #inbox 靈感彙整
│   ├── logseq-file-importer/        # 多格式外部檔案轉檔匯入（含 --logseq 大綱轉換與 Graph 動態盤點）
│   ├── logseq-import-card/          # 名片照片辨識與人脈管理（含 Datalog Queries 總覽）
│   ├── logseq-review/               # 日／週／月週期閉環復盤
│   ├── logseq-thinking-diagrams/    # 四大視覺思考 Excalidraw 繪圖引擎（預設輸出至 Logseq draws/）
│   ├── logseq-wikilink-expander/    # 雙向連結詞條與空白頁面擴充
│   └── write-in-my-voice/           # 個人風格寫作、差距審計與定稿回寫演化
├── shortcuts/                       # 選用 Apple 捷徑（語音聽寫收集靈感至 00inbox/）
└── templates/                       # 初學者開箱範本、config.edn 建議片段與 11 份 Logseq Queries
    ├── logseq-config-snippet.edn    # 推薦 logseq/config.edn 設定片段
    ├── Input/                       # 多元學習輸入範本（YouTube、課程、AI、書籍、論文）
    └── Queries/                     # 11 份開箱即用的 Logseq Queries 儀表板
```

---

## 授權條款 (License)

本專案採用 [MIT License](./LICENSE) 釋出，歡迎自由使用、改作與分享。

---

## 📮 聯絡與贊助 (Support)

如果您喜歡這組 Logseq Skills，歡迎透過以下方式聯繫作者或給予支持：

* **作者**: Linkc
* **個人網站**: [Linkc Portal](https://gavintux.github.io/yi/)
* **Blog**: [Linkc's Blog](https://2blog.ilc.edu.tw/linkc/)

<a href="https://www.buymeacoffee.com/gavintux" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" ></a>
