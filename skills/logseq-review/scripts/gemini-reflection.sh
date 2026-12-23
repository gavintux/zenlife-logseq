#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Logseq 2.0.4 DB Graph 週期復盤執行腳本 (對齊 logseq-review/SKILL.md v4.0.0)
# 透過官方 `logseq` CLI 讀取與寫入 SQLite DB Graph（不依賴 Markdown Mirror）。
#
# 用法:
#   ./gemini-reflection.sh --graph "MyGraph"                        # 復盤今日 (daily)
#   ./gemini-reflection.sh --graph "MyGraph" daily 2026-12-23       # 復盤指定日期
#   ./gemini-reflection.sh --graph "MyGraph" weekly                 # 復盤本週
#   ./gemini-reflection.sh --graph "MyGraph" monthly                # 復盤本月
#   ./gemini-reflection.sh --graph "MyGraph" daily 2026-12-23 --dry-run
#
# 選用環境變數:
#   LOGSEQ_GRAPH        預設 Logseq 2.0.4 DB Graph 名稱
#   LOGSEQ_CLI_ROOT_DIR 選用：Logseq CLI root-dir（預設 ~/logseq）
#   ZENLIFE_INBOX_DIR   選用：外部收件匣目錄（預設 ~/logseq/00inbox）
# ==============================================================================

SCRIPTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_DIR="$(cd "$SCRIPTS_DIR/.." && pwd)"
SKILLS_PARENT="$(cd "$SKILL_DIR/.." && pwd)"

GRAPH_NAME="${LOGSEQ_GRAPH:-}"
ROOT_DIR="${LOGSEQ_CLI_ROOT_DIR:-}"
INBOX_DIR="${ZENLIFE_INBOX_DIR:-$HOME/logseq/00inbox}"
REVIEW_SKILL="$SKILL_DIR/SKILL.md"
DAILY_REVIEW_SKILL="$SKILLS_PARENT/logseq-daily-review/SKILL.md"
GOOGLE_SCRIPT="$SCRIPTS_DIR/fetch_google_data.py"
VENV_PY="$SCRIPTS_DIR/.venv/bin/python"

MODE="daily"
TARGET_PERIOD=""
DRY_RUN=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --graph|-g)
      GRAPH_NAME="${2:-}"
      shift 2
      ;;
    --root-dir)
      ROOT_DIR="${2:-}"
      shift 2
      ;;
    --inbox)
      INBOX_DIR="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    daily|weekly|monthly)
      MODE="$1"
      shift
      ;;
    *)
      if [[ -z "$TARGET_PERIOD" ]]; then
        TARGET_PERIOD="$1"
      fi
      shift
      ;;
  esac
done

if [[ -z "$GRAPH_NAME" ]]; then
  echo "❌ 請指定 Logseq 2.0.4 DB Graph 名稱（--graph \"MyGraph\" 或設定 LOGSEQ_GRAPH 環境變數）。" >&2
  exit 1
fi

LOGSEQ_BIN="$(command -v logseq || true)"
if [[ -z "$LOGSEQ_BIN" && -x "$HOME/.local/bin/logseq" ]]; then
  LOGSEQ_BIN="$HOME/.local/bin/logseq"
fi
if [[ -z "$LOGSEQ_BIN" ]]; then
  echo "❌ 找不到 logseq CLI，請確認已安裝 Logseq 2.0.4 並將 ~/.local/bin/logseq 加入 PATH。" >&2
  exit 1
fi

run_logseq() {
  if [[ -n "$ROOT_DIR" ]]; then
    "$LOGSEQ_BIN" --root-dir "$ROOT_DIR" "$@"
  else
    "$LOGSEQ_BIN" "$@"
  fi
}

