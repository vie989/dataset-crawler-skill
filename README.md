# Dataset Crawler Skill

用于搜索和下载公开数据集，当前支持：
- Kaggle
- UCI ML Repository
- GitHub

## 安装依赖

```bash
pip install -r requirements.txt
```

如需稳定访问 Kaggle（推荐）：

```bash
pip install kaggle
```

## 命令

### 1) 列出支持数据源

```bash
python main.py list
```

### 2) 搜索数据集

```bash
python main.py search "machine learning"
python main.py search "iris" --limit 5
python main.py search "covid-19" --limit 20 --output ./results/covid.json
```

默认会把搜索结果保存为 `search_results_<关键词>.json`。

### 3) 下载数据集文件

```bash
python main.py download https://raw.githubusercontent.com/uiuc-cse/data-fa14/gh-pages/data/iris.csv
python main.py download https://example.com/data.csv --path ./data
python main.py download https://example.com/data.csv --path ./data/my_data.csv
```

`--path` 可以是目录，也可以是完整文件路径。

### 4) 运行测试

```bash
python test.py
```

## 注意事项

- Kaggle 某些数据下载仍可能要求登录或 API 认证。
- GitHub API 存在速率限制，频繁请求可能返回 403。
- 请遵守目标站点的使用条款与 robots 规则。

## API 配置（建议）

### 1) Kaggle（建议必配）

当前 `kaggle datasets list` 官方接口要求认证。

配置方式二选一：

1. 环境变量
```bash
set KAGGLE_USERNAME=你的用户名
set KAGGLE_KEY=你的APIKey
```

2. 凭证文件
- 路径：`%USERPROFILE%\.kaggle\kaggle.json`
- 内容示例：
```json
{"username":"your_username","key":"your_api_key"}
```

### 2) GitHub（可选但强烈建议）

不配置也能用，但速率限制更严格；推荐配置 `GITHUB_TOKEN`：

```bash
set GITHUB_TOKEN=ghp_xxx
```

### 3) UCI

UCI 当前查询接口无需 API Key。
