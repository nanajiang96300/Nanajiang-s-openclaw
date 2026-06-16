#!/usr/bin/env python3
"""
GitHub 每日热门项目抓取脚本 v2
策略：按最近一周活跃 + stars 排序，捞取详细项目信息
"""
import datetime
import json
import os
import sys
import requests

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
HEADERS = {"Accept": "application/vnd.github+json"}
if GITHUB_TOKEN:
    HEADERS["Authorization"] = f"token {GITHUB_TOKEN}"


def fetch_trending(query_tags, limit=5):
    """按 stars 排序，限定最近 7 天有 push 活动的仓库"""
    since = (datetime.datetime.utcnow() - datetime.timedelta(days=7)).strftime("%Y-%m-%d")
    q = f"{query_tags} pushed:>{since}"
    url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page={limit}"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code != 200:
            print(f"⚠️ Search API error: {resp.status_code} {resp.text[:200]}", file=sys.stderr)
            return []
        return resp.json().get("items", [])
    except Exception as e:
        print(f"⚠️ Request failed: {e}", file=sys.stderr)
        return []


def enrich_repo(item):
    """为单个仓库补全详细信息"""
    full_name = item["full_name"]
    detail = {
        "name": item["name"],
        "full_name": full_name,
        "owner": item["owner"]["login"],
        "stars": item["stargazers_count"],
        "forks": item["forks_count"],
        "language": item.get("language", "N/A"),
        "desc": (item.get("description") or "暂无描述")[:300],
        "url": item["html_url"],
        "topics": item.get("topics", [])[:5],
        "created_at": item["created_at"],
        "pushed_at": item["pushed_at"],
        "open_issues": item["open_issues_count"],
        "license": (item.get("license") or {}).get("spdx_id", "None"),
    }

    # 抓最近 2 个 PR
    try:
        pr_url = f"https://api.github.com/repos/{full_name}/pulls?state=open&sort=updated&direction=desc&per_page=2"
        pr_resp = requests.get(pr_url, headers=HEADERS, timeout=5)
        if pr_resp.status_code == 200:
            detail["recent_prs"] = [
                {"title": p["title"], "url": p["html_url"]}
                for p in pr_resp.json()
            ]
        else:
            detail["recent_prs"] = []
    except Exception:
        detail["recent_prs"] = []

    # 抓 README (截取前 500 字符)
    try:
        readme_url = f"https://api.github.com/repos/{full_name}/readme"
        rm_resp = requests.get(readme_url, headers=HEADERS, timeout=5)
        if rm_resp.status_code == 200:
            import base64
            readme_text = base64.b64decode(rm_resp.json().get("content", "")).decode("utf-8", errors="ignore")
            # 去掉 markdown 标记，取前 500 字符
            detail["readme_preview"] = readme_text[:500].strip()
        else:
            detail["readme_preview"] = None
    except Exception:
        detail["readme_preview"] = None

    return detail


def main():
    # 🌍 全球热门：stars>500，最近 7 天有 push
    global_raw = fetch_trending("stars:>500", limit=5)
    global_data = [enrich_repo(r) for r in global_raw]

    # 🤖 AI/ML 热门：相关 topic，最近 7 天有 push
    ai_raw = fetch_trending(
        "ai agent OR llm OR machine learning stars:>100",
        limit=5,
    )
    ai_data = [enrich_repo(r) for r in ai_raw]

    output = {
        "date": datetime.datetime.utcnow().strftime("%Y-%m-%d"),
        "global_top5": global_data,
        "ai_ml_top5": ai_data,
    }
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
