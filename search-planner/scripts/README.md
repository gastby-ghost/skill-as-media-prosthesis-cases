# 学术论文搜索工具

基于 Semantic Scholar API 的学术论文检索工具，快速获取论文元数据。

## 目录结构

```
search-planner/scripts/
├── journal_ranker.py       # 期刊分区查询模块（JCR + 中科院分区）
├── s2_searcher.py          # Semantic Scholar 搜索器
├── search_papers.py        # 统一搜索入口
├── requirements.txt        # 依赖清单
├── README.md               # 本文档
└── results/                # 搜索结果目录
```

## 快速开始

### 1. 安装依赖

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 基础搜索

```bash
python search_papers.py -s "artificial intelligence" -o results.yaml
```

### 3. 高级搜索

```bash
python search_papers.py \
  -s "machine learning" \
  --year 2020-2024 \
  --venue "Nature" "Science" \
  --max-results 50 \
  -o results.yaml
```

## 使用方法

### 命令行参数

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

### 使用示例

#### 示例 1: 基础搜索

```bash
python search_papers.py \
  -s "deep learning" \
  -o results/deep_learning.yaml
```

#### 示例 2: 按年份过滤

```bash
python search_papers.py \
  -s "neural networks" \
  --year 2020-2024 \
  -o results/recent.yaml
```

#### 示例 3: 高质量论文

```bash
python search_papers.py \
  -s "computer vision" \
  --min-citation 100 \
  --max-results 20 \
  -o results/high_quality.yaml
```

#### 示例 4: 特定期刊

```bash
python search_papers.py \
  -s "artificial intelligence" \
  --venue "Nature" "Science" "Cell" \
  --year 2023-2024 \
  -o results/top_journals.yaml
```

## 输出格式

生成的 YAML 文件包含以下结构：

```yaml
search_expressions:
- source: semanticscholar
  expression: artificial intelligence
  execution_time: '2026-02-02T17:43:26.088811'
  total: 5
  articles:
  - title: 'Physics-informed machine learning'
    url: https://www.semanticscholar.org/paper/53c9f3c34d8481adaf24df3b25581ccf1bc53f5c
    journal: Nature Reviews Physics
    detail:
      abstract: |
        Recent advances in machine learning...
      keywords:
      - Computer Science
      - Physics
      year: '2021'
    bibtex: '@article{{\n  author = {G. Karniadakis and I. Kevrekidis...},\n  journal = {Nature Reviews Physics},\n...}}'
    journal_ranking:
      journal: Nature Reviews Physics
      jcr:
        issn: "2522-5820"
        eissn: "2522-5820"
        category: "PHYSICS, APPLIED(SCIE);PHYSICS, MULTIDISCIPLINARY(SCIE)"
        impact_factor: 39.5
        quartile: Q1
        rank: 1/187
      cas:
        journal: Nature Reviews Physics
        year: "2025"
        issn: "2522-5820/2522-5820"
        is_review: true
        is_oa: false
        database: SCIE
        main_category: 物理与天体物理
        main_zone: "1"
        is_top: true
        sub_categories:
        - category: PHYSICS, APPLIED 物理：应用
          zone: "1"
        - category: PHYSICS, MULTIDISCIPLINARY 物理：综合
          zone: "1"
metadata:
  generated_at: '2026-02-02T17:43:59.856531'
  total_searches: 1
  total_articles: 5
```

**注意：** 作者信息已包含在 `bibtex` 字段中，不再单独列出。

## 模块化使用

### 作为 Python 库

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
    print(f"年份: {article.year}")
    print(f"期刊: {article.journal}")

    # 访问期刊分区信息
    if article.journal_ranking:
        if article.journal_ranking.get('jcr'):
            jcr = article.journal_ranking['jcr']
            print(f"  JCR影响因子: {jcr.get('impact_factor')}")
            print(f"  JCR分区: {jcr.get('quartile')}")
        if article.journal_ranking.get('cas'):
            cas = article.journal_ranking['cas']
            print(f"  中科院分区: {cas.get('main_category')} {cas.get('main_zone')}区")
    print()
```

### 查询单个期刊的分区信息

```python
from journal_ranker import get_journal_ranking

# 查询期刊
info = get_journal_ranking("Nature")

# 访问 JCR 信息
if info['jcr']:
    print(f"影响因子: {info['jcr']['impact_factor']}")
    print(f"分区: {info['jcr']['quartile']}")

# 访问中科院分区信息
if info['cas']:
    print(f"大类: {info['cas']['main_category']} {info['cas']['main_zone']}区")
```

## 技术说明

### Semantic Scholar API

- **数据源**: Semantic Scholar Graph API
- **认证**: 无需 API Key（可选，提高限制）
- **速率限制**: 每 5 分钟 100 次请求
- **返回字段**: 标题、作者、摘要、关键词、引用数等

### 优势

✅ 免费 API，无需订阅
✅ 无需登录认证
✅ 速度快
✅ 数据完整（标题、作者、摘要、引用）
✅ 支持丰富的过滤条件
✅ 返回 BibTeX 格式

## 依赖

```
playwright>=1.40.0
beautifulsoup4>=4.12.0
pyyaml>=6.0
semanticscholar>=0.11.0 (本地安装)
nest-asyncio>=1.5.0
```

## 数据源

### ShowJCR 期刊分区数据

- **JCR 分区**: 2022-2024 年数据，包含影响因子和 Q1-Q4 分区
- **中科院分区**: 2022-2025 年数据，包含大类分区、小类分区、Top 期刊标识
- **数据文件**: 位于 `ShowJCR/中科院分区表及JCR原始数据文件/`

## 常见问题

**Q: 为什么移除了 Web of Science？**

A: WoS 有反爬虫机制，需要复杂的浏览器自动化且容易失败。Semantic Scholar 提供 API，更稳定可靠。

**Q: Semantic Scholar 的数据质量如何？**

A: 非常好。包含来自 arXiv、ACL、ACM 等的高质量论文，引用关系完整。

**Q: 如何提高请求限制？**

A: 申请免费的 API Key: https://www.semanticscholar.org/product/api#api-key

**Q: 可以获取全文吗？**

A: 可以获取公开的 PDF 链接，但大部分论文需要订阅访问。

**Q: 期刊分区查询的数据来源是什么？**

A: 来自 ShowJCR 项目，包含 JCR（期刊引用报告）和中科院分区表的官方数据。

**Q: 如何禁用期刊分区查询？**

A: 使用 `--no-ranking` 参数，或在代码中设置 `enable_ranking=False`。

## 后续改进

- [ ] 添加结果去重功能
- [ ] 支持增量搜索
- [ ] 导出为 CSV/JSON 格式
- [ ] 添加引用关系分析
- [ ] 实现本地缓存
- [x] 整合期刊分区信息（JCR + 中科院）

---

**版本**: v3.0（添加期刊分区查询）
**状态**: ✅ 生产就绪
**最后更新**: 2026-02-03
