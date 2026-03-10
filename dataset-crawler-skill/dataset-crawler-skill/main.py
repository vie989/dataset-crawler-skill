#!/usr/bin/env python3
"""
Dataset Crawler Skill - 主入口文件
"""

import os
import argparse
import re
from dataset_crawler import DatasetCrawler


def sanitize_filename(text: str) -> str:
    safe = re.sub(r"[^\w\-]+", "_", text.strip())
    return safe.strip("_") or "query"


def resolve_download_target(raw_path: str, url: str) -> str:
    filename = os.path.basename(url.split("?")[0]) or "dataset"
    has_ext = bool(os.path.splitext(os.path.basename(raw_path))[1])
    if raw_path.endswith(("/", "\\")) or os.path.isdir(raw_path) or not has_ext:
        return os.path.join(raw_path, filename)
    return raw_path


def main():
    parser = argparse.ArgumentParser(description="数据集爬虫工具")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # 搜索命令
    search_parser = subparsers.add_parser("search", help="搜索数据集")
    search_parser.add_argument("query", help="搜索关键词")
    search_parser.add_argument("--limit", type=int, default=10, help="结果数量限制")
    search_parser.add_argument(
        "--output",
        default=None,
        help="输出 JSON 文件路径，默认自动生成 search_results_<query>.json",
    )

    # 下载命令
    download_parser = subparsers.add_parser("download", help="下载数据集")
    download_parser.add_argument("url", help="数据集URL")
    download_parser.add_argument(
        "--path",
        default="./downloads",
        help="保存目录或目标文件路径（默认 ./downloads）",
    )

    # 列表命令
    subparsers.add_parser("list", help="列出支持的数据源")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    crawler = DatasetCrawler()

    if args.command == "search":
        results = []
        print(f"搜索: {args.query}")

        grouped = crawler.search_all(args.query, args.limit)
        for source, items in grouped.items():
            if not items:
                continue
            print(f"\n=== {source.upper()} ({len(items)} 个结果) ===")
            for i, item in enumerate(items, 1):
                line = f"{i}. {item.get('title', '')}"
                if source == "github":
                    line += f" [stars: {item.get('stars', 0)}]"
                print(line)
                print(f"   {item.get('url', '')}")
            results.extend(items)

        print(f"\n总共找到 {len(results)} 个数据集")
        if results:
            default_output = f"search_results_{sanitize_filename(args.query)}.json"
            output_file = args.output or default_output
            crawler.save_results(results, output_file)
            print(f"结果已保存到: {output_file}")

    elif args.command == "download":
        print(f"下载: {args.url}")
        save_path = resolve_download_target(args.path, args.url)

        if crawler.download_dataset(args.url, save_path):
            print(f"下载完成: {save_path}")
        else:
            print("下载失败")

    elif args.command == "list":
        print("支持的数据源:")
        print("- Kaggle - 机器学习竞赛数据集")
        print("- UCI ML Repository - 经典机器学习数据集")
        print("- GitHub - 开源数据集项目")

if __name__ == "__main__":
    main()
