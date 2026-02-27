# 统一的检索结果 YAML 格式规范

## 目标

统一 CNKI 和 Semantic Scholar 的输出格式，使后续处理脚本无需区分数据源。

## 完整格式示例

```yaml
metadata:
  generated_at: '2026-02-05T02:15:48.258454'  # 生成时间（统一字段名）
  total_searches: 1                            # 总检索次数（统一字段名）
  total_articles: 20                           # 总文章数（统一字段名）

search_expressions:
  - source: cnki                               # 数据源：cnki | semanticscholar
    expression: 'TI=共进化+技术'                # 检索式
    execution_time: '2026-02-05T02:15:10.749363'  # 执行时间
    total: 20                                   # 检索到的文章数（统一字段名）

    articles:
      - title: '基于科研语义单元的技术演化因果网络构建研究'
        url: 'https://kns.cnki.net/kcms2/article/...'
        journal: '情报理论与实践'
        authors:                               # 统一：作者列表在顶层
          - 邢诚涵
          - 谢靖
          - 王猛
        year: '2024'                           # 统一：年份在顶层

        detail:                                # 统一：详细信息在 detail 内
          abstract: '...'
          keywords:
            - 因果关联网络
            - 技术演化推理

        bibtex: "@article{..."                 # 统一：BibTeX 在顶层

        # AI 分析结果（可选）
        grade: P1                              # 质量等级
        reason: '摘要论证清晰，...'            # 评级理由
```

## 核心设计原则

### 1. metadata 字段统一

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| `generated_at` | string | 生成时间（ISO 8601） | `'2026-02-05T02:15:48.258454'` |
| `total_searches` | int | 总检索次数 | `1` |
| `total_articles` | int | 总文章数 | `20` |

**废弃字段**：
- ❌ `scraped_at`（CNKI 旧格式）
- ❌ `total_expressions`（CNKI 旧格式）
- ❌ `success_count`、`error_count`（合并到元数据或单独日志）

### 2. search_expressions 子字段统一

| 字段名 | 类型 | 必需 | 说明 |
|--------|------|------|------|
| `source` | string | ✅ | 数据源：`cnki` 或 `semanticscholar` |
| `expression` | string | ✅ | 检索式 |
| `execution_time` | string | ✅ | 执行时间（ISO 8601） |
| `total` | int | ✅ | 检索到的文章数 |
| `articles` | list | ✅ | 文章列表 |

**废弃字段**：
- ❌ `scraped_count`（CNKI 旧格式）
- ❌ `total_found`（CNKI 旧格式）
- ❌ `error`（错误信息应在单独的日志文件中）

### 3. article 字段统一（核心）

**顶层字段（直接在 article 下）**：
```yaml
- title: '...'         # 标题（必需）
  url: '...'           # URL（必需）
  journal: '...'       # 期刊（可选）
  authors:             # 作者列表（统一：列表格式，在顶层）
    - 作者1
    - 作者2
  year: '2024'         # 年份（统一：在顶层）
  bibtex: "@article{...}"  # BibTeX（统一：在顶层，不在 detail 内）
  arxiv_id: '2306.04025'  # arXiv ID（可选，用于版本匹配）
  version_mapping:        # arXiv 与正式版本映射（可选）
    arxiv_id: '2306.04025'
    arxiv_doi: '10.48550/arXiv.2306.04025'
    official_doi: '10.1234/example.2024.001'  # 正式发表后的 DOI
    status: 'published'  # preprint 或 published
```

**detail 字段（详细信息）**：
```yaml
  detail:
    abstract: '...'    # 摘要
    keywords:          # 关键词列表
      - 关键词1
      - 关键词2
```

**可选的 AI 分析字段**：
```yaml
  grade: P1            # 质量等级（P0-P3）
  reason: '...'        # 评级理由
```

### 4. 字段位置对照表

| 字段 | CNKI 旧格式 | S2 旧格式 | 统一格式 |
|------|-------------|-----------|----------|
| 作者 | `authors: []` 在顶层 | ❌ 在 bibtex 字符串中 | `authors: []` 在顶层 ✅ |
| 年份 | ❌ 缺失 | `detail.year` | `year` 在顶层 ✅ |
| BibTeX | `detail.bibtex` | `bibtex` 在顶层 | `bibtex` 在顶层 ✅ |
| 摘要 | `detail.abstract` | `detail.abstract` | `detail.abstract` ✅ |
| 关键词 | `detail.keywords` | `detail.keywords` | `detail.keywords` ✅ |
| arXiv ID | ❌ 缺失 | ❌ 在 externalIds | `arxiv_id` 在顶层 ✅ |
| 版本映射 | ❌ 缺失 | ❌ 缺失 | `version_mapping` 在顶层 ✅ |

## 迁移路径

### 阶段 1：定义格式（当前）

