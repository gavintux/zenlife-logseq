---
name: logseq-wikilink-expander
description: Expand unresolved [[wikilinks]] and empty pages in a Logseq 2.0.4 DB Graph into structured atomic pages via official `logseq` CLI (`show`, `search page`, `list page`, `upsert tag`, `upsert page`, `upsert block --blocks-file`), applying typed Schema Tags (Book, Author, Person, Trip, Attraction, Place, Note) with full-DB duplicate detection and safe read/write boundaries. 專門負責在 Logseq 2.0.4 DB Graph 中展開未建立的雙向連結（[[詞彙]]）或填補空白頁面，透過官方 logseq CLI 進行全資料庫防重檢查後，套用對應強型別標籤（Book、Author、Person、Trip、Attraction、Place、Note）建立結構化原子頁面；當使用者輸入「解釋 <頁面名>」「展開雙向連結」「expand wikilinks」時啟用。
version: 2.0.0
---

# Logseq 2.0.4 Wikilink Expander（雙向連結擴充器 · DB Graph 版）

## 1. 系統定位與共存邊界

本技能透過 **Logseq 2.0.4 官方 CLI (`logseq`)** 補齊 DB Graph 中尚未建立內容的原子概念／名詞頁面，避開既有 `Wiki` 百科條目與已手寫頁面，絕不覆蓋既有資料。

## 2. Trigger Phrases（觸發指令）
* `解釋 <頁面名稱>`
* `展開雙向連結 <頁面名稱>`
* `expand wikilinks in <頁面名稱>`

## 3. Core Execution Workflow（執行流程）

### Step 1：讀取來源頁面與全 DB 存在性檢查

1. **讀取目標頁面**：
   ```bash
   logseq show --graph "<graph_name>" --page "<頁面名稱>"
   ```
2. **空白頁面優先處理**：
   - 若該頁面完全沒有子區塊，將頁面名稱本身視為唯一待解釋詞彙，直接跳至 Step 2 寫入區塊。
3. **雙向連結提取與正規化**：
   - 掃描所有 `[[...]]` 連結；忽略 `((uuid))` 區塊參照、日期頁連結與附件連結；去重保留順序。
4. **全 DB 存在性檢查（防重複／防覆蓋）**：
   - 針對每個候選詞彙執行：
     ```bash
     logseq search page --graph "<graph_name>" --content "<詞彙>" -o json
     logseq show --graph "<graph_name>" --page "<詞彙>"
     ```
   - 若 DB 中該頁面**已存在且有實質內容**（含已掛載 `Wiki` 標籤的同名條目）→ **跳過**，嚴禁覆蓋。
   - 若不存在或為空殼頁面 → 列入待建立清單。

### Step 2：類別判斷與 Logseq 2.0.4 Schema Tag 對應

| 實體類別 | Schema Tag (`--update-tags`) | 撰寫視角與區塊骨架 |
| :--- | :--- | :--- |
| **書名** | `["Book"]` | 核心論點、關鍵架構、閱讀啟發（參考 `templates/Book Template.md`） |
| **作者** | `["Author"]` | 寫作風格、代表作、核心觀點（參考 `templates/Author Template.md`） |
| **人物** | `["Person"]` | 背景經歷、核心貢獻與啟發（參考 `templates/People Template.md`） |
| **旅程** | `["Trip"]` | 行程節奏、動線與行前建議（參考 `templates/Trip Template.md`） |
| **景點** | `["Attraction"]` | 現場亮點、交通與造訪 Tips（參考 `templates/Attraction Template.md`） |
| **地名** | `["Place"]` | 地理位置、文化歷史脈絡（參考 `templates/Place Template.md`） |
| **狀態／通用概念** | `["Note"]` | 本質定義、成因／運作原理、調節方法或應用案例（參考 `templates/Nouns Template.md`） |

### Step 3：透過 `logseq` CLI 寫入 DB Graph

先確保對應 Schema Tag 存在，再建立頁面並寫入結構化區塊樹（嚴格遵守不在 `--content` 塞 `#Tag` 或 `TODO`）：

```bash
logseq upsert tag --graph "<graph_name>" --name "<Tag>"
logseq upsert page --graph "<graph_name>" --page "<詞彙>" --update-tags '["<Tag>"]'
logseq upsert block --graph "<graph_name>" --target-page "<詞彙>" --blocks-file /tmp/expanded_blocks.md
```

- 缺乏確定資訊的欄位（如年份、ISBN、座標）一律留空，絕不捏造。
- 寫入完成後，簡潔回報每個新建／補齊的 DB 頁面名稱與綁定標籤。
