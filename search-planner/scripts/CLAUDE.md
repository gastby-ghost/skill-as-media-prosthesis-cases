# Search Planner Scripts 代码文档

## 项目概述

智能检索执行系统，包含三个主要子项目：

1. **cnki-search-tool** - CNKI（中国知网）搜索和引用提取
2. **semanticscholar** - Semantic Scholar API 客户端
3. **yaml-bibtex-fixer** - YAML BibTeX 格式修复工具

核心功能：
- CNKI 专业检索表达式执行
- GB/T 7714-2015 → BibTeX 格式转换
- Semantic Scholar 论文搜索和元数据获取
- 并发抓取和反爬虫处理

---

## 架构图

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Search Planner Scripts                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                    cnki-search-tool                             │ │
│  │  ┌──────────┐    ┌──────────────┐    ┌───────────────┐          │ │
│  │  │   CLI    │───▶│ CNKISearcher │───▶│  JSONStorage  │          │ │
│  │  │ (click)  │    │              │    │               │          │ │
│  │  └──────────┘    └──────────────┘    └───────────────┘          │ │
│  │       │                 │                                        │ │
│  │       ▼                 ▼                                        │ │
│  │  ┌──────────┐    ┌──────────────┐    ┌───────────────┐          │ │
│  │  │  search  │    │BrowserManager│    │   Parsers     │          │ │
│  │  │  batch   │    │   PagePool   │    │               │          │ │
│  │  │  export  │    │   AuthMgr    │    │               │          │ │
│  │  └──────────┘    └──────────────┘    └───────────────┘          │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                    semanticscholar                              │ │
│  │  ┌──────────────────────┐  ┌─────────────────────────────────┐  │ │
│  │  │   SemanticScholar    │  │   AsyncSemanticScholar          │  │ │
│  │  │   (同步封装)          │  │   (异步实现)                     │  │ │
│  │  └──────────────────────┘  └─────────────────────────────────┘  │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                                                                      │
│  ┌────────────────────────────────────────────────────────────────┐ │
│  │                    yaml-bibtex-fixer                            │ │
│  │  从 YAML 文件修复 BibTeX 格式问题                                │ │
│  └────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 第一部分：cnki-search-tool

### 目录结构

```
cnki-search-tool/
├── main.py                    # 入口
├── requirements.txt
├── config/settings.json       # 配置
├── src/
│   ├── cli/
│   │   ├── main.py           # Click 命令定义
│   │   └── pdf_batch.py      # PDF 批处理命令
│   ├── scraper/
│   │   ├── cnki_searcher.py  # CNKI 搜索核心逻辑
│   │   └── advanced_search_scraper.py  # 高级搜索
│   ├── parser/
│   │   ├── citation_converter.py    # GB/T → BibTeX
│   │   ├── search_page_parser.py    # 搜索结果解析
│   │   └── advanced_search_parser.py
│   ├── browser/
│   │   ├── browser_manager.py       # 浏览器生命周期
│   │   ├── page_pool.py             # 页面池（并发控制）
│   │   └── auth_handler.py          # 验证处理
│   ├── auth/                        # 认证模块
│   │   ├── auth_manager_facade.py   # Facade 入口
│   │   ├── auth_manager_core.py     # 核心管理器
│   │   ├── auth_detection_strategy.py
│   │   ├── auth_drag.py             # 滑块模拟
│   │   └── auth_ocr.py              # 验证码 OCR
│   ├── storage/
│   │   ├── json_storage.py          # JSON 存储
│   │   └── yaml_storage.py          # YAML 存储
│   └── utils/
│       └── logger.py                # 日志工具
└── tests/
```

### CLI 命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `search` | 搜索单篇论文 | `python main.py "论文标题"` |
| `batch` | 批量搜索 | `python main.py batch queries.txt` |
| `export` | 导出 BibTeX | `python main.py export citations.json -o output.bib` |
| `adv` | 高级专业检索 | `python main.py adv "TI='人工智能'"` |
| `pdf-batch` | PDF 目录批处理 | `python main.py pdf-batch /path/to/pdfs` |

