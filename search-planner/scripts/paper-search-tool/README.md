# 论文搜索工具 (Paper Search Tool)

基于 Semantic Scholar API 的学术论文检索工具，支持论文元数据获取和期刊分区查询。

## 功能特性

- 🔍 **论文搜索**: 通过 Semantic Scholar API 搜索论文
- 📊 **期刊分区**: 支持 JCR 分区和中科院分区查询
- 📝 **BibTeX 导出**: 自动生成 BibTeX 引用格式
- 🎯 **高级过滤**: 支持年份、期刊、引用数等过滤条件
- 💾 **本地数据**: 内置 JCR 和中科院分区数据库

## 目录结构

```
paper-search-tool/
├── README.md              # 本文档
├── requirements.txt       # Python 依赖
├── install.sh            # 安装脚本
├── s2_searcher.py        # Semantic Scholar 搜索器
├── journal_ranker.py     # 期刊分区查询模块
├── search_papers.py      # 命令行搜索入口
├── semanticscholar/      # Semantic Scholar Python 库
├── journal_data/         # 期刊分区数据
│   ├── JCR2024-UTF8.csv          # JCR 2024 分区数据
│   └── FQBJCR2025-UTF8.csv       # 中科院 2025 分区数据
└── results/              # 搜索结果目录（自动创建）
```

## 快速开始

### 方法 1: 使用安装脚本（推荐）

```bash
# 1. 进入工具目录
cd paper-search-tool

# 2. 运行安装脚本
bash install.sh

# 3. 搜索论文
python3 search_papers.py -s "machine learning" -o results/ml.yaml
```

### 方法 2: 手动安装

```bash
# 1. 创建虚拟环境（推荐）
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 搜索论文
python search_papers.py -s "artificial intelligence"
```

## 使用方法

### 基础搜索

```bash
python search_papers.py -s "deep learning"
```

### 高级搜索

```bash
python search_papers.py \
  -s "neural networks" \
  --year 2020-2024 \
  --min-citation 50 \
  --max-results 20 \
  -o results/neural_networks.yaml
```

### 搜索特定期刊

```bash
python search_papers.py \
  -s "artificial intelligence" \
  --venue "Nature" "Science" "Cell" \
  --year 2023-2024
```

### 禁用期刊分区查询（提高速度）

```bash
python search_papers.py -s "machine learning" --no-ranking
```

## 命令行参数

```
必需参数:
  -s QUERY, --s2-query QUERY
                        搜索查询字符串

可选参数:
  -o OUTPUT, --output OUTPUT
                        输出 YAML 文件路径（默认: results/s2_<查询>.yaml）
  --year YEAR            年份范围（如 2020-2024）
  --venue VENUE [VENUE ...]
                        期刊/会议列表
  --field FIELD [FIELD ...]
                        研究领域列表
  --min-citation MIN_CITATION
                        最小引用数
  --max-results MAX_RESULTS
                        最大结果数（默认: 100）
  --no-ranking           禁用期刊分区查询（默认启用）
```

## 输出格式

生成的 YAML 文件包含以下结构：

```yaml
search_expressions:
- source: semanticscholar
  expression: machine learning
  execution_time: '2026-02-03T16:00:00.000000'
  total: 5
  articles:
  - title: 'Physics-informed machine learning'
    url: https://www.semanticscholar.org/paper/...
    journal: Nature Reviews Physics
    detail:
      abstract: |
        Recent advances in machine learning...
      keywords:
      - Computer Science
      - Physics
      year: '2021'
    bibtex: '@article{{\n  author = {...},\n  journal = {...},\n...}}'
    journal_ranking:
      jcr:
        impact_factor: 39.5
        quartile: Q1
      cas:
        main_category: 物理与天体物理
        main_zone: "1"
        is_top: true
metadata:
  generated_at: '2026-02-03T16:00:00.000000'
  total_searches: 1
  total_articles: 5
```

**注意：** 作者信息已包含在 `bibtex` 字段中，不再单独列出。

## 作为 Python 库使用

```python
from s2_searcher import SemanticScholarSearcher
from journal_ranker import get_journal_ranking

# 创建搜索器（启用期刊分区查询）
searcher = SemanticScholarSearcher(enable_ranking=True)

# 搜索论文
articles = searcher.search(
    query="artificial intelligence",
    year="2020-2024",
    max_results=100
)

# 访问结果
for article in articles:
    print(f"标题: {article.title}")
    print(f"期刊: {article.journal}")

    # 访问期刊分区信息
    if article.journal_ranking:
        if article.journal_ranking.get('jcr'):
            jcr = article.journal_ranking['jcr']
            print(f"  JCR影响因子: {jcr.get('impact_factor')}")
            print(f"  JCR分区: {jcr.get('quartile')}")
```

## 数据说明

### 期刊分区数据

- **JCR 分区**: 2024 年数据，包含 22,249 条期刊记录
  - 影响因子 (IF)
  - Q1-Q4 分区
  - 学科分类

- **中科院分区**: 2025 年数据，包含 21,772 条期刊记录
  - 大类分区（1-4 区）
  - 小类分区（最多 6 个）
  - Top 期刊标识
  - 综述期刊标识

### 数据来源

期刊分区数据来自 [ShowJCR](https://github.com/linjie7/ShowJCR) 项目，基于：
- JCR (Journal Citation Reports) 2024
- 中科院期刊分区表 2025

## 依赖

```
pyyaml>=6.0
nest-asyncio>=1.5.0
```

## 常见问题

**Q: 期刊分区查询的数据来源是什么？**

A: 来自 ShowJCR 项目，包含 JCR（期刊引用报告）和中科院分区表的官方数据。

**Q: 如何禁用期刊分区查询？**

A: 使用 `--no-ranking` 参数，或在代码中设置 `enable_ranking=False`。

**Q: Semantic Scholar 的数据质量如何？**

A: 非常好。包含来自 arXiv、ACL、ACM 等的高质量论文，引用关系完整。

**Q: 如何提高请求限制？**

A: 申请免费的 API Key: https://www.semanticscholar.org/product/api#api-key

## 版本

**版本**: v1.0.0
**状态**: ✅ 生产就绪
**最后更新**: 2026-02-03

## 许可

本工具基于 Semantic Scholar API 和 ShowJCR 数据构建，仅供学术研究使用。