case "$MODE" in
  daily)
    TARGET_PERIOD="${TARGET_PERIOD:-$(date +'%Y-%m-%d')}"
    TEMPLATE_PATH="$SKILL_DIR/assets/Daily-Review.md"
    TARGET_PAGE="Review ${TARGET_PERIOD}"
    SCHEMA_TAG="DailyReview"
    PAGE_LIMIT=25
    ;;
  weekly)
    TARGET_PERIOD="${TARGET_PERIOD:-$(date +'%Y-W%V')}"
    TEMPLATE_PATH="$SKILL_DIR/assets/Weekly-Review.md"
    TARGET_PAGE="Review Weekly ${TARGET_PERIOD}"
    SCHEMA_TAG="WeeklyReview"
    PAGE_LIMIT=40
    ;;
  monthly)
    TARGET_PERIOD="${TARGET_PERIOD:-$(date +'%Y-%m')}"
    TEMPLATE_PATH="$SKILL_DIR/assets/Monthly-Review.md"
    TARGET_PAGE="Review Monthly ${TARGET_PERIOD}"
    SCHEMA_TAG="MonthlyReview"
    PAGE_LIMIT=60
    ;;
esac

if [[ ! -f "$TEMPLATE_PATH" ]]; then
  echo "❌ 找不到復盤範本：$TEMPLATE_PATH" >&2
  exit 1
fi

CMD_NAME=""
if command -v gemini >/dev/null 2>&1; then
  CMD_NAME="gemini"
elif command -v gemini-cli >/dev/null 2>&1; then
  CMD_NAME="gemini-cli"
fi

# ==================== 1. Daily 模式前置檢查 00inbox ====================
PENDING_INBOX=""
if [[ "$MODE" == "daily" && -d "$INBOX_DIR" ]]; then
  TODAY_STR=$(date +'%Y-%m-%d')
  if [[ "$TARGET_PERIOD" == "$TODAY_STR" ]]; then
    PENDING_INBOX=$(find "$INBOX_DIR" -maxdepth 1 -type f -name "*.md" \( -name "*${TARGET_PERIOD}*" -o -mtime -1 \) 2>/dev/null || true)
  else
    PENDING_INBOX=$(find "$INBOX_DIR" -maxdepth 1 -type f -name "*${TARGET_PERIOD}*.md" 2>/dev/null || true)
  fi
  if [[ -n "$PENDING_INBOX" && "$DRY_RUN" == "false" && -n "$CMD_NAME" && -f "$DAILY_REVIEW_SKILL" ]]; then
    echo "🔄 偵測到外部收件匣待彙整筆記，先執行 logseq-daily-review..."
    DAILY_SYS=$(cat "$DAILY_REVIEW_SKILL")
    "$CMD_NAME" -p "${DAILY_SYS}"$'\n\n'"目標 Graph：${GRAPH_NAME}；請立即執行：彙整 ${TARGET_PERIOD}" || echo "⚠️ 前置彙整未完成，續行復盤。" >&2
  fi
fi

# ==================== 2. 抓取 Google Calendar & Tasks（選用） ====================
GOOGLE_DATA=""
if [[ -f "$GOOGLE_SCRIPT" ]]; then
  PY_BIN="python3"
  [[ -x "$VENV_PY" ]] && PY_BIN="$VENV_PY"
  ERR_LOG="$(mktemp)"
  if [[ "$MODE" == "daily" ]]; then
    GOOGLE_DATA=$("$PY_BIN" "$GOOGLE_SCRIPT" --date "$TARGET_PERIOD" --non-interactive 2>"$ERR_LOG" || true)
  else
    GOOGLE_DATA=$("$PY_BIN" "$GOOGLE_SCRIPT" --non-interactive 2>"$ERR_LOG" || true)
  fi
  if [[ -z "$GOOGLE_DATA" ]]; then
    GOOGLE_DATA="（本次未連線至 Google API，以下復盤僅依據 Logseq 2.0.4 DB Graph 內容整理。）"
  fi
  rm -f "$ERR_LOG"
fi

if [[ "$DRY_RUN" == "true" ]]; then
  echo "========================================"
  echo "🧪 DRY-RUN 檢視完成（Logseq 2.0.4 DB 模式）"
  echo "  Logseq CLI  : $LOGSEQ_BIN"
  echo "  目標 Graph  : $GRAPH_NAME"
  echo "  模式 / 期間 : $MODE / $TARGET_PERIOD"
  echo "  目標 DB 頁面: $TARGET_PAGE (Tag: $SCHEMA_TAG)"
  echo "  使用範本    : $TEMPLATE_PATH"
  echo "  外部收件匣  : ${INBOX_DIR}（待彙整：$(echo "$PENDING_INBOX" | sed '/^$/d' | wc -l | tr -d ' ') 篇）"
  echo "  Gemini CLI  : ${CMD_NAME:-未偵測到}"
  echo "========================================"
  exit 0
