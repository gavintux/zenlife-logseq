# logseq-import-card

將實體名片照片（手機拍照同步或電腦既有圖檔）透過多模態 AI 辨識，自動整理進 Logseq Graph 的人脈名片管理 Skill。採用 Logseq 原生命名空間（`pages/02領域___人脈名片___<姓名>.md`）、`key:: value` 頁面屬性、大綱區塊與 Datalog Queries 多維查詢，並支援指定任何 Logseq Graph 路徑。

## 核心特色

- **兩大完整情境**：
  1. **手機拍照匯入**：手機透過 iOS 捷徑或檔案同步（iCloud Drive / Syncthing / Git）將名片正反面與一句語音備註存至 `00inbox/cards/`，回電腦說一聲「處理收件匣名片」即可批次辨識歸檔。
  2. **電腦圖片匯入**：支援單張、雙面正反合併或整個資料夾批次匯入（支援 `.jpg` / `.png` / `.webp` / iPhone `.heic` 自動轉檔）。
- **Logseq 原生格式與防踩雷設計**：
  - 使用 `job-title::` 取代 `title::`，避免覆寫 Logseq 頁面標題；
  - 使用 `alias::` 支援英文名／綽號搜尋；
  - 圖片歸檔至 `assets/cards/` 並以 `![名片正面](../assets/cards/...)` 嵌入 `collapsed:: true` 折疊區塊；
  - 日期皆為 `[[YYYY-MM-DD]]`，自動與 Journal 雙向連結。
- **重複聯絡人偵測 & 再次見面追蹤**：自動比對姓名、別名、手機、市話、Email、LINE ID；認識過的人會自動改為追加「見面與互動紀錄」、刷新 `last::` 與 `met-dates::`，若職稱或公司異動也會自動紀錄歷史脈絡。
- **Logseq Queries 多維總覽**：內建 `00人脈名片總覽.md` 與 `Queries-Cards.md` 提供「全部名片表格、依分類篩選、近期見面、依地區／專長、久未聯繫」等原生查詢。
- **安全與零外部依賴**：Python 腳本僅使用標準函式庫（搭配 macOS 內建 `sips` / `mdls`），寫入前強制預覽確認，絕不誤刪電腦原檔。

## 專案結構

```text
logseq-import-card/
├── SKILL.md                       # Skill 核心操作指南
├── README.md                      # 專案說明
├── assets/
│   ├── Card Template.md           # Logseq 名片頁面範本（含 template:: Card）
│   ├── 00人脈名片總覽.md            # 人脈命名空間總覽頁（內含 Datalog Queries）
│   └── Queries-Cards.md           # 進階人脈查詢範本集（依分類／近期／久未聯繫）
├── references/
│   ├── mobile-workflow.md         # 手機拍照與 iOS 捷徑設定指南
│   └── schema-and-queries.md      # 屬性規格、分類清單與 JSON Payload 說明
└── scripts/
    ├── prepare_cards.py           # 掃描收件匣/電腦圖檔、讀 EXIF、HEIC 轉預覽 JPG
    ├── find_existing_cards.py     # 掃描現有名片，偵測重複聯絡人與再次見面
    └── write_card.py              # 安全建立/更新名片頁面、歸檔圖片與收件匣
```

## 快速使用範例

```text
# 情境 01：處理手機拍進 00inbox/cards/ 的名片
處理收件匣名片

# 情境 02：匯入電腦內的單張、雙面或資料夾名片
匯入名片 ~/Downloads/card_front.heic ~/Downloads/card_back.heic，今天在產業交流會認識的
匯入名片 ~/Downloads/名片批次/

# 情境 03：記錄既有聯絡人再次見面（無新名片照）
記錄再次見面：今天和王大明開會討論圖書館整修進度，下週五確認報價
```