### 核心模块

#### CNKISearcher (`src/scraper/cnki_searcher.py`)

| 方法 | 说明 |
|------|------|
| `search(query)` | 单次搜索，返回引用数据 |
| `_search_single(page, query)` | 使用给定页面执行搜索 |
| `search_multiple(queries, pool_size)` | 批量并发搜索 |

**返回数据结构**：
```json
{
  "query": "搜索词",
  "title": "论文标题",
  "authors": ["作者1"],
  "journal": "期刊名",
  "year": "2024",
  "gbt7714": "GB/T 7714-2015 格式引用",
  "bibtex": "@article{...}"
}
```

#### PagePool (`src/browser/page_pool.py`)

页面池管理器，实现：
- 单浏览器上下文 + 多页面并发
- 信号量控制并发数量
- 页面复用，减少创建开销
- 错误隔离

#### CitationConverter (`src/parser/citation_converter.py`)

将 GB/T 7714-2015 格式引用转换为 BibTeX：

```
输入: [1]作者.标题[J].期刊,2024,1(1):1-10
输出: @article{cnki1, title={...}, author={...}, ...}
```

### 高级搜索用法

```bash
# 单个表达式
python main.py adv "TI='人工智能' AND KY='深度学习'"

# 多个表达式
python main.py adv "TI='人工智能'" "TI='机器学习'" "TI='深度学习'"

# 带年份范围
python main.py adv "TI='人工智能' AND (YE>=2020 AND YE<=2024)"

# 每个表达式获取更多文章
python main.py adv "TI='大数据'" --articles 10

# 自定义并发
python main.py adv "TI='云计算'" --pool-size 7 --no-headless
```

**字段代码**：
- `TI` = 标题 (Title)
- `KY` = 关键词 (Keywords)
- `AU` = 作者 (Author)
- `SU` = 主题 (Subject)
- `YE` = 年份 (Year)
- `AB` = 摘要 (Abstract)

**操作符**：`AND`、`OR`、`NOT`、`>=`、`<=`

---

## 第二部分：semanticscholar

### 目录结构

```
semanticscholar/
├── setup.py
├── semanticscholar/
│   ├── __init__.py
│   ├── SemanticScholar.py      # 同步客户端
│   ├── AsyncSemanticScholar.py # 异步客户端
│   ├── ApiRequester.py         # API 请求器
│   ├── Paper.py                # 论文数据类
│   ├── Author.py               # 作者数据类
│   ├── Citation.py             # 引用数据类
│   ├── PaginatedResults.py     # 分页结果
│   ├── Autocomplete.py         # 自动补全
│   ├── Dataset.py              # 数据集
│   ├── Release.py              # 发布版本
│   └── SemanticScholarException.py
└── tests/
```

### SemanticScholar 客户端

**初始化**：
```python
from semanticscholar import SemanticScholar

# 无 API Key（受限）
sch = SemanticScholar()

# 有 API Key（更高限额）
sch = SemanticScholar(api_key='your-api-key')
```

**核心方法**：

| 方法 | 说明 |
|------|------|
| `get_paper(paper_id, fields)` | 获取单篇论文 |
| `get_papers(paper_ids, fields)` | 批量获取论文 |
| `search_paper(query, ...)` | 搜索论文 |
| `get_paper_citations(paper_id)` | 获取引用 |
| `get_paper_references(paper_id)` | 获取参考文献 |
| `get_author(author_id)` | 获取作者 |
| `search_author(query)` | 搜索作者 |
| `get_recommended_papers(paper_id)` | 获取推荐论文 |

**搜索参数**：
```python
results = sch.search_paper(
    query='deep learning',
    year='2020-2024',           # 年份范围
    min_citation_count=10,      # 最小引用数
    open_access_pdf=True,       # 仅开放获取
    fields_of_study=['Computer Science'],
    limit=100
)
```

**支持的论文 ID 类型**：
- S2PaperId
- CorpusId
- DOI
- ArXivId
- PMID / PMCID
- URL (semanticscholar.org, arxiv.org, etc.)