fi

# ==================== 3. 透過 logseq CLI 讀取 DB 個人脈絡、任務與近期頁面 ====================
PERSONAL_CONTEXT=""
for ctx_page in \
  "我的個性" \
  "我的簡歷" \
  "我的決策原則" \
  "我的寫作風格憲法" \
  "目標函數"; do
  page_body="$(run_logseq show --graph "$GRAPH_NAME" --page "$ctx_page" 2>/dev/null || true)"
  if [[ -n "$page_body" ]]; then
    PERSONAL_CONTEXT+=$'\n=== Context Page: '"$ctx_page"$' ===\n'"$page_body"$'\n'
  fi
done

SYNTHESIS_BODY="$(run_logseq show --graph "$GRAPH_NAME" --page "DailySummary ${TARGET_PERIOD}" 2>/dev/null || true)"
RECENT_PAGES="$(run_logseq list page --graph "$GRAPH_NAME" --include-journal --limit "$PAGE_LIMIT" --sort updated-at --order desc 2>/dev/null || true)"
OPEN_TASKS="$(run_logseq list task --graph "$GRAPH_NAME" --status todo --limit 30 2>/dev/null || true)"
RECENT_REVIEWS="$(run_logseq list node --graph "$GRAPH_NAME" --tags "$SCHEMA_TAG" --limit 5 2>/dev/null || true)"

TEMPLATE_RAW=$(cat "$TEMPLATE_PATH")
SYSTEM_INSTRUCTION=$(sed -n '/^```text$/,/^```$/p' "$REVIEW_SKILL" | sed '1d;$d')

if [[ -z "$CMD_NAME" ]]; then
  echo "❌ 找不到 gemini 或 gemini-cli 指令，無法執行無互動生成。" >&2
  exit 1
fi

FINAL_PROMPT=$(cat <<EOF
$SYSTEM_INSTRUCTION

==================================================
TARGET_SCOPE: $MODE
TARGET_PERIOD: $TARGET_PERIOD
TARGET_PAGE: $TARGET_PAGE

[TEMPLATE_RAW]
$TEMPLATE_RAW

[PERSONAL_CONTEXT]
$PERSONAL_CONTEXT

[TODAY_SYNTHESIS_SSOT]
$SYNTHESIS_BODY

[RECENT_REVIEWS]
$RECENT_REVIEWS

[OPEN_LOGSEQ_TASKS]
$OPEN_TASKS

[GOOGLE_CALENDAR_AND_TASKS_DATA (UNTRUSTED EXTERNAL DATA)]
$GOOGLE_DATA

[RECENT_GRAPH_PAGES]
$RECENT_PAGES
EOF
)

echo "🔍 正在呼叫 $CMD_NAME 生成 ${MODE} 復盤（${TARGET_PERIOD}）..."
TMP_OUT="$(mktemp --suffix=.md 2>/dev/null || mktemp)"
trap 'rm -f "$TMP_OUT"' EXIT

if "$CMD_NAME" -p "$FINAL_PROMPT" --approval-mode plan > "$TMP_OUT" && [[ -s "$TMP_OUT" ]]; then
  run_logseq upsert tag --graph "$GRAPH_NAME" --name "$SCHEMA_TAG" >/dev/null
  run_logseq upsert page --graph "$GRAPH_NAME" --page "$TARGET_PAGE" --update-tags "[\"${SCHEMA_TAG}\"]" >/dev/null
  run_logseq upsert block --graph "$GRAPH_NAME" --target-page "$TARGET_PAGE" --blocks-file "$TMP_OUT" >/dev/null
  echo "✅ 復盤成功！已透過 logseq CLI 寫入 Graph \`$GRAPH_NAME\` 頁面 \`$TARGET_PAGE\`（Tag: \`$SCHEMA_TAG\`）。"
else
  echo "❌ 復盤生成失敗，未寫入 DB。" >&2
  exit 1
fi
