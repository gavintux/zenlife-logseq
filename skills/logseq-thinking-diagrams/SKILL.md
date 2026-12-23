---
name: logseq-thinking-diagrams
description: Generate publication-grade Excalidraw visual thinking diagrams natively for Logseq (draws/*.excalidraw embedded via [[draws/...excalidraw]] with Logseq built-in /Draw Excalidraw), Standard (.excalidraw), Animated (.animate.excalidraw), or Obsidian (.excalidraw.md) formats using four zero-dependency Python 3 layout engines with strict geometric verification — Mind Maps (underline nodes, 9-point Smoothstep monotonic curves, Six Thinking Hats colors, summary brackets, standalone floating topics, smart direct/outer cross-links), Concept Maps (Joseph D. Novak focus question, top-down true graph, mandatory proposition linking words, dashed cross-links), Flowcharts (ISO 5807 9 standard shapes, cross-functional swimlanes, outer-corridor loop-backs), and Systems Maps / Causal Loop Diagrams (neutral variables, unidirectional +/- polarity arrows, R/B parity verification, delay marks, stock/goal/intervention nodes, system narrative). 專為 Logseq 原生內建 Excalidraw（/Draw）打造的四大視覺思考繪圖技能，內建四顆零依賴 Python 3 排版與自動碰撞驗證引擎：心智圖、概念圖、流程圖／泳道圖與系統思考圖／因果迴路圖，直接輸出至 draws/*.excalidraw 並於 Logseq 頁面以 [[draws/...]] 嵌入即開即編。當使用者提到「繪製心智圖」「畫心智圖」「心智圖」「思維導圖」「Mind Map」「繪製概念圖」「畫概念圖」「概念圖」「Concept Map」「繪製流程圖」「畫流程圖」「流程圖」「泳道圖」「Flowchart」「繪製系統思考圖」「系統思考圖」「系統圖」「因果迴路圖」「CLD」「Systems Map」時啟用。
version: 1.1.0
---

# Logseq Thinking Diagrams（四大視覺思考 Excalidraw 繪圖引擎）

將 Logseq 頁面、大綱、會議紀錄或腦中靈感，直接轉化為**符合專業方法論、零重疊、可在 Logseq 原生內建 Excalidraw（`/Draw`）立即檢視與拖拉編輯**的四大視覺思考圖表：

1. **心智圖（Mind Map）** — `scripts/mindmap_engine.py`
2. **概念圖（Concept Map）** — `scripts/conceptmap_engine.py`
3. **流程圖／跨功能泳道圖（Flowchart）** — `scripts/flowchart_engine.py`
4. **系統思考圖／因果迴路圖（Systems Map / CLD）** — `scripts/systems_map_engine.py`

> **Logseq 原生優勢**：Logseq 內建 Excalidraw 畫板（無須安裝任何第三方外掛！），只要將標準 `.excalidraw` JSON 檔案存放在 Graph 根目錄的 `draws/` 資料夾中，在任意 Logseq 頁面或 Journal 區塊寫入 `[[draws/主題.mindmap.excalidraw]]`，即可直接在頁內互動渲染、縮放與雙擊編輯！

四顆引擎皆採**純 Python 3 標準函式庫**（零外部套件相依），內建安全 **8 碼英數文字 ID（`^[A-Za-z0-9]{8}$`）** 與 `--strict` 幾何／語意自動驗證，避免手寫裸 JSON 造成的文字位移、曲線打結或破圖。

---

## 第一步：判斷圖表類型（四圖選型速查）

若使用者已明確指定圖種，直接進入對應引擎；若使用者只說「幫我把這篇筆記畫成圖」，依內容性質主動選擇最適合的一種：

| 比較維度 | 心智圖 (Mind Map) | 概念圖 (Concept Map) | 流程圖 (Flowchart) | 系統思考圖 / CLD (Systems Map) |
| :--- | :--- | :--- | :--- | :--- |
| **拓撲結構** | **放射狀樹狀階層（Tree）**：單一中心順時鐘展開 | **由上而下真圖（True Graph）**：允許多父節點與交叉連結 | **有向步驟與條件分支**：起止、步驟、決策菱形、跨部門泳道 | **封閉回饋迴路**：增強迴路 (`R`) 與調節迴路 (`B`) |
| **連線標註** | 階層隸屬（跨階層另以虛線標示關聯） | **每條箭頭必填連接詞**，組成完整命題 | 決策條件分支（`是`/`否`、`通過`/`退件`） | **極性（`+`/`−`）與時間延遲（`//`）** |
| **思考本質** | 快速發散、靈感捕捉、閱讀重點歸納 | 客觀知識架構、概念命題關係、本體統整 | 執行工序、SOP 審核、演算法、權責分工 | 複雜問題根因、動態回饋、副作用與槓桿點 |
| **內建規準** | [`references/mindmap-rules.md`](./references/mindmap-rules.md) | [`references/conceptmap-rules.md`](./references/conceptmap-rules.md) | [`references/flowchart-rules.md`](./references/flowchart-rules.md) | [`references/systems-map-rules.md`](./references/systems-map-rules.md) |
| **執行引擎** | `scripts/mindmap_engine.py` | `scripts/conceptmap_engine.py` | `scripts/flowchart_engine.py` | `scripts/systems_map_engine.py` |

---

## 第二步：載入對應規準（支援 Graph 自訂覆寫）

開始整理資料與組裝規格前，**務必先讀取對應的繪圖規準檔**：

1. **優先檢查 Graph 自訂覆寫**：若使用者目前 Graph 的 `.agents/rules/` 下存在對應規準檔（`mindmap-rules.md`、`conceptmap-rules.md`、`flowchart-rules.md`、`systems-map-rules.md`），或使用者另行指定個人規準頁面，優先讀取並遵循其最新設定。
2. **預設內建權威規準**：若 Graph 無自訂覆寫，直接讀取本技能 `references/` 下的對應規準檔作為唯一標準。

---

## 第三步：選擇輸出模式與儲存路徑

### 四種輸出模式（`--mode`）

| 觸發詞 | `--mode` | 副檔名建議 | 用途 |
| :--- | :--- | :--- | :--- |
| 預設、`Excalidraw`、一般畫圖指令 | `logseq`（預設） | `draws/<主題>.<type>.excalidraw` | 標準 Excalidraw JSON，直接存於 Logseq `draws/` 並以 `[[draws/...]]` 原生嵌入檢視與編修（免外掛！） |
| `標準 Excalidraw`、`standard excalidraw` | `standard` | `.<type>.excalidraw` | 純 JSON 檔，可直接拖入 [excalidraw.com](https://excalidraw.com) 開啟與分享 |
| `動畫圖`、`Excalidraw 動畫`、`animate` | `animated` | `.<type>.animate.excalidraw` | 內含 `customData.animate` 順序，可拖入 [excalidraw-animate](https://dai-shi.github.io/excalidraw-animate/) 匯出 SVG / WebM 動畫 |
| `Obsidian 相容`、`obsidian` | `obsidian` | `.<type>.excalidraw.md` | 向下相容輸出 Obsidian Excalidraw `.excalidraw.md` 格式 |

### 預設儲存位置
- 若使用者明確指定輸出路徑，依使用者指定路徑輸出。
- 若未指定且在 Logseq Graph 內（存在 `logseq/` 或 `pages/`），預設建立並存至 `draws/<主題>.<type>.excalidraw`，同時提供可直接貼入 Logseq 頁面或 Journal 的嵌入語法：`[[draws/<主題>.<type>.excalidraw]]`。
- 若使用者希望同時自動將圖表嵌入來源頁面底部，先確認後於來源頁面末尾追加 `- ## 視覺圖表\n\t- [[draws/<主題>.<type>.excalidraw]]`。

---

## 第四步：呼叫對應引擎生成並 `--strict` 驗證

> 以下範例以 `<skill_dir>` 代表本技能實際安裝目錄（通常為 `.agents/skills/logseq-thinking-diagrams` 或 `~/.agents/skills/logseq-thinking-diagrams`）。執行時請先定位本技能目錄，**禁止手寫裸 Excalidraw JSON 跳過引擎**。

### 1. 心智圖引擎（`scripts/mindmap_engine.py`）

完整落實 [`references/mindmap-rules.md`](./references/mindmap-rules.md) 十大規準與進階實務功能：≤9 字關鍵字（名詞為主、專名不拆詞）、MECE 分類、1 點鐘順時鐘展開、六頂思考帽主支同色、底線式分支節點、9 點 Smoothstep 零過衝曲線、分級字號（`24 / 20 / 16 / 14px`）、重點向量圖示、智慧虛線關連線、摘要弧形括號膠囊框與**獨立浮動主題（`floating_topics`）**。

- **方式 A｜Markdown／Logseq 大綱一鍵轉換**：
  ```bash
  python3 <skill_dir>/scripts/mindmap_engine.py \
    pages/某篇筆記.md \
    -o draws/主題.mindmap.excalidraw \
    --strict
  ```
  - 支援 `#` / `##` / `###` 標題與 Logseq `-` / `\t-` 縮排清單混排（會自動忽略開頭的 Logseq `key:: value` 屬性行）。
  - 節點行尾可加 `[dot]`、`[diamond]`、`[concentric]`、`[entangle]`、`[split]`、`[star]` 或 `==重點==` / `★` 附加重點向量圖示。
  - **摘要語法**：`- [摘要] 歸納文字`、`- [摘要:2] ...`、`- [摘要:1-3] ...`、單葉節點尾寫 `=> [摘要] ...`。
  - **獨立浮動主題語法**：於某 `## 主題名稱` 下方加上引用行 `> （浮動主題）`。
  - **跨階層關連線語法**：引用行 `> 關連線：節點A ↔ 節點B（選填標籤）`。

- **方式 B｜結構化 JSON 規格（推薦用於精準控管六頂思考帽配色、左右平衡配置、摘要、浮動主題與智慧關連線）**：
  ```bash
  python3 <skill_dir>/scripts/mindmap_engine.py - \
    -o draws/主題.mindmap.excalidraw \
    --strict << 'EOF'
  {
    "title": "高效筆記工作流",
    "center": { "label": "第二大腦", "subtitle": "記憶交給系統" },
    "branches": [
      {
        "label": "捕捉收集",
        "hat": "white",
        "side": "right",
        "children": [
          { "label": "語音隨記", "icon": "star" },
          { "label": "網頁剪藏" }
        ]
      },
      {
        "label": "知識沉澱",
        "hat": "blue",
        "side": "right",
        "children": [
          {
            "label": "原子頁面",
            "children": [
              { "label": "大綱區塊" },
              { "label": "雙向連結" }
            ],
            "summary": "可跨主題重組複用"
          }
        ]
      },
      {
        "label": "輸出創作",
        "hat": "green",
        "side": "left",
        "children": [
          { "label": "視覺圖表" },
          { "label": "個人短文" }
        ]
      }
    ],
    "cross_links": [
      { "from": "雙向連結", "to": "視覺圖表", "label": "結構外化" },
      { "from": "語音隨記", "to": "原子頁面", "route": "direct" }
    ]
  }
  EOF
  ```
- **常用參數**：`--mode logseq|standard|animated|obsidian`（預設 `logseq`）、`--base-font 20`（預設 `20`，自動換算 `24/20/16/14px`）、`--strict`。

---

### 2. 概念圖引擎（`scripts/conceptmap_engine.py`）

完整落實 [`references/conceptmap-rules.md`](./references/conceptmap-rules.md) 諾瓦克概念圖八大規準：頂部焦點問題、由上而下真圖階層（允許多父節點）、Barycenter 防交叉排序、**每條箭頭必填連接詞構成完整命題**、虛線跨分支交叉連結與連接詞膠囊自動避碰。

- **方式 A｜Markdown 大綱／行內命題一鍵轉換**：
  ```bash
  python3 <skill_dir>/scripts/conceptmap_engine.py \
    pages/某篇筆記.md \
    -o draws/主題.conceptmap.excalidraw \
    --strict
  ```
- **方式 B｜結構化 JSON 規格**：
  ```bash
  python3 <skill_dir>/scripts/conceptmap_engine.py - \
    -o draws/主題.conceptmap.excalidraw \
    --strict << 'EOF'
  {
    "title": "概念圖與有意義學習",
    "focus_question": "概念圖如何促進有意義的學習？",
    "nodes": [
      { "id": "cm", "label": "概念圖", "level": 0, "color": "blue" },
      { "id": "prop", "label": "命題結構", "level": 1, "color": "teal" },
      { "id": "prior", "label": "先前知識", "level": 1, "color": "green" },
      { "id": "ml", "label": "有意義學習", "level": 2, "color": "amber" }
    ],
    "edges": [
      { "from": "cm", "to": "prop", "label": "透過連接詞構成" },
      { "from": "cm", "to": "prior", "label": "外化並連結" },
      { "from": "prop", "to": "ml", "label": "促進" },
      { "from": "prior", "to": "ml", "label": "作為同化基礎" },
      { "from": "prop", "to": "prior", "label": "重組與校準", "cross_link": true }
    ]
  }
  EOF
  ```

---

### 3. 流程圖與泳道圖引擎（`scripts/flowchart_engine.py`）

完整落實 [`references/flowchart-rules.md`](./references/flowchart-rules.md) ISO 5807:1985 八大規準：完整實作九大幾何符號（`terminal`、`process`、`decision`、`io`、`predefined`、`database`、`document`、`manual`、`preparation`）、跨部門垂直泳道（`swimlanes`）、決策雙分支驗證與外側回溯通道（零穿框）。

- **方式 A｜Markdown 步驟清單一鍵轉換**：
  ```bash
  python3 <skill_dir>/scripts/flowchart_engine.py \
    pages/sop.md \
    -o draws/主題.flowchart.excalidraw \
    --strict
  ```
- **方式 B｜結構化 JSON 規格**：
  ```bash
  python3 <skill_dir>/scripts/flowchart_engine.py - \
    -o draws/主題.flowchart.excalidraw \
    --strict << 'EOF'
  {
    "title": "專案需求審核流程圖",
    "flowchart_type": "跨功能流程圖",
    "swimlanes": ["提案人", "產品負責人", "工程團隊"],
    "nodes": [
      { "id": "s1", "label": "開始：提交需求單", "shape": "terminal", "lane": "提案人" },
      { "id": "s2", "label": "撰寫規格與驗收標準", "shape": "document", "lane": "產品負責人" },
      { "id": "s3", "label": "技術評估是否可行？", "shape": "decision", "lane": "工程團隊" },
      { "id": "s4", "label": "排入迭代開發", "shape": "process", "lane": "工程團隊" },
      { "id": "s5", "label": "驗收上線結案", "shape": "terminal", "lane": "產品負責人" }
    ],
    "edges": [
      { "from": "s1", "to": "s2" },
      { "from": "s2", "to": "s3" },
      { "from": "s3", "to": "s2", "label": "否：調整規格" },
      { "from": "s3", "to": "s4", "label": "是：確認估時" },
      { "from": "s4", "to": "s5", "label": "完成交付" }
    ]
  }
  EOF
  ```

---

### 4. 系統思考圖／因果迴路圖引擎（`scripts/systems_map_engine.py`）

完整落實 [`references/systems-map-rules.md`](./references/systems-map-rules.md) 十大系統思考規準：中性可升降名詞變數、四種語意節點（`variable` / `stock` / `goal` / `intervention`）、單向平滑曲線箭頭（雙向自動反向彎曲、禁雙頭箭頭）、`+`/`−` 極性徽章、`//` 時間延遲、**自動驗算 `R/B` 負號奇偶**、自動迴路排版與底部系統敘事／基模／槓桿卡片。

- **方式 A｜輕量 Markdown / DSL 一鍵轉換**：
  ```bash
  python3 <skill_dir>/scripts/systems_map_engine.py \
    pages/systems-map.md \
    -o draws/主題.systems-map.excalidraw \
    --strict
  ```
- **方式 B｜結構化 JSON 規格**：同上使用 JSON（支援 `pos`、`stock`/`goal`/`intervention`、`highlight`、`delay`、`loops`）。

---

## 第五步：輸出回報與檢視指引

引擎以 `--strict` 通過並寫入檔案後，簡潔回報使用者：
1. **檔案路徑與圖表類型**（例如：`draws/主題.systems-map.excalidraw`，並簡述為何選用此圖種與核心結構）。
2. **Logseq 嵌入與開啟方式**：
   - **Logseq 模式（預設）**：在任意 Logseq 頁面或 Journal 區塊貼上 `[[draws/主題.systems-map.excalidraw]]` 即可直接頁內渲染與編輯（免外掛！）。
   - **Standard 模式**：拖入 [excalidraw.com](https://excalidraw.com) 開啟。
   - **Animated 模式**：拖入 [excalidraw-animate](https://dai-shi.github.io/excalidraw-animate/) 播放並匯出 SVG / WebM。
3. **驗證摘要**：說明 `--strict` 自檢結果（如零重疊、零過衝、`R/B` 迴路極性已通過驗算等），並詢問是否需要調整節點、配色或嵌入來源頁面。

---

## 選用進階設定：跨工具共用四份繪圖規準

本技能已將四份規準內建於 `references/`，安裝後即可開箱使用。若希望在 Graph 內跨所有視覺化技能一律強制遵守這四套思考圖表規準，可將 `references/*-rules.md` 複製到 Graph 的 `.agents/rules/` 目錄下。
