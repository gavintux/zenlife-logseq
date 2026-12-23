---
name: logseq-thinking-diagrams
description: Generate publication-grade Excalidraw visual thinking diagrams for Logseq 2.0.4 DB Graph using four zero-dependency Python 3 layout engines with strict geometric verification — Mind Maps, Concept Maps, Flowcharts / Swimlanes, and Systems Maps / Causal Loop Diagrams (CLD). Reads source outlines directly from Logseq 2.0.4 DB via `logseq show --page`, generates standard `.excalidraw` JSON (plus Animated `.animate.excalidraw`), and attaches the diagram natively into any DB page via `logseq upsert asset`. 專為 Logseq 2.0.4 DB Graph 打造的四大視覺思考繪圖技能：透過 `logseq show` 讀取 DB 頁面大綱、呼叫四顆零依賴 Python 3 引擎生成 `--strict` 零碰撞驗證之 `.excalidraw` 圖表，並透過 `logseq upsert asset` 原生匯入附掛至目標頁面。當使用者提到「繪製心智圖」「畫心智圖」「心智圖」「思維導圖」「Mind Map」「繪製概念圖」「畫概念圖」「概念圖」「Concept Map」「繪製流程圖」「畫流程圖」「流程圖」「泳道圖」「Flowchart」「繪製系統思考圖」「系統思考圖」「系統圖」「因果迴路圖」「CLD」「Systems Map」時啟用。
version: 2.0.0
---

# Logseq 2.0.4 Thinking Diagrams（四大視覺思考 Excalidraw 繪圖引擎 · DB 版）

將 Logseq 2.0.4 DB 頁面、大綱、會議紀錄或腦中靈感，直接轉化為**符合專業方法論、零重疊**的四大視覺思考 Excalidraw 圖表，並透過 `logseq upsert asset` 原生附掛至 DB Graph 頁面：

1. **心智圖（Mind Map）** — `scripts/mindmap_engine.py`
2. **概念圖（Concept Map）** — `scripts/conceptmap_engine.py`
3. **流程圖／跨功能泳道圖（Flowchart）** — `scripts/flowchart_engine.py`
4. **系統思考圖／因果迴路圖（Systems Map / CLD）** — `scripts/systems_map_engine.py`

四顆引擎皆採**純 Python 3 標準函式庫**（零外部套件相依），內建安全 **8 碼英數文字 ID（`^[A-Za-z0-9]{8}$`）** 與 `--strict` 幾何／語意自動驗證，避免手寫裸 JSON 造成的文字位移、曲線打結或破圖。

---

## 第一步：判斷圖表類型與讀取規準

| 比較維度 | 心智圖 (Mind Map) | 概念圖 (Concept Map) | 流程圖 (Flowchart) | 系統思考圖 / CLD (Systems Map) |
| :--- | :--- | :--- | :--- | :--- |
| **拓撲結構** | 放射狀樹狀階層（Tree） | 由上而下真圖（允許多父與交叉連結） | 有向步驟、決策菱形與跨部門泳道 | 封閉回饋迴路（`R` / `B`） |
| **連線標註** | 階層隸屬＋虛線關連線 | **每條箭頭必填連接詞**構成命題 | 決策條件分支（`是`/`否`） | **極性（`+`/`−`）與時間延遲（`//`）** |
| **內建規準** | [`references/mindmap-rules.md`](./references/mindmap-rules.md) | [`references/conceptmap-rules.md`](./references/conceptmap-rules.md) | [`references/flowchart-rules.md`](./references/flowchart-rules.md) | [`references/systems-map-rules.md`](./references/systems-map-rules.md) |
| **執行引擎** | `scripts/mindmap_engine.py` | `scripts/conceptmap_engine.py` | `scripts/flowchart_engine.py` | `scripts/systems_map_engine.py` |

開始整理規格前，**務必先讀取對應的 `references/*-rules.md` 規準檔**。

---

## 第二步：從 Logseq 2.0.4 DB 擷取來源大綱（若來源為 DB 頁面）

```bash
logseq show --graph "<graph_name>" --page "<來源頁面名稱>" > /tmp/source_outline.md
```

---

## 第三步：呼叫對應引擎生成並通過 `--strict` 驗證

```bash
# 1. 心智圖（--mode logseq 預設輸出標準 .excalidraw JSON）
python3 <skill_dir>/scripts/mindmap_engine.py /tmp/source_outline.md \
  -o /tmp/主題.mindmap.excalidraw --mode logseq --strict

# 2. 概念圖
python3 <skill_dir>/scripts/conceptmap_engine.py /tmp/spec.json \
  -o /tmp/主題.conceptmap.excalidraw --mode logseq --strict

# 3. 流程圖／泳道圖
python3 <skill_dir>/scripts/flowchart_engine.py /tmp/spec.json \
  -o /tmp/主題.flowchart.excalidraw --mode logseq --strict

# 4. 系統思考圖／因果迴路圖
python3 <skill_dir>/scripts/systems_map_engine.py /tmp/spec.json \
  -o /tmp/主題.systems-map.excalidraw --mode logseq --strict
```

> 亦支援 `--mode standard`（`.excalidraw` 拖入 [excalidraw.com](https://excalidraw.com)）與 `--mode animated`（`.animate.excalidraw` 拖入 [excalidraw-animate](https://dai-shi.github.io/excalidraw-animate/) 匯出動畫）。**禁止手寫裸 Excalidraw JSON 跳過引擎**。

---

## 第四步：透過 `logseq upsert asset` 原生附掛至 Logseq 2.0.4 DB 頁面

引擎通過 `--strict` 驗證後，可選擇將產出的 `.excalidraw` 檔案原生匯入 Logseq 2.0.4 DB 並附掛至目標頁面（同時亦保留一份本機副本供需要時於 excalidraw.com 或 Excalidraw DB 外掛開啟）：

```bash
logseq upsert asset \
  --graph "<graph_name>" \
  --path "/tmp/主題.mindmap.excalidraw" \
  --target-page "<來源頁面或目標頁面>"
```

完成後簡潔回報：圖表類型、`--strict` 驗證摘要、本機 `.excalidraw` 路徑與已附掛的 Logseq DB 頁面名稱。
