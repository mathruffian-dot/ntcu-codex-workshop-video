#!/usr/bin/env bash
# 把影片製作流程打包成目標 agent 的 skill
# 用法：bash install/pack_skill.sh <skill-name> <video-type 01|02|03> [--target claude|codex|opencode|antigravity]
set -e

NAME="${1:-video-maker}"
TYPE="${2:-02}"
TARGET="codex"
for arg in "$@"; do
  case "$arg" in
    --target=*) TARGET="${arg#--target=}" ;;
  esac
done

case "$TYPE" in
  01) TITLE="研習成果紀錄";       TRIGGER="做一支研習或成果發表紀錄影片" ;;
  02) TITLE="研究／測驗概念解說"; TRIGGER="做一支研究方法、測驗統計或教學概念影片" ;;
  03) TITLE="研究成果短片";       TRIGGER="把論文、研究報告或圖表做成短片" ;;
  *)  echo "Type 必須是 01 / 02 / 03"; exit 1 ;;
esac

REPO_ROOT="$(dirname "$(dirname "$(realpath "$0")")")"

# 各 agent 的安裝路徑
case "$TARGET" in
  claude)
    SKILL_DIR="$HOME/.claude/skills/$NAME"
    META_FILE="$SKILL_DIR/SKILL.md"
    ;;
  codex)
    SKILL_DIR="$HOME/.codex/skills/$NAME"
    META_FILE="$SKILL_DIR/SKILL.md"
    ;;
  opencode)
    SKILL_DIR="$HOME/.config/opencode/skills/$NAME"
    META_FILE="$SKILL_DIR/SKILL.md"
    ;;
  antigravity)
    SKILL_DIR="$HOME/.gemini/antigravity/skills/$NAME"
    META_FILE="$SKILL_DIR/SKILL.md"
    ;;
  *)
    echo "Target 必須是 claude / codex / opencode / antigravity"; exit 1 ;;
esac

mkdir -p "$SKILL_DIR"

cat > "$META_FILE" <<EOF
---
name: $NAME
description: 依中教大研習影片第 $TYPE 類規範製作 $TITLE
target: $TARGET
---

# $TITLE 生成技能（$NAME）

## 用途
依照中教大研習影片第 $TYPE 類規範製作 $TITLE。

## 觸發情境
使用者說：
- 「$TRIGGER」
- 「按照規範做一支 $TITLE」
- 「跑 $NAME 工作流」

## 工作流
1. 確認主題、受眾、片長、素材與資料敏感性
2. 讀需求對焦：\`$REPO_ROOT/specs/00-研習版對焦.md\`
3. 讀規範：\`$REPO_ROOT/specs/$TYPE-*.md\`
4. 先完成 SCRIPT.md 與 DESIGN.md 給使用者確認
5. 複製 \`$REPO_ROOT/examples/$TYPE-*/\` 到工作目錄並改成新主題
6. 先交付 HTML 預覽
7. 選配：Edge-TTS、Playwright 與 ffmpeg 輸出 MP4
8. 驗證數值、引用、個資、字幕與成品播放

## 規範路徑
\`$REPO_ROOT/specs/$TYPE-*.md\`

## 範本路徑
\`$REPO_ROOT/examples/$TYPE-*/\`

## 主要工具
- Edge-TTS（zh-TW-YunJheNeural）
- KaTeX（數學）
- Playwright + ffmpeg（渲染）
- 源石黑體（執行 \`bash $REPO_ROOT/install/install_fonts.sh\` 安裝）

## 注意事項
- Playwright node_modules 必須在 %TEMP%，不能放 GDrive
- Edge-TTS 並行會被斷線，序列 + retry 3 次
- 字體引用相對路徑為 \`../../assets/fonts/\`（fork 後路徑依位置調整）
EOF

echo "✓ Skill 已建立"
echo "  目標 agent : $TARGET"
echo "  路徑      : $SKILL_DIR"
echo "  觸發詞    : 「$TRIGGER」"
echo ""

# 對 OpenCode / Antigravity 補充提示
case "$TARGET" in
  opencode)
    echo "  ℹ️  OpenCode 額外需要：在你的 opencode.json 或 .opencode/config.json 內"
    echo "      確認 \"skills\" 路徑包含 ~/.config/opencode/skills/"
    ;;
  antigravity)
    echo "  ℹ️  Antigravity 可能需要透過 IDE 內的 Plugin / Agent 設定匯入"
    echo "      若無自動偵測，請手動將 $META_FILE 內容貼入 Antigravity 的 Custom Agent 設定"
    ;;
esac