---

## 第三部分：yaml-bibtex-fixer

### 功能

修复 YAML 文件中 BibTeX 格式问题：
- 转义特殊字符
- 修复引号问题
- 标准化格式

### 用法

```bash
python yaml-bibtex-fixer/main.py input.yaml -o output.yaml
```

---

## 依赖关系

### cnki-search-tool

```bash
playwright         # 浏览器自动化
click              # CLI 框架
lxml               # XPath 解析
pyyaml             # YAML 支持
ddddocr            # 验证码 OCR（可选）
```

### semanticscholar

```bash
httpx              # HTTP 客户端
asyncio            # 异步支持
nest_asyncio       # 嵌套事件循环
```

---

## 环境变量

```bash
# .env 文件
# Semantic Scholar API Key（可选，提高限额）
SEMANTIC_SCHOLAR_API_KEY=your-api-key

# CNKI 认证（可选）
CNKI_USERNAME=your_username
CNKI_PASSWORD=your_password

# 代理（中国大陆地区）
PROXY_PORT=7890
```

---

## 典型工作流

### CNKI 文献检索

```bash
# 步骤1: 简单搜索
python main.py search "新质生产力赋能乡村文化振兴"

# 步骤2: 高级检索
python main.py adv "TI='人工智能' AND KY='医疗'" --articles 10 --output results.yaml

# 步骤3: 导出 BibTeX
python main.py export citations.json -o references.bib
```

### Semantic Scholar 检索

```python
from semanticscholar import SemanticScholar

sch = SemanticScholar()

# 搜索论文
results = sch.search_paper('machine learning', limit=10)

for paper in results:
    print(f"{paper.title} ({paper.year})")
    print(f"  Citations: {paper.citationCount}")
```

### PDF 文献集引用提取

```bash
# 从 PDF 目录批量提取
python main.py pdf-batch ./articles/ --pool-size 10 -o citations.json
```

---

## 数据流

```
CNKI 搜索
    │
    ▼
┌───────────────────┐
│  CNKISearcher     │  Playwright 浏览器
│  AdvancedSearch   │  PagePool 并发
└───────────────────┘
    │
    ▼
GB/T 7714-2015 引用
    │
    ▼
┌───────────────────┐
│ CitationConverter │  格式转换
└───────────────────┘
    │
    ▼
BibTeX 格式
    │
    ├──▶ citations.json
    └──▶ references.bib

Semantic Scholar 搜索
    │
    ▼
┌───────────────────┐
│ SemanticScholar   │  REST API
│ AsyncSemanticScholar │
└───────────────────┘
    │
    ▼
Paper/Author 对象
    │
    └──▶ 论文元数据
```

---

## 配置

### cnki-search-tool (config/settings.json)

```json
{
  "browser": {
    "headless": true,
    "pool_size": 5,
    "request_delay": 0.5
  },
  "auth": {
    "scenario": "aggressive",
    "auto_solve": true
  },
  "performance": {
    "batch_size": 10,
    "max_retries": 3
  }
}
```

### 性能调优

| 场景 | pool_size | request_delay |
|------|-----------|---------------|
| 快速执行 | 10 | 0.3 |
| 平衡（推荐） | 5 | 0.5 |
| 减少验证码 | 3 | 1.5 |

---

## 重要提示

### CNKI 特定注意事项
- CNKI 使用自定义验证（滑块验证码）
- 尊重 `request_delay` 以避免被封锁
- 复杂查询使用专业搜索
- 遵守服务条款

### 反爬虫规避
- 从保守设置开始（pool_size=5）
- 根据验证码频率调整
- 使用真实浏览器用户代理字符串

### 资源管理
- 始终关闭爬虫：`await scraper.close()` 或使用 `async with`
- PagePool 自动管理并发
- 浏览器启动成本高（~1-3秒）

### 并发最佳实践
- 所有爬虫方法都是异步的
- 调用时始终使用 `await`
- 顶层执行使用 `asyncio.run()`
