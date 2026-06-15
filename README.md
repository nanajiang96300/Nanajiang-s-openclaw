# OpenClaw Ecosystem

> 基于 OpenClaw 的个人 AI 开发生态系统 — 核心工作区 · 自定义技能 · 沙盒测试 · 自动化调度

## 📁 目录结构

```
openclaw-ecosystem/
├── .env                        # 🔐 全局机密配置 (API Keys / Tokens)
├── .gitignore                  # 排除 venv、tmp 和敏感文件
│
├── core-workspace/             # 🧠 OpenClaw 核心工作区
│   ├── config.json5            # 网关配置文件
│   ├── logs/                   # 运行日志 & 审计日志
│   └── memory/                 # 长期记忆数据库 (session-memory)
│
├── custom-skills/              # 🛠️ 自定义技能仓库
│   ├── ppt-generator/          # PPT 生成模块
│   ├── blog-manager/           # Hexo/Hugo 博客自动化
│   └── github-runner/          # 第三方项目沙盒调度器
│
├── env-sandbox/                # 🧪 自动化测试 & 影子运行
│   ├── run_test.sh             # 拉取并运行外部项目
│   └── reports/                # Markdown 测试报告
│
└── automation-cron/            # ⏰ 外部轻量自动化调度
    └── github_daily.py         # GitHub 每日热门项目日报
```

## 🚀 常用指令

```bash
# Git 初始化
cd ~/projects/openclaw-ecosystem
git init
git add -A
git commit -m "init: OpenClaw ecosystem scaffold"

# 沙盒运行外部项目
bash env-sandbox/run_test.sh <repo-url>

# 手动触发 GitHub 日报
python3 automation-cron/github_daily.py
```

## 📋 约定

- **所有密钥** 存放在 `.env`，通过 `source .env` 或 python-dotenv 加载
- **自定义技能** 统一放在 `custom-skills/` 下，每个技能独立文件夹
- **沙盒运行** 使用 `env-sandbox/run_test.sh`，运行结果输出到 `reports/`
# Nanajiang-s-openclaw