- ✅ 创建格式规范文档
- ⏳ 修改 CNKI 工具输出
- ⏳ 修改 S2 工具输出

### 阶段 2：修改输出脚本

1. **cnki-search-tool/src/storage/yaml_storage.py**
   - 修改 `save_search_results()` 输出统一格式
   - 添加 `authors` 字段提取（从 `detail.authors_detail`）
   - 添加 `year` 字段提取
   - 移动 `bibtex` 到顶层

2. **paper-search-tool/search_papers.py**
   - 修改 `article_to_result_dict()` 添加 `authors` 字段
   - 将 `year` 移到顶层（从 `detail.year`）
   - `bibtex` 已在顶层，无需修改

### 阶段 3：更新消费脚本

1. **merge_search_results.py**
   - 简化：不再区分 CNKI 和 S2 格式
   - 统一提取：`article.get('authors', [])`
   - 统一提取：`article.get('year')`

2. **batch_search_executor.py**
   - 简化 `_count_articles()` 逻辑
   - 统一使用 `expr.get('total', 0)`

## 兼容性策略

### 读取脚本（向后兼容）

```python
def load_articles(yaml_file: Path) -> List[Dict]:
    """兼容新旧格式的加载函数"""
    with open(yaml_file) as f:
        data = yaml.safe_load(f)

    articles = []
    for expr in data.get('search_expressions', []):
        for article in expr.get('articles', []):
            # 兼容旧格式：authors 在 detail 内
            if 'authors' not in article:
                detail = article.get('detail', {})
                if 'authors' in detail:
                    article['authors'] = detail['authors']

            # 兼容旧格式：year 在 detail 内
            if 'year' not in article:
                detail = article.get('detail', {})
                if 'year' in detail:
                    article['year'] = detail['year']

            articles.append(article)

    return articles
```

### 写入脚本（仅新格式）

所有新检索使用统一格式，不再生成旧格式。

## 验证清单

- [ ] CNKI 输出包含 `authors` 在顶层
- [ ] CNKI 输出包含 `year` 在顶层
- [ ] CNKI 输出 `bibtex` 在顶层
- [ ] S2 输出包含 `authors` 在顶层（从 bibtex 解析）
- [ ] S2 输出 `year` 在顶层
- [ ] metadata 字段统一（`generated_at`, `total_searches`, `total_articles`）
- [ ] search_expressions 使用 `total` 而非 `scraped_count`
- [ ] merge_search_results.py 无需区分数据源
- [ ] batch_search_executor.py 简化计数逻辑

## 示例对比

### CNKI 新格式

```yaml
metadata:
  generated_at: '2026-02-05T02:15:48.258454'
  total_searches: 1
  total_articles: 20

search_expressions:
  - source: cnki
    expression: 'TI=共进化+技术'
    execution_time: '2026-02-05T02:15:10.749363'
    total: 20

    articles:
      - title: '基于科研语义单元的技术演化因果网络构建研究'
        url: 'https://kns.cnki.net/...'
        journal: '情报理论与实践'
        authors:
          - 邢诚涵
          - 谢靖
          - 王猛
        year: '2024'
        bibtex: "@article{邢诚涵,\n  title = {...},\n  author = {邢诚涵 and 谢靖 and 王猛},\n  journal = {情报理论与实践},\n}"

        detail:
          abstract: '[目的/意义]技术演化研究...'
          keywords:
            - 因果关联网络
            - 技术演化推理

        grade: P1
        reason: '摘要论证清晰，...'
```

### Semantic Scholar 新格式

```yaml
metadata:
  generated_at: '2026-02-05T02:14:45.907207'
  total_searches: 1
  total_articles: 30

search_expressions:
  - source: semanticscholar
    expression: 'media ecology'
    execution_time: '2026-02-05T02:14:30.763046'
    total: 30

    articles:
      - title: 'The Platformization of Culture: Webtoon Platforms and Media Ecology in Korea and Beyond'
        url: 'https://www.semanticscholar.org/paper/...'
        journal: 'The Journal of Asian Studies'
        authors:
          - Heekyoung Cho
        year: '2021'
        bibtex: "@article{{\n  author = {Heekyoung Cho},\n  journal = {The Journal of Asian Studies},\n  year = {2021},\n  title = {The Platformization of Culture...},\n  url = {https://www.semanticscholar.org/paper/...},\n}"

        detail:
          abstract: 'This article examines the webtoon...'
          keywords:
            - Philosophy

        grade: P1
        reason: '摘要论证清晰，...'
```

**关键改进**：
- ✅ 完全相同的顶层结构
- ✅ `authors` 统一在顶层（列表格式）
- ✅ `year` 统一在顶层
- ✅ `bibtex` 统一在顶层
- ✅ metadata 字段完全一致
- ✅ 消费脚本无需区分数据源
