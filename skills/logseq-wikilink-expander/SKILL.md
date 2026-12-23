---
name: logseq-wikilink-expander
description: Expand unresolved [[wikilinks]] and empty Markdown pages in a Logseq Graph into structured atomic Logseq pages (with key:: value page properties, Tab-indented outliner blocks, and native Logseq Queries) using customizable entity templates (books, authors, people, trips, attractions, places, states, and concepts), with full-graph duplicate and namespace (___) detection and safe read/write boundaries. 專門負責在 Logseq Graph 中展開未建立的雙向連結（[[詞彙]]）或填補空白頁面，全圖譜存在性檢查防重（自動比對命名空間 ___ 編碼與大小寫）後套用對應範本建立 Logseq 原生大綱原子頁面；當使用者輸入「解釋 @xxx.md」「展開雙向連結」「expand wikilinks」時啟用。
---

# Logseq Wikilink Expander（雙向連結擴充器）

## 1. 系統定位與共存邊界 (System Scope & Coexistence)

本技能專門負責補齊 Logseq Graph 中尚未建立的原子概念／名詞頁面，或直接填補空白頁面；若 Graph 同時維護知識百科命名空間（如 `wiki/` → `pages/wiki___*.md`），本技能會自動避開既有頁面，互不干擾：

| 模組 | 觸發條件 | 核心職責 | 讀寫權限與路徑 | 屬性規範 |
| :--- | :--- | :--- | :--- | :--- |
| **Graph 既有 `wiki/` 命名空間（若存在）** | 既有知識編譯流程 | 維護百科索引與長篇編譯頁面（`pages/wiki___*.md`） | 僅由原流程維護，本技能唯讀避讓 | 依該 Graph 既有規範 |
| **Wikilink Expander (`SKILL.md`)** | `解釋 @<file>.md`<br>`解釋 <頁面名>`<br>`展開雙向連結` | 補齊頁面或 Journal 中未建立的原子概念／名詞頁面，或直接填補空白頁面 | **僅寫入 `pages/`**（無命名空間為 `pages/<詞彙>.md`，含命名空間 `A/B` 轉為 `pages/A___B.md`；目標為空白檔則回寫原檔） | 嚴格套用 Logseq `key:: value` 頁面屬性與大綱範本 |

## 2. Trigger Phrases（觸發指令）

* `解釋 @<filename>.md`
* `解釋 <頁面名稱>`
* `展開雙向連結 <filename>.md`
* `expand wikilinks in <filename>.md`

## 3. Environment Context（環境與路徑參數）

* **Graph Root**: 動態偵測當前工作目錄（或依使用者指定／環境變數 `LOGSEQ_GRAPH` 為準）。
* **Template Source**: 優先查找目標 Graph 的 `pages/Templates___*.md` 或 `pages/Templates.md`，若無對應範本則退回使用本技能內建 `templates/`（命名規則為 `<Template Name>.md`，採用 Logseq 原生屬性與 Queries）。
* **Output Destination**: Logseq 標準 `pages/` 目錄（將頁面名中的 `/` 編碼為 `___`；一般詞彙如 `[[第一性原理]]` 直接輸出至 `pages/第一性原理.md`，與點擊 Logseq 未建立連結時的預設檔名完全一致）。
* **Safe Boundaries**:
  * 嚴禁主動修改或覆蓋任何既有手寫頁面、`journals/` 與 `pages/wiki___*.md`。
  * 僅允許在 `pages/` 建立新頁面，或在原目標檔案確認為**完全空白**時進行回寫。

## 4. Core Execution Workflow（執行流程）

### Step 1：讀取、正規化與全圖譜存在性檢查

1. **讀取目標檔案**：讀取使用者指定的 Logseq 頁面或 Journal 檔案（優先查找 `pages/` 與 `journals/`，支援將 `A/B` 轉為 `A___B.md` 搜尋）。
2. **空白檔案優先處理**：
   * 若目標檔案內容為空（或僅有空白字元／單純一個空 `- `）：將目標頁面名（去除 `.md` 並將 `___` 還原為 `/`）視為唯一待解釋詞彙，直接跳至 **Step 2**。
   * 完成後將生成內容**回寫至該空白原檔案路徑**，終止流程。
3. **雙向連結提取與正規化**：
   * 若檔案有內文，掃描所有 `[[...]]` 雙向連結（亦識別 Logseq 別名語法 `[顯示文字]([[目標詞彙]])`）。
   * **忽略非概念連結**：
     * 略過區塊參照 `((uuid))`
     * 略過日期連結（如 `[[2026-12-23]]`、`[[Dec 23rd, 2026]]`）
     * 略過附件／畫布連結（如 `[[draws/...]]`、`[[../assets/...]]`）
     * 略過空連結（`[[]]`）與純錨點
   * **去別名／錨點**：若出現 `[[目標詞彙|顯示文字]]` 或 `[[目標詞彙#章節]]`，正規化提取 `目標詞彙`。
   * 對提取出的目標詞彙進行去重（保留首次出現順序；比對時不分英文大小寫，符合 Logseq 頁面名稱不區分大小寫特性）。
