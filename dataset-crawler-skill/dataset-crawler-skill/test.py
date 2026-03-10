#!/usr/bin/env python3
"""
数据集爬虫 smoke test
"""

import os
import tempfile
import unittest

from dataset_crawler import DatasetCrawler


class DatasetCrawlerSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.crawler = DatasetCrawler(timeout=25)

    def test_github_search_returns_list(self):
        results = self.crawler.search_github_datasets("iris", 3)
        self.assertIsInstance(results, list)
        if results:
            self.assertIn("title", results[0])
            self.assertIn("url", results[0])
            self.assertIn("source", results[0])
            self.assertEqual(results[0]["source"], "github")

    def test_uci_search_returns_list(self):
        results = self.crawler.search_uci_datasets("iris", 3)
        self.assertIsInstance(results, list)
        if results:
            self.assertIn("title", results[0])
            self.assertIn("url", results[0])
            self.assertEqual(results[0].get("source"), "uci")

    def test_kaggle_search_returns_list(self):
        results = self.crawler.search_kaggle_datasets("iris", 3)
        self.assertIsInstance(results, list)
        if results:
            self.assertIn("title", results[0])
            self.assertIn("url", results[0])
            self.assertEqual(results[0].get("source"), "kaggle")

    def test_download_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            target = os.path.join(tmpdir, "iris.csv")
            ok = self.crawler.download_dataset(
                "https://raw.githubusercontent.com/uiuc-cse/data-fa14/gh-pages/data/iris.csv",
                target,
            )
            self.assertTrue(ok)
            self.assertTrue(os.path.exists(target))
            self.assertGreater(os.path.getsize(target), 100)


def test_search():
    """保持旧入口，兼容原调用方式。"""
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(DatasetCrawlerSmokeTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)

if __name__ == "__main__":
    test_search()
