# zenLife for Logseq 2.0 (`gavintux/zenlife-logseq`)

> A curated collection of **8 Agent Skills**, a **declarative Typed Schema bootstrapper**, and **starter block templates / CLI queries** purpose-built for **Logseq 2.0.4+ DB Graph (`db.sqlite`)** via the official built-in **`logseq` CLI** — multi-format document importing, business card CRM with native Contact Tag Table Views, wikilink expansion, daily inbox synthesis, low-entropy periodic reviews, authentic personal-voice writing with self-gap auditing, publication-grade Excalidraw visual thinking diagrams attached natively via `logseq upsert asset`, and unified scheduled automation management (including `logseq graph backup create`).
>
> 一套專為 **Logseq 2.0.4+ DB Graph（SQLite 資料庫架構）** 打造的 AI Agent Skills、強型別 Schema 初始化工具與區塊範本集合。全程透過 Logseq 2.0.4 官方內建 **`logseq` CLI** 直接讀寫資料庫（不依賴單向唯讀的 Markdown Mirror），原生善用 **強型別屬性（Typed Properties）、Supertag 表格視圖、原生 Task（`upsert task`）與資產匯入（`upsert asset`）**，遵循 [Agent Skills](https://agentskills.io/) 開放標準，相容 Antigravity、Claude Code、Gemini CLI、Cursor 等 AI 工具。

**快速導覽**：[關於 zenLife](#關於-zenlife-about-zenlife) · [Logseq 2.0.4 原生架構亮點](#logseq-204-db-graph-原生架構亮點) · [新手 5 步驟無痛安裝](#新手-5-步驟無痛安裝與設定-getting-started) · [收錄 8 個 Skills 一覽](#收錄-8-個-skills-一覽-included-skills) · [各 Skill 快速使用指南](#各-skill-快速使用指南-quick-start) · [強型別 Schema 與目錄規劃](#強型別-schema-與-db-架構規劃-schema--layout) · [Logseq 2.0 生態與外掛](#logseq-204-原生能力與推薦外掛-ecosystem--plugins) · [推薦延伸 Skills](#推薦搭配的其他-skills-recommended-companion-skills) · [升級指南](#既有使用者升級與版本更新指南-upgrading)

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

## Logseq 2.0.4 DB Graph 原生架構亮點

本專案針對 **Logseq 2.0.4（SQLite DB Graph）** 重新設計，徹底避開舊版檔案式工具在 2.0 上的相容地雷：

| 維度 | Logseq 2.0.4 DB 原生設計 |
| :--- | :--- |
| **真實資料層讀寫** | 透過官方 **`logseq` CLI**（`upsert page/block/task/asset/tag/property`、`list`、`show`、`query`）直接讀寫 `db.sqlite`，絕不修改單向唯讀的 Markdown Mirror 檔案（避免變更被覆蓋）。 |
| **強型別 Schema & 表格視圖** | 內建 [`templates/zenlife-schema.json`](./templates/zenlife-schema.json) 與一鍵初始化腳本，直接建立 **43 個強型別屬性**（`date`、`url`、`number`、`default`）與 **27 個 Schema 標籤**（`Contact`、`DailySummary`、`DailyReview`、`Wiki`、`Project`、`Meeting` 等）。在 Logseq 2.0 點開任一標籤即享原生資料庫表格、篩選與分組視圖！ |
| **嚴守 2.0 CLI 最佳實務** | 100% 遵循 `logseq skill show` 官方規範：任務狀態一律透過 `logseq upsert task --status todo` 建立（絕不在文字中硬寫 `TODO`/`DONE`）；標籤一律使用顯式 EDN 向量 `--update-tags '["Tag"]'`（不把 `#Tag` 塞進內容）；階層大綱一律以 `--blocks-file` 寫入父子區塊樹。 |
| **原生資產與名片匯入** | 名片照片（HEIC 自動轉 JPEG）與四引擎產出的 `.excalidraw` 思考圖皆直接透過 `logseq upsert asset` 匯入 DB 資產庫並附掛至目標頁面。 |
| **原生每日 Journal 直寫** | `write-in-my-voice` 模式 B 呼叫 `logseq upsert block`（省略 `--target-page` 預設直寫今日 Journal），無須手動猜測日期檔名格式。 |
| **原生資料庫備份納管** | `logseq-automations` 內建 `logseq graph backup create` 每日定時資料庫快照服務，搭配本機 Antigravity 或遠端 Linux 排程更安心。 |

> **註**：若你仍在使用舊版純檔案式 **Logseq OG（File-based Markdown Graph）**，請留意本專案主線已全面升級對齊 **Logseq 2.0.4+ DB Graph**。

---

## 新手 5 步驟無痛安裝與設定 (Getting Started)

照著以下 **5 個步驟由上而下**完成，約 10 分鐘即可在 **Logseq 2.0.4** 建立可運作的第二大腦自動化系統。

### 步驟 1：確認 Logseq 2.0.4 與官方 `logseq` CLI 環境

1. 安裝 **Logseq 2.0.4+** 並建立一個 DB Graph（例如命名為 `MyGraph`）。
2. 確認官方 `logseq` CLI（通常位於 `~/.local/bin/logseq`）與 Python 3.9+ / Node 18+ 已就緒：
   ```bash
   logseq --version
   logseq doctor
   logseq graph list
   python3 --version   # 需 >= 3.9
   node --version      # 需 >= 18.0
   ```
3. **強烈推薦安裝 Logseq 官方內建 `logseq-cli` Skill**：
   ```bash
   logseq skill install
   ```
   讓 AI Agent 隨時掌握最新版 `logseq` CLI 語法與防踩雷規範。

---

### 步驟 2：設定目標 Graph、外部收件匣與選用備份

1. 設定預設目標 Graph 名稱（建議加入 `~/.zshrc`）：
   ```bash
   export LOGSEQ_GRAPH="MyGraph"
   export ZENLIFE_INBOX_DIR="$HOME/logseq/00inbox"   # 外部語音／手機名片收件匣
   mkdir -p "$ZENLIFE_INBOX_DIR/cards" "$ZENLIFE_INBOX_DIR/_archive"
   ```
2. **選用功能（在 Logseq 2.0.4 Settings 開啟）**：
   - **Markdown Mirror**：若想用 Git 檢視純文字版本或 `ripgrep` 搜尋，可開啟 Markdown Mirror（僅供唯讀備份與檢索，AI 寫入一律走 `logseq` CLI）。
   - **Personal Access Token / REST API**（Logseq 2.0.4 新增）：若需要外部服務或自架腳本透過 HTTP 呼叫，可於 Settings 建立 Graph-scoped Personal Access Token。

---

### 步驟 3：一鍵初始化 zenLife 強型別 Schema 與 LLM-Wiki

`bootstrap_zenlife_schema.py` 已內建完整 43 個強型別屬性與 27 個 Schema Tags 預設值，**不需要下載或 `git clone` 整個倉庫**，單檔即可執行（注意：Logseq 2.0.4 頁面名稱**不可含 `/`**，分類全面由強型別 Schema Tags 負責）：

#### 方式 A：免 clone 單檔執行（推薦新手）
```bash
# 下載單一初始化腳本（內建預設 Schema，跑完可刪）
curl -fsSL https://raw.githubusercontent.com/gavintux/zenlife-logseq/main/templates/bootstrap_zenlife_schema.py \
  -o /tmp/bootstrap_zenlife_schema.py

# 先乾跑預覽所有預計執行的 logseq CLI 指令
python3 /tmp/bootstrap_zenlife_schema.py --graph "MyGraph" --init-wiki --dry-run

# 確認無誤後正式寫入 DB Graph（自動跳過系統內建屬性，並建立 Wiki Index / Wiki Log）
python3 /tmp/bootstrap_zenlife_schema.py --graph "MyGraph" --init-wiki
```

#### 方式 B：已 `git clone` 本倉庫時直接執行（會優先讀取本地 [`templates/zenlife-schema.json`](./templates/zenlife-schema.json)）
```bash
cd zenlife-logseq
python3 templates/bootstrap_zenlife_schema.py --graph "MyGraph" --init-wiki --dry-run
python3 templates/bootstrap_zenlife_schema.py --graph "MyGraph" --init-wiki
```

（選用）若想在終端機快速呼叫常用查詢，可將 [`templates/cli-queries.edn`](./templates/cli-queries.edn) 內的 `:custom-queries` 合併到 `~/logseq/cli.edn`，即可執行 `logseq query --graph "MyGraph" --name contacts-all`。

---

### 步驟 4：安裝本倉庫的 8 個 Skills

#### 方式 A：在 Antigravity Agent 中透過 `find-skills` 安裝（推薦新手）
```text
幫我從 gavintux/zenlife-logseq 安裝全部 8 個 Logseq skills 到目前資料夾
```

#### 方式 B：透過終端機 [Skills CLI (`npx skills`)](https://skills.sh/) 一鍵安裝
```bash
# 列出並互動式安裝全部 8 個 Skills
npx skills add gavintux/zenlife-logseq --list
npx skills add gavintux/zenlife-logseq

# 或全域安裝單一 Skill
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

### 步驟 5：建立 `AboutMe` 個人基準並驗證

1. 在 Agent 對話框中輸入：
   ```text
   幫我初始化個人寫作基準（目標 Graph：MyGraph）
   ```
   `write-in-my-voice` 會透過 `logseq` CLI 自動建立 4 份掛載 `AboutMe` 標籤的活文件頁面：
   - `我的寫作風格憲法`
   - `我的決策原則`
   - `我的簡歷`
   - `我的個性`
2. 試跑驗證：
   - `幫我用我的風格寫一篇社群短文：[幾句真實想法]`
   - `幫我把這件事寫入今天日誌`（自動寫入 Logseq 2.0.4 今日 Journal！）
   - `彙整今日` / `復盤今日`
   - `幫我把「某頁面」畫成心智圖`（產出 `.excalidraw` 並以 `logseq upsert asset` 附掛進頁面）
   - `初始化自動服務`（建立 DB 內的 `automations` 總控頁，含每日 DB 備份）

---

## 收錄 8 個 Skills 一覽 (Included Skills)

| Skill | 功能簡介 | Logseq 2.0.4 DB 核心特色 | 適用情境 |
| :--- | :--- | :--- | :--- |
| **[`logseq-file-importer`](./skills/logseq-file-importer/SKILL.md)** | 外部文件／資料夾轉檔匯入 DB | 支援 PDF/Office/ODF/CSV/HTML；`inspect_graph.py` 動態查 DB Tags 與 Properties；`--logseq` 產出階層清單直接以 `upsert block --blocks-file` 寫入 | 匯入會議紀錄、研習講義、公文、簡報與批次資料夾 |
| **[`logseq-import-card`](./skills/logseq-import-card/SKILL.md)** | 名片照片辨識與人脈 CRM | 多模態辨識單張／雙面／批次／HEIC 名片；寫入強型別 `Contact` 標籤享原生 Table View；`upsert asset` 匯入原圖、`upsert task` 建跟進事項；防重複轉「再次見面」 | 手機拍名片同步收件匣、電腦批次建檔、人脈互動追蹤 |
| **[`logseq-wikilink-expander`](./skills/logseq-wikilink-expander/SKILL.md)** | 雙向連結詞條與空白頁擴充 | 以 `logseq show` + `search page` 全庫防重，依實體類別掛載 `Book`/`Author`/`Person`/`Trip`/`Place`/`Note` 標籤建頁寫入大綱 | 快速補齊未建立內容的雙向連結概念卡 |
| **[`logseq-daily-review`](./skills/logseq-daily-review/SKILL.md)** | 每日靈感與語音隨記彙整（v2.0） | 掃描外部 `00inbox/` 與 DB `Inbox`/`Spark` 區塊，對齊風格憲法寫入 `DailySummary YYYY-MM-DD`（Tag `DailySummary`）與原生 Task，並安全封存原檔 | 每日清空 Inbox、整理語音轉文字碎片靈感 |
| **[`logseq-review`](./skills/logseq-review/SKILL.md)** | 日／週／月週期閉環復盤（v4.0） | 以 `logseq list page` + `list task` + `show` 彙整 DB 變更、未完成任務與選用 Google Calendar/Tasks，寫入 `Review YYYY-MM-DD`（Tag `DailyReview`）與明日原生 Task | 每日晚間復盤、每週／每月回顧與行動校準 |
| **[`write-in-my-voice`](./skills/write-in-my-voice/SKILL.md)** | 個人風格寫作與差距審計（v2.0） | 透過 CLI 讀寫 DB `AboutMe` 基準頁，跑「初稿 → 6 項審計 → 二稿」；對外社群短文去識別化、對內日誌直寫今日 Journal、定稿回寫演化文風 | 寫社群貼文、潤飾文章、記錄實名 Journal、演化個人文風 |
| **[`logseq-thinking-diagrams`](./skills/logseq-thinking-diagrams/SKILL.md)** | 四大視覺思考 Excalidraw 繪圖引擎（v2.0） | 4 顆零依賴 Python 3 排版引擎（心智圖、概念圖、流程圖／泳道圖、系統思考圖 CLD），從 `logseq show` 讀大綱、通過 `--strict` 驗證後以 `upsert asset` 原生附掛至 DB 頁面 | 讀書與知識架構視覺化、SOP 泳道圖、因果迴路與槓桿點剖析 |
| **[`logseq-automations`](./skills/logseq-automations/SKILL.md)** | 排程自動服務總控（v2.0） | 以 DB 內 `automations` 頁面（Tag `Rules`）為單一來源，統一管理本機 Antigravity 或遠端 Linux 排程，內建每日 `logseq graph backup create` 快照備份 | 定時 DB 備份、自動導入 Wiki、匯入名片、靈感彙整與日／週／月復盤 |

---

## 各 Skill 快速使用指南 (Quick Start)

### 1. `logseq-file-importer` — 外部檔案轉檔匯入
```bash
python3 skills/logseq-file-importer/scripts/inspect_graph.py --graph "MyGraph" --format md
python3 skills/logseq-file-importer/scripts/convert_to_md.py "~/Downloads/會議記錄.docx" --logseq -o /tmp/blocks.md
```
對話指令：`匯入 ~/Downloads/會議記錄.docx`、`匯入 ~/Downloads/專案資料夾 所有檔案`。

### 2. `logseq-import-card` — 名片辨識與人脈管理
```bash
python3 skills/logseq-import-card/scripts/prepare_cards.py --inbox
python3 skills/logseq-import-card/scripts/find_existing_cards.py --graph "MyGraph" --name "王大明"
python3 skills/logseq-import-card/scripts/write_card.py --graph "MyGraph" --mode create --data /tmp/card.json --dry-run
```
對話指令：`處理收件匣名片`、`匯入名片 ~/Downloads/card_front.heic`、`記錄再次見面：今天和王大明開會`。詳見 [`skills/logseq-import-card/README.md`](./skills/logseq-import-card/README.md)。

### 3. `logseq-wikilink-expander` — 雙向連結詞條擴充器
對話指令：`解釋 某頁面名稱`、`展開雙向連結 某頁面名稱`。

### 4. `logseq-daily-review` — 每日收件匣靈感彙整
```bash
python3 skills/logseq-daily-review/scripts/process_inbox.py --graph "MyGraph" --date 2026-12-23 --dry-run
```
另附選用 Apple 捷徑 [`shortcuts/靈感.shortcut`](./shortcuts/%E9%9D%88%E6%84%9F.shortcut)（語音聽寫＋Gemini 2.5 Flash 校對存入 `00inbox/`）。

### 5. `logseq-review` — 日／週／月週期閉環復盤
```bash
./skills/logseq-review/scripts/gemini-reflection.sh --graph "MyGraph" daily --dry-run
./skills/logseq-review/scripts/gemini-reflection.sh --graph "MyGraph" weekly
./skills/logseq-review/scripts/gemini-reflection.sh --graph "MyGraph" monthly
```
對話指令：`復盤今日` / `復盤本週` / `復盤本月`。

### 6. `write-in-my-voice` — 個人風格寫作與差距審計
對話指令：`初始化個人寫作基準`、`幫我寫社群短文：...`、`幫我把這件事寫入今天日誌`、`這是定稿，幫我回寫風格憲法`。

### 7. `logseq-thinking-diagrams` — 四大視覺思考 Excalidraw 繪圖引擎
```bash
logseq show --graph "MyGraph" --page "某篇筆記" > /tmp/outline.md
python3 skills/logseq-thinking-diagrams/scripts/mindmap_engine.py /tmp/outline.md -o /tmp/主題.mindmap.excalidraw --strict
logseq upsert asset --graph "MyGraph" --path /tmp/主題.mindmap.excalidraw --target-page "某篇筆記"
```

### 8. `logseq-automations` — 排程自動服務總控
對話指令：`初始化自動服務`、`啟用自動服務`、`查看自動服務狀態`、`修改 每日復盤 時間為 21:30`。

---

## 強型別 Schema 與 DB 架構規劃 (Schema & Layout)

在 Logseq 2.0.4 中，資料以 **`db.sqlite`** 儲存並由 **Schema Tags ＋ 頁面階層** 組織（不再需要 `___` 檔名編碼）：

```text
Logseq 2.0.4 DB Graph ("MyGraph")
├── Tag: AboutMe           # 我的寫作風格憲法、我的決策原則、我的簡歷、我的個性
├── Tag: Contact           # <姓名>（含 18 個強型別屬性與原圖資產，原生 Table View！）
├── Tag: DailySummary      # DailySummary YYYY-MM-DD（logseq-daily-review 輸出）
├── Tag: DailyReview       # Review YYYY-MM-DD（logseq-review 日復盤）
├── Tag: WeeklyReview      # Review Weekly YYYY-Www（logseq-review 週復盤）
├── Tag: MonthlyReview     # Review Monthly YYYY-MM（logseq-review 月復盤）
├── Tag: Wiki              # Wiki Index、Wiki Log 與各知識百科條目（Logseq 2.0.4 頁面名不含 `/`）
├── Tag: Project / Meeting / Event / Clipping / Note / Zettelkasten / Book / Author / Person / Place / Trip
├── Tag: Rules             # automations（logseq-automations 單一設定來源）
└── Native Tasks & Assets  # 全部待辦由 `upsert task` 管理；名片圖與 `.excalidraw` 由 `upsert asset` 管理

外部暫存收件匣（本機檔案系統，預設 ~/logseq/00inbox/）
├── 00inbox/               # Apple 捷徑語音隨記暫存區
│   ├── cards/             # 手機名片拍照暫存區
│   └── _archive/          # 彙整／入庫完成後的安全封存區
```

---

## Logseq 2.0.4 原生能力與推薦外掛 (Ecosystem & Plugins)

### Logseq 2.0.4 已原生內建（無須安裝外掛）
- **強型別屬性 & Tag Table / Database View**：取代舊版手寫 Datalog 查詢與 Obsidian Bases。
- **官方 `logseq` CLI & `db-worker-node`**：原生腳本化讀寫、查詢與 `graph backup create` 備份。
- **REST API + Personal Access Tokens（2.0.4 新增）**：支援 Graph-scoped Token 授權外部服務整合。
- **RTC 即時同步 & Logseq Publish**：原生跨裝置即時協作與加密發佈。
- **Markdown Mirror**：選用開啟單向純文字鏡像供 Git 檢視或 `ripgrep` 搜尋。

### 推薦搭配的 Logseq 2.0 DB 相容外掛
> [!NOTE]
> Logseq 2.0 轉向 DB 架構後，部分依賴舊版直接讀寫磁碟檔案的外掛尚未相容 DB Graph；安裝前請在 Logseq 2.0 Marketplace 確認外掛標示支援 **DB Graph**。

| # | 外掛／工具名稱 | 推薦用途與說明 |
| :---: | :--- | :--- |
| 01 | **Excalidraw DB** | 在 Logseq 2.0 DB Graph 內直接渲染與編輯 Excalidraw 畫布，搭配本倉庫 `logseq-thinking-diagrams` 產出的 `.excalidraw` 圖表。 |
| 02 | **Journals calendar** (`logseq-journals-calendar`) | 側邊欄月曆檢視，快速跳轉每日 Journal 搭配復盤流程（確認為 2.0 DB 相容版本）。 |
| 03 | **Agenda** (`logseq-plugin-agenda`) | 視覺化排程與管理 Logseq 任務日曆與時間軸（確認為 2.0 DB 相容版本）。 |
| 04 | **Bullet Threading** (`logseq-plugin-bullet-threading`) | 突顯目前游標所在的大綱階層導引線，提升長大綱閱讀體驗。 |
| 05 | **Awesome Styler** (`logseq-awesome-styler`) / **Awesome Links** (`logseq-awesome-links`) | 微調主題字體、間距與連結圖示美化。 |

---

## 推薦搭配的其他 Skills (Recommended Companion Skills)

除了本倉庫收錄的 8 個 Skills 外，推薦一併安裝以下生態系 Skills：

| # | Skill 名稱 | 功能與搭配 Logseq 2.0.4 情境 |
| :---: | :--- | :--- |
| 01 | **`logseq-cli`**（官方內建） | 執行 `logseq skill install` 即可安裝，提供 Logseq 2.0.4 官方最新 CLI 命令規範與反模式防護，與本倉庫 8 個 Skills 完美互補。 |
| 02 | **`find-skills`** | 透過對話搜尋與安裝 skills.sh 生態系中的各類 Agent Skills，新手必裝幫手。 |
| 03 | **`defuddle`** | 從 HTML 網頁精準萃取乾淨的 Markdown 正文，方便透過 `logseq upsert block --blocks-file` 寫入 `Clipping` 頁面。 |
| 04 | **`markitdown`** | 將 PDF、Word、Excel、PowerPoint 等格式轉換為 Markdown，與 `logseq-file-importer` 相輔相成。 |
| 05 | **`excalidraw-diagram`** | 繪製通用自由布局、架構圖、時間軸與對比圖，與專精四大思考圖表的 `logseq-thinking-diagrams` 互補。 |
| 06 | **`mermaid-visualizer`** | 將流程、系統架構與時序圖轉化為語法正確的 Mermaid 程式碼塊，嵌入 Logseq 頁面區塊。 |
| 07 | **`wiki-manager`** | 專為 LLM-Wiki 知識庫打造的維運 Skill，支援來源注入（Ingest）、知識編譯（Compile）與品質巡檢（Lint / Audit）。 |

> **快速安裝提示**：先執行 `logseq skill install`，其餘可直接請 `find-skills` 搜尋安裝或執行 `npx skills find <skill-name>`。

---

## 既有使用者升級與版本更新指南 (Upgrading)

1. **升級前建立 DB 快照備份（5 秒）**：
   ```bash
   logseq graph backup create --graph "MyGraph" --name pre-upgrade
   ```
   若有啟用 `logseq-review` 的 Google 整合，建議將 OAuth 憑證長期存於專案外：
   ```bash
   export GOOGLE_CREDENTIALS_PATH="$HOME/.config/logseq-review/credentials.json"
   export GOOGLE_TOKEN_PATH="$HOME/.config/logseq-review/token.json"
   ```
2. **更新 Skills 與補齊 Schema**：
   ```bash
   npx skills update
   npx skills add gavintux/zenlife-logseq
   logseq skill install
   # 若需同步最新 Schema 屬性／標籤（免 clone，單檔即可跑）：
   curl -fsSL https://raw.githubusercontent.com/gavintux/zenlife-logseq/main/templates/bootstrap_zenlife_schema.py -o /tmp/bootstrap_zenlife_schema.py
   python3 /tmp/bootstrap_zenlife_schema.py --graph "MyGraph" --dry-run
   ```
3. **驗證升級**：
   ```bash
   python3 .agents/skills/logseq-file-importer/scripts/inspect_graph.py --graph "MyGraph" --format md
   python3 .agents/skills/logseq-daily-review/scripts/process_inbox.py --graph "MyGraph" --dry-run
   ```

---

## 倉庫結構 (Repository Layout)

```text
├── skills/
│   ├── logseq-automations/          # 排程自動服務總控（DB automations 頁 + 每日 graph backup）
│   ├── logseq-daily-review/         # 每日收件匣與 DB Inbox 靈感彙整（upsert page/block/task）
│   ├── logseq-file-importer/        # 多格式外部檔案轉檔匯入（動態查 DB Schema + --blocks-file）
│   ├── logseq-import-card/          # 名片辨識與 Contact 強型別 CRM（upsert page/asset/task）
│   ├── logseq-review/               # 日／週／月週期閉環復盤（list page/task + upsert block）
│   ├── logseq-thinking-diagrams/    # 四大視覺思考 Excalidraw 繪圖引擎（upsert asset 附掛 DB）
│   ├── logseq-wikilink-expander/    # 雙向連結詞條與空白頁面擴充（DB 防重 + Schema Tag）
│   └── write-in-my-voice/           # 個人風格寫作、差距審計與今日 Journal 直寫
├── shortcuts/                       # 選用 Apple 捷徑（語音聽寫收集靈感至 00inbox/）
└── templates/                       # Logseq 2.0.4 強型別 Schema、一鍵初始化腳本、區塊範本與 CLI 查詢
    ├── zenlife-schema.json          # 43 個強型別屬性與 27 個 Schema Tags 聲明檔
    ├── bootstrap_zenlife_schema.py  # 一鍵透過 `logseq` CLI 初始化全套 Schema 與 wiki/
    ├── cli-queries.edn              # 推薦 ~/logseq/cli.edn 自訂 Datascript 查詢
    └── blocks/                      # 乾淨的 2 空格階層區塊範本（供 --blocks-file 使用）
```

---

## 授權條款 (License)

本專案採用 [MIT License](./LICENSE) 釋出，歡迎自由使用、改作與分享。

---

## 📮 聯絡與贊助 (Support)

如果您喜歡這組 Logseq 2.0 Skills，歡迎透過以下方式聯繫作者或給予支持：

* **作者**: Linkc
* **個人網站**: [Linkc Portal](https://gavintux.github.io/yi/)
* **Blog**: [Linkc's Blog](https://2blog.ilc.edu.tw/linkc/)

<a href="https://www.buymeacoffee.com/gavintux" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" style="height: 60px !important;width: 217px !important;" ></a>
