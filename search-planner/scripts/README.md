# 学术论文搜索工具

基于 Semantic Scholar API 的学术论文检索工具，快速获取论文元数据。

## 目录结构

```
search-planner/scripts/
├── s2_searcher.py          # Semantic Scholar 搜索器
├── search_papers.py        # 统一搜索入口
├── test_searchers.py       # 功能验证脚本
├── requirements.txt        # 依赖清单
├── README.md               # 本文档
└── results/                # 搜索结果目录
    ├── s2_ai_results.yaml
    ├── s2_deep_learning_results.yaml
    ├── s2_xai_results.yaml
    └── s2_transformer_results.yaml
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
  -o OUTPUT, --output OUTPUT
                        输出 YAML 文件路径

可选参数:
  --year YEAR            年份范围（如 2020-2024）
  --venue VENUE [VENUE ...]
                        期刊/会议列表
  --field FIELD [FIELD ...]
                        研究领域列表
  --min-citation MIN_CITATION
                        最小引用数
  --max-results MAX_RESULTS
                        最大结果数（默认: 100）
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
  - title: 'Sparks of Artificial General Intelligence: Early experiments with GPT-4'
    url: https://www.semanticscholar.org/paper/8dbd57469bb32e6d57f23f5e765bf1c9ac8e080c
    authors:
    - Sébastien Bubeck
    - Varun Chandrasekaran
    - Ronen Eldan
    journal: ArXiv
    detail:
      abstract: |
        Artificial intelligence (AI) researchers have been developing...
      keywords:
      - Computer Science
      year: '2023'
    bibtex: '@article{{\n  author = {Sébastien Bubeck...},\n  journal = {ArXiv},\n...}}'
metadata:
  generated_at: '2026-02-02T17:43:59.856531'
  total_searches: 1
  total_articles: 5
```

## 模块化使用

### 作为 Python 库

```python
from s2_searcher import SemanticScholarSearcher

# 创建搜索器
searcher = SemanticScholarSearcher()

# 搜索论文
articles = searcher.search(
    query="artificial intelligence",
    year="2020-2024",
    max_results=100
)

# 访问结果
for article in articles:
    print(f"标题: {article.title}")
    print(f"作者: {', '.join(article.authors)}")
    print(f"年份: {article.year}")
    print(f"期刊: {article.journal}")
    print(f"摘要: {article.abstract[:100]}...")
    print()
```

## 已完成的搜索

| 搜索主题 | 结果文件 | 论文数 |
|---------|---------|--------|
| 人工智能 | `s2_ai_results.yaml` | 5 |
| 深度学习 | `s2_deep_learning_results.yaml` | 10 |
| 可解释 AI | `s2_xai_results.yaml` | 8 |
| Transformer | `s2_transformer_results.yaml` | 3 |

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
```

## 常见问题

**Q: 为什么移除了 Web of Science？**

A: WoS 有反爬虫机制，需要复杂的浏览器自动化且容易失败。Semantic Scholar 提供 API，更稳定可靠。

**Q: Semantic Scholar 的数据质量如何？**

A: 非常好。包含来自 arXiv、ACL、ACM 等的高质量论文，引用关系完整。

**Q: 如何提高请求限制？**

A: 申请免费的 API Key: https://www.semanticscholar.org/product/api#api-key

**Q: 可以获取全文吗？**

A: 可以获取公开的 PDF 链接，但大部分论文需要订阅访问。

## 后续改进

- [ ] 添加结果去重功能
- [ ] 支持增量搜索
- [ ] 导出为 CSV/JSON 格式
- [ ] 添加引用关系分析
- [ ] 实现本地缓存

---

**版本**: v2.0（仅 Semantic Scholar）
**状态**: ✅ 生产就绪
**最后更新**: 2026-02-02
