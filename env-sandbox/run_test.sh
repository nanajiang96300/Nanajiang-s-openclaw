#!/usr/bin/env bash
# ============================================================
# env-sandbox/run_test.sh
# 用法: bash run_test.sh <repo-url> [branch]
# 将外部 GitHub 项目拉取到沙盒，运行测试，生成报告
# ============================================================
set -euo pipefail

REPO_URL="${1:-}"
BRANCH="${2:-main}"

if [ -z "$REPO_URL" ]; then
    echo "Usage: bash run_test.sh <repo-url> [branch]"
    exit 1
fi

REPO_NAME=$(basename "$REPO_URL" .git)
SANDBOX_DIR="$(cd "$(dirname "$0")" && pwd)"
REPOS_DIR="$SANDBOX_DIR/repos"
REPORT_DIR="$SANDBOX_DIR/reports"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
REPORT_FILE="$REPORT_DIR/${REPO_NAME}_${TIMESTAMP}.md"

mkdir -p "$REPOS_DIR" "$REPORT_DIR"

echo "📦 Cloning $REPO_URL ..."
if [ -d "$REPOS_DIR/$REPO_NAME" ]; then
    rm -rf "$REPOS_DIR/$REPO_NAME"
fi
git clone --depth 1 --branch "$BRANCH" "$REPO_URL" "$REPOS_DIR/$REPO_NAME"

cd "$REPOS_DIR/$REPO_NAME"

# --- 测试报告头部 ---
cat > "$REPORT_FILE" <<EOF
# 🧪 Sandbox Test Report

- **项目:** $REPO_URL
- **分支:** $BRANCH
- **时间:** $(date '+%Y-%m-%d %H:%M:%S')

## 项目信息
EOF

# 提取 README 前 30 行作为摘要
head -30 README.md >> "$REPORT_FILE" 2>/dev/null || echo "(无 README)" >> "$REPORT_FILE"

cat >> "$REPORT_FILE" <<EOF

## 测试结果
EOF

# --- 自动检测并运行测试 ---
if [ -f "pyproject.toml" ] || [ -f "setup.py" ] || [ -f "setup.cfg" ]; then
    echo "🐍 Python 项目检测到"
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev,test]" 2>/dev/null || pip install -e . 2>/dev/null || true
    python -m pytest --tb=short 2>&1 | tail -40 >> "$REPORT_FILE" || echo "⚠️  pytest 未找到或运行失败" >> "$REPORT_FILE"
elif [ -f "package.json" ]; then
    echo "📦 Node.js 项目检测到"
    npm install --silent 2>/dev/null || true
    npm test 2>&1 | tail -40 >> "$REPORT_FILE" || echo "⚠️  npm test 未找到或运行失败" >> "$REPORT_FILE"
elif [ -f "Cargo.toml" ]; then
    echo "🦀 Rust 项目检测到"
    cargo test 2>&1 | tail -40 >> "$REPORT_FILE" || echo "⚠️  cargo test 失败" >> "$REPORT_FILE"
else
    echo "❓ 无法识别项目类型，跳过测试" >> "$REPORT_FILE"
fi

echo "" >> "$REPORT_FILE"
echo "---" >> "$REPORT_FILE"
echo "✅ 报告已生成: $REPORT_FILE"

# 清理
cd "$SANDBOX_DIR"
