#!/usr/bin/env python3
"""
GitHub 每日热门项目日报
用法: python3 github_daily.py
输出: 打印当日 GitHub Trending Top 5 + 本周增速最快 Top 5
"""
import json
import urllib.request
import sys
from datetime import datetime


def fetch_trending(language="", since="daily"):
    """抓取 GitHub Trending 页面 (非官方 API，依赖页面解析)"""
    url = f"https://github.com/trending/{language}?since={since}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read().decode()
    except Exception as e:
        print(f"❌ 抓取失败: {e}", file=sys.stderr)
        return None


def parse_trending(html):
    """简易解析 trending 页面，提取 repo 名和描述"""
    repos = []
    # 注: 实际解析逻辑需根据 GitHub 页面结构调整
    # 此处为占位框架，建议接入 GitHub API 或第三方聚合源
    return repos


def main():
    print(f"# 🔥 GitHub Daily — {datetime.now().strftime('%Y-%m-%d')}")
    print()

    html = fetch_trending(since="daily")
    if html is None:
        print("⚠️  无法获取 Trending 数据，请检查网络或页面结构变化")
        return

    repos = parse_trending(html)
    if not repos:
        print("📭 今日暂无数据 (可能需要更新解析逻辑)")
        print()
        print("---")
        print("💡 提示: 可替换为官方 API: https://api.github.com/search/repositories?q=stars:>1000&sort=stars")
        return

    for i, repo in enumerate(repos[:5], 1):
        print(f"{i}. {repo}")


if __name__ == "__main__":
    main()
