---
name: dataset-crawler
description: Search and download public datasets from Kaggle, UCI ML Repository, and GitHub. Use when the user asks to find open datasets by topic, compare candidates across these sources, export results to JSON, or download a dataset file from a direct URL.
---

# Dataset Crawler

Use this skill to search public datasets and download files.

## Run Commands

Install dependencies if needed:

```bash
pip install -r requirements.txt
```

Install optional Kaggle CLI support:

```bash
pip install kaggle
```

List supported sources:

```bash
python main.py list
```

Search datasets:

```bash
python main.py search "<query>" --limit 10
python main.py search "<query>" --limit 20 --output ./results/output.json
```

Download a dataset file:

```bash
python main.py download "<url>" --path ./downloads
python main.py download "<url>" --path ./downloads/my_file.csv
```

Run smoke tests:

```bash
python test.py
```

## Notes

- Keep request frequency reasonable to avoid GitHub API rate limits.
- Expect some Kaggle datasets to require login for full download access.
- Respect source website terms of use and access policies.
- Configure `GITHUB_TOKEN` to increase GitHub API quota.
- Configure Kaggle auth via `KAGGLE_USERNAME` + `KAGGLE_KEY` or `%USERPROFILE%\.kaggle\kaggle.json`.
