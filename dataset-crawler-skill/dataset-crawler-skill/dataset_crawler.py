#!/usr/bin/env python3
"""
Dataset Crawler Skill - 爬取公开数据集网站
支持 Kaggle、UCI ML Repository、GitHub
"""

from __future__ import annotations

import json
import os
import csv
import io
import subprocess
from typing import Dict, List
from urllib.parse import quote, urljoin

import requests


class DatasetCrawler:
    def __init__(self, timeout: int = 20):
        self.timeout = timeout
        self.github_token = os.getenv("GITHUB_TOKEN", "").strip()
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/122.0.0.0 Safari/537.36"
                )
            }
        )

    def _has_kaggle_credentials(self) -> bool:
        if os.getenv("KAGGLE_USERNAME") and os.getenv("KAGGLE_KEY"):
            return True
        kaggle_json = os.path.expanduser("~/.kaggle/kaggle.json")
        return os.path.exists(kaggle_json)

    def _search_kaggle_via_cli(self, query: str, limit: int) -> List[Dict]:
        if not self._has_kaggle_credentials():
            return []
        child_env = os.environ.copy()
        child_env.setdefault("PYTHONUTF8", "1")
        child_env.setdefault("PYTHONIOENCODING", "utf-8")
        try:
            completed = subprocess.run(
                ["kaggle", "datasets", "list", "-s", query, "--csv"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=child_env,
                timeout=self.timeout,
            )
        except FileNotFoundError:
            return []
        except subprocess.TimeoutExpired:
            print("Kaggle 搜索失败: kaggle CLI 超时。")
            return []

        if completed.returncode != 0:
            err = (completed.stderr or completed.stdout).strip()
            print(f"Kaggle 搜索失败: {err or 'kaggle CLI 执行失败'}")
            return []

        rows = list(csv.DictReader(io.StringIO(completed.stdout)))
        results: List[Dict] = []
        for row in rows[:limit]:
            ref = row.get("ref", "")
            results.append(
                {
                    "title": row.get("title", ""),
                    "url": f"https://www.kaggle.com/datasets/{ref}" if ref else "",
                    "description": "",
                    "size": row.get("size", ""),
                    "source": "kaggle",
                }
            )
        return results

    def search_kaggle_datasets(self, query: str, limit: int = 10) -> List[Dict]:
        """搜索 Kaggle 公共数据集。"""
        cli_results = self._search_kaggle_via_cli(query, limit)
        if cli_results:
            return cli_results
        try:
            response = self.session.get(
                "https://www.kaggle.com/api/v1/datasets/list",
                params={"search": query, "pageSize": max(1, limit)},
                timeout=self.timeout,
            )
            response.raise_for_status()
            content_type = response.headers.get("content-type", "").lower()
            if "application/json" not in content_type:
                text = response.text.lower()
                if "recaptcha" in text:
                    print(
                        "Kaggle 搜索失败: 触发反爬验证码，请稍后重试，"
                        "或改用已认证的 Kaggle API。"
                    )
                else:
                    print(
                        "Kaggle 搜索失败: 返回了非 JSON 内容，"
                        f"content-type={content_type or 'unknown'}"
                    )
                return []
            payload = response.json()
            items = payload if isinstance(payload, list) else payload.get("datasets", [])

            results: List[Dict] = []
            for item in items:
                ref = item.get("ref", "")
                results.append(
                    {
                        "title": item.get("title") or item.get("titleNullable", ""),
                        "url": (
                            f"https://www.kaggle.com/datasets/{ref}"
                            if ref
                            else item.get("url", "")
                        ),
                        "description": item.get("subtitle")
                        or item.get("description", ""),
                        "size": item.get("totalBytes")
                        or item.get("totalBytesNullable")
                        or 0,
                        "source": "kaggle",
                    }
                )
            return results[:limit]
        except Exception as exc:
            print(f"Kaggle 搜索失败: {exc}")
            return []

    def search_uci_datasets(self, query: str, limit: int = 10) -> List[Dict]:
        """搜索 UCI ML Repository（新站点 tRPC API）。"""
        try:
            body = {
                "0": {
                    "json": {
                        "Area": [],
                        "Keywords": [],
                        "Variables": [],
                        "Types": [],
                        "Task": None,
                        "NumInstances": [],
                        "NumFeatures": [],
                        "FeatureTypes": None,
                        "Python": None,
                        "skip": 0,
                        "take": max(1, limit),
                        "sort": "desc",
                        "orderBy": "NumHits",
                        "search": query,
                    },
                    "meta": {
                        "values": {
                            "Task": ["undefined"],
                            "FeatureTypes": ["undefined"],
                            "Python": ["undefined"],
                        }
                    },
                }
            }
            encoded = quote(json.dumps(body, separators=(",", ":")))
            url = (
                "https://archive.ics.uci.edu/api/trpc/"
                "donated_datasets.search?batch=1&input="
                f"{encoded}"
            )
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, list) or not payload:
                return []

            datasets = (
                payload[0]
                .get("result", {})
                .get("data", {})
                .get("json", {})
                .get("datasets", [])
            )
            results: List[Dict] = []
            for item in datasets:
                dataset_id = item.get("ID")
                folder = item.get("URLFolder")
                download_page = (
                    urljoin("https://archive.ics.uci.edu/ml/", folder)
                    if folder
                    else ""
                )
                results.append(
                    {
                        "title": item.get("Name", ""),
                        "url": (
                            f"https://archive.ics.uci.edu/dataset/{dataset_id}"
                            if dataset_id
                            else download_page
                        ),
                        "description": item.get("Abstract", ""),
                        "source": "uci",
                        "data_url": download_page,
                    }
                )
            return results[:limit]
        except Exception as exc:
            print(f"UCI 搜索失败: {exc}")
            return []

    def search_github_datasets(self, query: str, limit: int = 10) -> List[Dict]:
        """使用 GitHub Repository Search 搜索数据集项目。"""
        try:
            headers = {}
            if self.github_token:
                headers["Authorization"] = f"Bearer {self.github_token}"
                headers["X-GitHub-Api-Version"] = "2022-11-28"
            response = self.session.get(
                "https://api.github.com/search/repositories",
                params={
                    "q": f"{query} dataset",
                    "sort": "stars",
                    "order": "desc",
                    "per_page": max(1, min(limit, 100)),
                },
                headers=headers or None,
                timeout=self.timeout,
            )
            if (
                response.status_code == 403
                and response.headers.get("X-RateLimit-Remaining") == "0"
            ):
                print(
                    "GitHub 搜索失败: 已达到 API 速率限制，"
                    "请配置 GITHUB_TOKEN 后重试。"
                )
                return []
            response.raise_for_status()
            data = response.json()
            items = data.get("items", [])
            return [
                {
                    "title": item.get("name", ""),
                    "url": item.get("html_url", ""),
                    "description": item.get("description", "") or "",
                    "stars": item.get("stargazers_count", 0),
                    "source": "github",
                }
                for item in items
            ][:limit]
        except Exception as exc:
            print(f"GitHub 搜索失败: {exc}")
            return []

    def search_all(self, query: str, limit: int = 10) -> Dict[str, List[Dict]]:
        """一次性搜索所有来源并返回分组结果。"""
        return {
            "kaggle": self.search_kaggle_datasets(query, limit),
            "uci": self.search_uci_datasets(query, limit),
            "github": self.search_github_datasets(query, limit),
        }

    def save_results(self, results: List[Dict], output_file: str) -> str:
        """将结果写入 JSON 文件。"""
        parent = os.path.dirname(output_file) or "."
        os.makedirs(parent, exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as fh:
            json.dump(results, fh, ensure_ascii=False, indent=2)
        return output_file

    def download_dataset(self, url: str, save_path: str) -> bool:
        """下载目标 URL 到本地。"""
        try:
            response = self.session.get(url, stream=True, timeout=self.timeout)
            response.raise_for_status()
            parent = os.path.dirname(save_path) or "."
            os.makedirs(parent, exist_ok=True)
            with open(save_path, "wb") as fh:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        fh.write(chunk)
            return True
        except Exception as exc:
            print(f"下载失败: {exc}")
            return False
