# logseq-import-card (Logseq 2.0.4 DB Graph)

將實體名片照片（手機拍照同步或電腦既有圖檔）透過多模態 AI 辨識，經由 **Logseq 2.0.4 官方 CLI (`logseq`)** 直接寫入 SQLite DB Graph 的人脈名片管理 Skill。

## 核心特色

- **原生 Logseq 2.0.4 強型別 Schema**：自動建立並維護 `Contact` 標籤與強型別屬性（`date`、`url`、`default`），在 Logseq 2.0.4 點擊 `Contact` 標籤即可直接使用原生資料庫表格視圖進行篩選與排序。
- **原生資產匯入 (`logseq upsert asset`)**：HEIC 自動轉 JPEG 並直接匯入 DB 資產庫附掛至聯絡人頁面。
- **原生任務追蹤 (`logseq upsert task`)**：若見面有後續跟進事項，直接建立結構化 Task，集中於 Logseq 2.0 任務清單追蹤。
- **防重複 & 再次見面追蹤**：透過 `logseq list node --tags Contact` 比對 DB 內所有既有聯絡人，認識過的人自動轉為 `update` 模式追加互動紀錄並記錄職稱／公司異動。
- **零外部相依**：純 Python 3 標準函式庫 ＋ Logseq 2.0.4 內建 CLI。

## 專案結構

```text
logseq-import-card/
├── SKILL.md                       # Skill 核心操作指南（Logseq 2.0.4 DB 版）
├── README.md                      # 專案說明
├── assets/
│   └── Card Template.md           # 聯絡人頁面大綱區塊範本（供 --blocks-file 使用）
├── references/
│   ├── mobile-workflow.md         # 手機拍照收件匣與 iOS 捷徑設定指南
│   └── schema-and-queries.md      # Contact 強型別屬性規格與 JSON Payload 說明
└── scripts/
    ├── prepare_cards.py           # 掃描收件匣/電腦圖檔、讀 EXIF、HEIC 轉預覽 JPG
    ├── find_existing_cards.py     # 透過 logseq CLI 查詢 DB 既有 Contact，偵測重複與再次見面
    └── write_card.py              # 透過 logseq CLI 建立/更新 Contact 頁面、匯入名片資產與建立 Task
```