4. **全圖譜存在性檢查（避免重複建檔）**：
   * 檢索整個 Graph 的 `pages/`（以及各頁面的 `alias::` / `title::` 屬性）與 `journals/` 是否已存在同名頁面（包含 `wiki___<詞彙>.md`、`wiki___概念___<詞彙>.md` 或對應 `___` 命名空間檔名）：
     * **若已存在於 Graph**：**跳過該詞彙**，嚴禁覆蓋既有頁面。
     * **若全圖譜皆不存在**：列入「待建立清單」，依序進入 **Step 2**。

### Step 2：類別判斷、模板對應與撰寫視角

針對待建立清單中的詞彙，判斷其最貼切之分類，套用對應的範本與視角。遇到複合特徵時依序判定：

1. **書名（Books）** → `Book Template`
   * **判定**：專書、書籍、著作出版品。
   * **視角**：梳理核心論點／故事主軸、關鍵架構與閱讀啟發；保留範本的 Logseq 屬性與大綱結構。
2. **作者（Authors）** → `Author Template`
   * **判定**：明確以著作、出版、文學創作或思想論著為主的人物（優先於一般人名）。
   * **視角**：整理寫作風格、代表作與核心觀點（範本內含 Logseq Query 自動列出該作者書籍）。
3. **人名（People）** → `People Template`
   * **判定**：導師、專家學者、合作對象、歷史人物、各領域代表人物（非專注寫作者）。
   * **視角**：背景經歷、核心貢獻與啟發（範本內含 Logseq Query 自動列出相關會議）。
4. **旅程／行程（Trips）** → `Trip Template`
   * **判定**：多日行程、特定旅行主題企劃、移動路線規劃。
   * **視角**：行程節奏、亮點動線、時地安排與實用行前建議。
5. **旅遊景點（Attractions）** → `Attraction Template`
   * **判定**：具體參訪地點、地標園區、觀光景點、特定場館。
   * **視角**：旅遊體驗視角，提供現場亮點、造訪 Tips、交通與實地感受。
6. **地名（Places）** → `Place Template`
   * **判定**：城市、國家、行政區、歷史街區、建築本體或具文化空間之宏觀場所。
   * **視角**：地理位置、文化歷史脈絡、代表風貌；填寫 `address::`、`architect::`、`coordinates::` 等欄位（無明確資訊則留空）。
7. **狀態描述（States）** → `States Template`
   * **判定**：身心感受、心理狀態、工作／生活模式、情境氛圍（如「心流」、「資訊焦慮」、「倦怠」）。
   * **視角**：領域專家視角，剖析狀態特徵、成因、觸發情境與具體調節／因應案例。
8. **名詞（Nouns）** → `Nouns Template`
   * **判定**：通用概念、方法論、專業術語、框架、具體或抽象物件（預設通用分類）。
   * **視角**：概念專家視角，清晰定義本質、運作原理、邊界條件與應用案例。

### Step 3：Logseq 屬性與標籤安全原則

* **嚴格採用 Logseq 原生屬性**：頁面頂部使用 `key:: value`（不使用 YAML `---`），將日期填入 `[[YYYY-MM-DD]]`，正文使用 `- ` 與 Tab 縮排大綱。
* **避開系統保留屬性誤用**：不要將 `title::` 當成書名或職稱覆寫頁面標題（書名本身即頁面檔名，職稱用 `job-title::`）。
* **維持既有系統隔離**：不擅自加上 `wiki` 專用標籤。
* **事實求是與禁造標籤**：
  * 若範本欄位（如年份、座標、ISBN 等）缺乏確定資訊，**一律留空**，絕不捏造虛假數據。
  * **嚴禁自行發明新標籤**；僅保留範本預設標籤或沿用 Graph 內既有常用標籤。

### Step 4：內容撰寫與知識連結精神

* 遵循原子化頁面（Atomic Notes）與常青筆記（Evergreen Notes）精神：篇幅專注精煉、概念獨立、適合大綱層級閱讀。
* **互通雙向連結**：正文中若提及 Graph 內既有的其他概念，自然使用 `[[概念名稱]]` 相互串連，打造有機交織的知識圖譜。

## 5. Output Format & Constraints（輸出規範）

* **零冗餘對話**：嚴禁輸出「好的」、「為您整理如下」等開場白或說明客套話。
* **直接輸出成果**：每頁輸出完整的 Logseq `key:: value` 頁面屬性與大綱正文。
* **多詞彙批次輸出**：若有多個詞彙需建立，依提取順序連續輸出各頁面，並在各頁末尾清楚標註路徑。
* **結尾路徑指令標記**（每頁末尾必須獨立附上）：
  * 新建雙向連結頁面：`Path: pages/{{ENCODED_PAGE_NAME}}.md`（命名空間 `/` 轉 `___`）
  * 空白檔案回寫：`Path: {{ORIGINAL_FILE_PATH}}`
