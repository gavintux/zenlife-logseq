# 手機拍照匯入名片工作流（Logseq 2.0.4 DB Graph 操作指南）

本指南說明搭配 **Logseq 2.0.4 RTC Sync** 或 **iCloud Drive / Syncthing** 的兩種零阻力手機收件方式，核心理念是「**現場 10 秒快速收件，回電腦交給 AI 透過 `logseq` CLI 一次辨識入庫**」。

---

## 方式 A：iOS 捷徑（Shortcuts）一鍵拍名片存至 `00inbox/cards/`（最推薦）

若你有透過 iCloud Drive / Syncthing 同步本機收件匣資料夾（預設 `~/logseq/00inbox/cards/`，可設 `ZENLIFE_INBOX_DIR` 自訂）：

1. 建立名為 **「收名片到 Logseq」** 的 iOS 捷徑：
   - **拍正面** → `調整影像大小`（寬度 2000）→ `轉換影像`（JPEG 85%）。
   - **選單詢問是否拍反面** → 若有則再拍一張並壓縮。
   - **要求輸入（選填）**：用鍵盤麥克風語音輸入見面場景、介紹人、分類與備註。
   - **儲存檔案**：以 `yyyy-MM-dd_HHmmss` 命名存入同步的 `00inbox/cards/`（正面 `_front.jpg`、反面 `_back.jpg`、備註 `.txt`）。
2. 回到電腦後，對 Agent 說 **「處理收件匣名片」**：
   - `prepare_cards.py --inbox` 自動掃描並讀取 EXIF 日期與語音備註 → AI 多模態辨識 → 預覽確認 → `write_card.py` 呼叫 `logseq upsert page`（Tag `Contact`）＋ `logseq upsert asset` 匯入正反面原圖 → 原收件匣檔自動歸檔至 `00inbox/_archive/cards/YYYY-MM-DD/`。

---

## 方式 B：Logseq 2.0 手機 App + RTC Sync 直接拍在今日 Journal

若你使用 Logseq 2.0.4 內建 **RTC Sync**：

1. 開啟 Logseq 2.0 手機 App，在今日 Journal 新增區塊並掛上 `Inbox` 標籤。
2. 直接拍照插入名片正反面，並在子區塊語音輸入見面場景與備註。
3. 透過 RTC Sync 即時同步回電腦後，告訴 AI 辨識今日 Journal 的名片並呼叫 `write_card.py` 建立正式的 `Contact` 頁面與強型別屬性。
