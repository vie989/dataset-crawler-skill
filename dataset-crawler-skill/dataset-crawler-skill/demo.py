#!/usr/bin/env python3
"""
简化版数据集爬虫演示
"""

import requests
import json

def demo_search():
    """演示搜索功能"""
    print("=== 数据集爬虫 Skill 演示 ===\n")

    # GitHub API搜索演示
    try:
        query = "machine learning"
        url = f"https://api.github.com/search/repositories?q={query}+dataset&sort=stars&per_page=5"

        response = requests.get(url, headers={
            'User-Agent': 'Dataset-Crawler-Skill/1.0'
        })

        if response.status_code == 200:
            data = response.json()
            print(f"GitHub 搜索结果 (关键词: {query}):")
            print("-" * 50)

            for i, item in enumerate(data.get('items', []), 1):
                print(f"{i}. {item['name']} [stars: {item['stargazers_count']}]")
                print(f"   {item['html_url']}")
                print(f"   {item.get('description', '无描述')[:100]}...")
                print()

        else:
            print(f"GitHub API 请求失败: {response.status_code}")

    except Exception as e:
        print(f"演示失败: {e}")

if __name__ == "__main__":
    demo_search()
