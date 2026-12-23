# Logseq 名片資料結構、屬性標準與 Queries 規格

本文件記錄 `logseq-import-card` 的完整 Schema、分類規範、`write_card.py` Payload 格式與 Logseq Datalog Queries 設計。

---

## 1. 目錄與命名約定（Logseq Graph 標準）

| 項目 | 路徑（相對於 Graph 根目錄） | Logseq 頁面／命名規則 |
| :--- | :--- | :--- |
| 名片頁面 | `pages/02領域___人脈名片___<姓名>.md` | 頁面名 `[[02領域/人脈名片/<姓名>]]`；若同名同姓為 `<姓名> (<組織簡稱>)` |
| 名片總覽頁 | `pages/02領域___人脈名片___00人脈名片總覽.md` | 內含原生 Datalog Queries 多維視圖 |
| 名片影像附件 | `assets/cards/` | `YYYY-MM-DD_<姓名>_正.jpg`、`YYYY-MM-DD_<姓名>_反.jpg` |
| 手機收件匣 | `00inbox/cards/` | 手機拍照／快速筆記暫存區（建議於 `logseq/config.edn` 加入 `:hidden`） |
| 收件匣歸檔區 | `00inbox/_archive/cards/YYYY-MM-DD/` | 處理完成後自動移入，避免誤刪 |
| 名片範本 | `pages/Templates___Card.md`（或整合進 `pages/Templates.md`） | 含 `template:: Card` 屬性，供 `/template` 呼叫 |

---

## 2. Logseq 頁面屬性完整規格（`key:: value`）

遵循 Logseq 原生屬性規範（全小寫 kebab-case 鍵名、日期為 `[[YYYY-MM-DD]]`、多值實體以逗號分隔 `[[雙向連結]]`）：

> ⚠️ **重要避雷**：Logseq 將 `title::` 保留作為「覆寫頁面顯示名稱」用途，因此本規範將職稱欄位定為 `job-title::`（Payload JSON 中傳入 `job_title` 或 `title` 皆會自動轉存為 `job-title::`），確保頁面名稱維持聯絡人本名。

| 鍵名 | 範例 | 說明 |
| :--- | :--- | :--- |
| `categories::` | `[[People]]` | 固定值，方便與人物總覽查詢聯動 |
| `type::` | `[[廠商服務]]` | 標準人脈分類（雙向連結，多值逗號分隔） |
| `created::` | `[[2026-12-05]]` | 筆記建立日期（自動連結至當日 Journal） |
| `updated::` | `[[2026-12-05]]` | 最後修改日期 |
| `first-met::` | `[[2026-12-05]]` | 初次見面日期 |
| `last::` | `[[2026-12-05]]` | 最近見面日期 |
| `met-dates::` | `[[2026-12-05]], [[2027-01-18]]` | 歷次見面日期清單 |
| `met-context::` | `年度產業交流會` | 初次見面場景 |
| `alias::` | `David Wang` | Logseq 原生別名屬性（英文名、綽號、舊名） |
| `org::` | `[[OO建築師事務所]]` | 公司／學校／機關雙向連結 |
| `department::` | `專案規劃部` | 部門／處室 |
| `job-title::` | `主持建築師` | 職稱／頭銜（避開 Logseq 保留字 `title`） |
| `mobile::` | `0912-345-678` | 手機號碼 |
| `phone::` | `02-2345-6789 #102` | 公司市話（含分機） |
| `email::` | `david@example.com` | 電子郵件 |
| `line-id::` | `david_arch` | LINE ID |
| `website::` | `https://example.com` | 公司官網／個人頁 |
| `loc::` | `[[台北]]` | 所在縣市雙向連結 |
| `address::` | `台北市信義區範例路一段100號` | 名片完整地址 |
| `topics::` | `[[建築工程]], [[空間設計]]` | 對方專長或關注主題 |
| `introduced-by::` | `[[陳經理]]` | 介紹人／牽線人 |
| `cover::` | `../assets/cards/2026-12-05_王大明_正.jpg` | 名片正面原圖相對路徑 |
| `card-back::` | `../assets/cards/2026-12-05_王大明_反.jpg` | 名片反面原圖相對路徑 |
| `description::` | `資深建築師，專長空間美學與老屋改造` | 一句話記憶點（表格視圖快速辨識） |
| `related::` | `[[空間改造專案]]` | 關聯專案或事件 |
| `tags::` | `#contact` | 固定含 `#contact` |

---

## 3. 建議人脈分類（`type::`，可依個人需求自訂）

- `[[教育學術]]`：教師、教授、研究員、教育機構與教育基金會夥伴
- `[[客戶夥伴]]`：合作客戶、策略夥伴、專案聯絡人、在地社區與組織代表
- `[[公部門機關]]`：政府局處、公所、民意代表、公務與法人機構
- `[[廠商服務]]`：工程建築、資訊系統、出版印刷、設計行銷、設備維護等服務商
- `[[講師專家]]`：研習講師、顧問、作家、醫師、律師、會計師、各領域專家
- `[[社群協會]]`：開放源碼／AI 社群、公益團體、專業協會與同業公會夥伴
- `[[親友生活]]`：親友、同學、興趣同好、日常生活往來

> 若遇跨身份（例如某人既是協會夥伴又是合作廠商），直接在 `type::` 填入 `[[社群協會]], [[廠商服務]]` 即可。

---

## 4. `scripts/write_card.py` JSON Payload 格式

```json
{
  "name": "王大明",
  "filename": "王大明",
  "aliases": ["David Wang"],
  "type": ["[[廠商服務]]"],
  "org": ["[[範例建築師事務所]]"],
  "department": "專案規劃組",
  "job_title": "主持建築師",
  "mobile": "0912-345-678",
  "phone": "02-2345-6789 #102",
  "email": "david@example.com",
  "line_id": "david_arch",
  "website": "https://example.com",
  "loc": ["[[台北]]"],
  "address": "台北市信義區範例路一段100號",
  "topics": ["[[建築工程]]", "[[空間設計]]"],
  "introduced_by": ["[[陳經理]]"],
  "related": ["[[空間改造專案]]"],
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
    "/path/to/your-graph/00inbox/cards/IMG_001.HEIC",
    "/path/to/your-graph/00inbox/cards/2026-12-05.md"
  ]
}
```

- 在 `update` 模式下：只需填入本次新見面的 `meeting_date`、`meeting_label`（預設 `再次見面`）、`met_context`、`meeting_summary`、`followup`、新的 `remarks` 以及有變動的欄位（若有換新名片再傳入 `front_image`/`back_image`），未填入的舊欄位都會安全保留。

---

## 5. Logseq Queries 視圖總覽（取代 Obsidian Bases）

位於 `assets/00人脈名片總覽.md` 與 `assets/Queries-Cards.md`：
1. **全部名片（表格模式）**：以 `{{query (and (page-tags [[contact]]) (not (page-property :template)))}}` 或 Advanced Query 表格呈現姓名、分類、組織、職稱、手機、最近見面與備註摘要。
2. **依分類篩選**：在任意分類頁面（如 `pages/廠商服務.md`）加入 `{{query (and (page-tags [[contact]]) (page-property :type [[廠商服務]]))}}` 自動帶出該分類所有名片。
3. **近期見面**：依 `last` 屬性排序列出最近互動聯絡人。
4. **依地區與專長**：搭配 `page-property :loc` 與 `:topics` 快速找人。
5. **相關會議反向追蹤**：在每張名片頁面底部內建 `{{query (and (page-property :categories [[Meetings]]) <% current page %>)}}`（或查 `people` 屬性），自動彙整所有與該聯絡人相關的會議紀錄！
