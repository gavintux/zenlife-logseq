# Logseq 2.0.4 DB 名片強型別 Schema 與 Payload 規格

本文件記錄 `logseq-import-card` 在 **Logseq 2.0.4 DB Graph** 中的強型別屬性、標籤 Schema、`write_card.py` Payload 格式與原生 Table View 檢視方式。

---

## 1. Contact 標籤強型別屬性規格（`logseq upsert property` / `upsert tag`）

`write_card.py` 會自動呼叫 `logseq upsert property` 與 `logseq upsert tag --name Contact --add-properties [...]` 確保 Schema 存在，並透過 `logseq list property --with-type --include-built-in -o json` 動態對應真實屬性 `:ident`：

| 屬性名稱 | Logseq 2.0 型別 | 基數 (Cardinality) | 範例 | 說明 |
| :--- | :---: | :---: | :--- | :--- |
| `type` | `default` | `many` | `["廠商服務"]` | 標準人脈分類（可複選） |
| `org` | `default` | `many` | `["範例建築師事務所"]` | 公司／學校／機關名稱 |
| `department` | `default` | `one` | `"專案規劃組"` | 部門／處室 |
| `job-title` | `default` | `one` | `"主持建築師"` | 職稱／頭銜 |
| `mobile` | `default` | `one` | `"0912-345-678"` | 手機號碼 |
| `phone` | `default` | `one` | `"02-2345-6789 #102"` | 公司市話（含分機） |
| `email` | `default` | `one` | `"david@example.com"` | 電子郵件 |
| `line-id` | `default` | `one` | `"david_arch"` | LINE ID |
| `website` | `url` | `one` | `"https://example.com"` | 公司官網／個人頁 |
| `loc` | `default` | `many` | `["台北"]` | 所在縣市 |
| `address` | `default` | `one` | `"台北市信義區範例路一段100號"` | 名片完整地址 |
| `topics` | `default` | `many` | `["建築工程", "空間設計"]` | 對方專長或關注主題 |
| `introduced-by` | `default` | `many` | `["陳經理"]` | 介紹人／牽線人 |
| `first-met` | `date` | `one` | `"2026-12-05"` | 初次見面日期 |
| `last-met` | `date` | `one` | `"2026-12-05"` | 最近見面日期 |
| `met-dates` | `date` | `many` | `["2026-12-05", "2027-01-18"]` | 歷次見面日期清單 |
| `met-context` | `default` | `one` | `"年度產業交流會"` | 初次見面場景 |
| `related` | `default` | `many` | `["空間改造專案"]` | 關聯專案或事件 |
| `description` | 內建 (`:logseq.property/description`) | `one` | `"資深建築師，專長老屋改造"` | 一句話記憶點 |

---

## 2. 建議人脈分類（`type`）

- `教育學術`、`客戶夥伴`、`公部門機關`、`廠商服務`、`講師專家`、`社群協會`、`親友生活`

---

## 3. `scripts/write_card.py` JSON Payload 格式

```json
{
  "name": "王大明",
  "page_name": "王大明",
  "aliases": ["David Wang"],
  "type": ["廠商服務"],
  "org": ["範例建築師事務所"],
  "department": "專案規劃組",
  "job_title": "主持建築師",
  "mobile": "0912-345-678",
  "phone": "02-2345-6789 #102",
  "email": "david@example.com",
  "line_id": "david_arch",
  "website": "https://example.com",
  "loc": ["台北"],
  "address": "台北市信義區範例路一段100號",
  "topics": ["建築工程", "空間設計"],
  "introduced_by": ["陳經理"],
  "related": ["空間改造專案"],
  "meeting_date": "2026-12-05",
  "meeting_label": "初次見面",
  "met_context": "空間改造專案場勘",
  "meeting_summary": "討論空間採光與木質書架規劃，風格務實好溝通。",
  "followup": "下週五前提供初步平面構想圖",
  "description": "資深建築師，專長空間美學與老屋改造",
  "remarks": [
    "喜歡攝影與爬山",
    "LINE 聯絡回應很快"
  ],
  "front_image": "/path/to/front.jpg",
  "back_image": "/path/to/back.jpg",
  "inbox_source_files": [
    "/Users/you/logseq/00inbox/cards/IMG_001.HEIC",
    "/Users/you/logseq/00inbox/cards/2026-12-05.md"
  ]
}
```

---

## 4. 在 Logseq 2.0.4 中檢視人脈資料庫

在 Logseq 2.0.4 中，**不需額外建立查詢頁面**：
1. 點擊左側欄或搜尋開啟 **`Contact`** 標籤頁。
2. 切換為 **Table View（表格視圖）**，即可直接顯示所有聯絡人的 `type`、`org`、`job-title`、`mobile`、`last-met`、`description`，並可依分類分組、依最近見面日排序或篩選地區與專長！
3. 命令列快速檢視全部人脈：
   ```bash
   logseq list node --graph "<graph_name>" --tags Contact
   ```
