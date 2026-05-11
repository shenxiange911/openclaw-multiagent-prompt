#!/usr/bin/env bash
set -e
echo "============================================"
echo " OpenClaw MultiAgent Prompt Skill  Installer"
echo "============================================"

command -v python3 >/dev/null 2>&1 || { echo "[X] 需要 Python 3.8+"; exit 1; }

TARGET="$HOME/.openclaw/skills/multiagent_prompt"
mkdir -p "$TARGET"
cp -r "$(dirname "$0")"/* "$TARGET/"
echo "[√] 文件已复制到 $TARGET"

REG="$HOME/.openclaw/skills/registry.json"
[ -f "$REG" ] || echo '{"skills":[]}' > "$REG"
python3 "$TARGET/core/_register.py" "$TARGET" "$REG"

echo "[√] 安装完成"
echo "使用: python3 $TARGET/main.py"
