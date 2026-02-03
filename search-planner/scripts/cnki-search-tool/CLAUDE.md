# CNKI Search Tool - 项目文档

## 概述

专业的 CNKI（中国知网）搜索和文献提取工具。支持简单标题搜索、高级专业检索表达式、并发文章抓取，以及自动 GB/T 7714-2015 到 BibTeX 格式转换。

**核心功能**：
- **简单搜索**：按文章标题搜索并提取文献引用
- **高级搜索**：执行专业检索表达式（TI、KY、AU、SU、YE、AB）
- **并发抓取**：使用连接池快速提取文章详情（5-10个并发页面）
- **文献转换**：自动将 GB/T 7714-2015 格式转换为 BibTeX 格式
- **批量处理**：一次搜索多个查询
- **反爬虫**：内置验证码检测和处理（滑块、OCR、手动干预）

## 架构概览

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLI 层                                  │
│                    (src/cli/main.py)                            │
│  search | adv | batch | export | pdf-batch                     │
└────────────────────────┬────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                      爬虫层 (Scraper Layer)                     │
│  ┌──────────────────────┐  ┌─────────────────────────────────┐ │
│  │   CNKISearcher       │  │   AdvancedSearchScraper          │ │
│   │ (简单标题搜索)       │  │  (专业检索表达式)                │ │
│  └──────────────────────┘  └─────────────────────────────────┘ │
└────────────────────────┬────────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┬───────────────────┐
        │                │                │                   │
┌───────▼──────┐  ┌──────▼──────┐  ┌────▼──────┐  ┌────────▼────────┐
│   浏览器      │  │   解析器    │  │   认证     │  │      存储        │
│   管理        │  │  (lxml+     │  │ (滑块+     │  │   (JSON + YAML)  │
│  (Playwright) │  │   XPath)    │  │   OCR)     │  │                  │
└──────────────┘  └─────────────┘  └───────────┘  └─────────────────┘
```

## 目录结构

```
cnki-search-tool/
├── config/
│   └── settings.json           # 配置（浏览器、认证、性能）
├── src/
│   ├── auth/                   # 认证和反爬虫
│   │   ├── auth_manager_facade.py
│   │   ├── auth_manager_core.py
│   │   ├── auth_detection_strategy.py
│   │   ├── auth_drag.py        # 滑块模拟
│   │   └── auth_ocr.py         # 验证码 OCR
│   ├── browser/                # 浏览器生命周期和页面池
│   │   ├── browser_manager.py
│   │   ├── page_pool.py        # 并发页面管理
│   │   └── auth_handler.py
│   ├── cli/                    # 命令行界面
│   │   ├── main.py             # Click 命令
│   │   └── pdf_batch.py        # PDF 批处理
│   ├── parser/                 # HTML/内容解析
│   │   ├── search_page_parser.py
│   │   ├── advanced_search_parser.py
│   │   ├── article_detail_parser.py
│   │   └── citation_converter.py  # GB/T 7714 → BibTeX
│   ├── scraper/                # 高级爬虫
│   │   ├── cnki_searcher.py    # 简单搜索
│   │   └── advanced_search_scraper.py  # 专业搜索
│   ├── storage/                # 持久化存储
│   │   ├── json_storage.py
│   │   └── yaml_storage.py
│   └── utils/                  # 工具模块
│       └── logger.py           # 日志配置
├── tests/                      # 测试套件
│   ├── test_cli.py
│   ├── test_cnki_searcher.py
│   ├── test_parser.py
│   └── test_integration.py
├── main.py                     # 入口文件
├── requirements.txt            # 依赖
└── CLAUDE.md                   # 本文件
```

## 快速开始

### 安装

```bash
# 安装依赖
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install
```

### 基本用法

```bash
# 按标题简单搜索
python main.py search "新质生产力赋能乡村文化振兴"

# 高级专业搜索
python main.py adv "TI='人工智能' AND KY='深度学习'"

# 多个表达式并自定义设置
python main.py adv "TI='人工智能'" "TI='机器学习'" \
    --articles 10 --pool-size 7 --output results.yaml

# 导出文献到 BibTeX
python main.py export citations.json -o references.bib
```

## 核心工作流程

### 流程 1：单篇文章文献引用

```bash
# 搜索并获取 BibTeX
python main.py search "论文标题"

# 输出包含 GB/T 7714 和 BibTeX 格式
# 保存到：citations.json（默认）
```

### 流程 2：文献综述（专业搜索）

```bash
# 搜索多个专业表达式
python main.py adv \
    "TI='人工智能' AND KY='医疗'" \
    "TI='机器学习' AND KY='诊断'" \
    --articles 10 \
    --pool-size 7 \
    --output review.yaml

# 结果包含：摘要、关键词、作者、机构、基金
```

### 流程 3：从文件批量处理

```bash
# 创建 queries.txt
cat > queries.txt <<EOF
新质生产力赋能乡村文化振兴
人工智能在深度学习中的应用
区块链技术研究
EOF

# 批量搜索
python main.py batch queries.txt
```

### 流程 4：PDF 文献集引用提取

```bash
# 从下载的 PDF 提取引用
python main.py pdf-batch ~/papers --output citations.json

# 转换为 BibTeX 用于 LaTeX
python main.py export citations.json -o references.bib
```

## 配置

### 设置（config/settings.json）

```json
{
  "browser": {
    "headless": true,
    "pool_size": 5,
    "request_delay": 0.5,
    "viewport": {"width": 1920, "height": 1080}
  },
  "auth": {
    "scenario": "aggressive",
    "auto_solve": true,
    "manual_wait_seconds": 1800
  },
  "performance": {
    "batch_size": 10,
    "max_retries": 3,
    "search_timeout": 30000
  }
}
```

### 性能调优

**减少验证码**：
```json
{"browser": {"pool_size": 3, "request_delay": 1.5}}
```

**加快执行**：
```json
{"browser": {"pool_size": 10, "request_delay": 0.3}}
```

**调试**：
```bash
python main.py adv "TI='测试'" --no-headless --pool-size 1
```

## 模块文档

每个模块都有自己的 CLAUDE.md 详细文档：

| 模块 | 文档 |
|--------|---------------|
| **认证** | [src/auth/CLAUDE.md](src/auth/CLAUDE.md) - 验证码处理、检测策略 |
| **浏览器** | [src/browser/CLAUDE.md](src/browser/CLAUDE.md) - PagePool、浏览器生命周期 |
| **CLI** | [src/cli/CLAUDE.md](src/cli/CLAUDE.md) - 命令用法、选项 |
| **解析器** | [src/parser/CLAUDE.md](src/parser/CLAUDE.md) - XPath 模式、文献转换 |
| **爬虫** | [src/scraper/CLAUDE.md](src/scraper/CLAUDE.md) - 抓取编排 |
| **存储** | [src/storage/CLAUDE.md](src/storage/CLAUDE.md) - JSON/YAML 格式 |
| **工具** | [src/utils/CLAUDE.md](src/utils/CLAUDE.md) - 日志配置 |
| **测试** | [tests/CLAUDE.md](tests/CLAUDE.md) - 测试模式、fixtures |
| **配置** | [config/CLAUDE.md](config/CLAUDE.md) - 设置结构、配置文件 |

## 常见开发任务

### 添加新 CLI 命令

```python
# src/cli/main.py
@cli.command()
@click.argument('arg')
@click.pass_context
def new_command(ctx, arg):
    """命令描述"""
    async def run():
        # 异步实现
        pass
    asyncio.run(run())
```

### 添加新搜索字段

```python
# src/parser/advanced_search_parser.py
# 添加字段代码映射
FIELD_CODES = {
    'TI': '标题',
    'KY': '关键词',
    'NEW_FIELD': '新字段'  # 在此添加
}
```

### 修改文献转换

```python
# src/parser/citation_converter.py
def gbt7714_to_bibtex(self, gbt_string: str) -> str:
    # 修改转换逻辑
    pass
```

### 调整 PagePool 设置

```python
# 在 AdvancedSearchScraper 中
scraper = AdvancedSearchScraper(
    pool_size=7,        # 并发页面数
    request_delay=0.5   # 请求间延迟
)
```

## 测试

### 运行测试

```bash
# 所有测试
pytest tests/

# 仅单元测试（快速）
pytest tests/ -m unit

# 生成覆盖率报告
pytest tests/ --cov=src --cov-report=html
```

### 测试结构

- **单元测试**：快速、模拟依赖
- **集成测试**：真实浏览器、网络请求
- **端到端测试**：完整工作流验证

详见 [tests/CLAUDE.md](tests/CLAUDE.md) 获取详细测试指南。

## 故障排除

### 频繁出现验证码

```bash
# 减少并发数
python main.py adv "TI='人工智能'" --pool-size 3

# 使用最小认证场景
# 编辑 config/settings.json: "auth": {"scenario": "minimal"}
```

### 无搜索结果

- 检查表达式语法：`TI='人工智能'`（使用单引号）
- 验证字段代码：TI、KY、AU、SU、YE、AB
- 检查年份范围格式：`(YE>=2020 AND YE<=2024)`

### 浏览器崩溃

```bash
# 减少池大小
python main.py adv "TI='人工智能'" --pool-size 3

# 显示浏览器进行调试
python main.py adv "TI='人工智能'" --no-headless
```

### 执行缓慢

- 增加池大小：`--pool-size 10`
- 检查网络带宽
- 验证使用无头模式：`--headless`

## 性能基准

| 配置 | 50 篇文章 | 100 篇文章 | 500 篇文章 |
|--------------|-------------|--------------|--------------|
| pool_size=3  | ~60秒        | ~120秒        | ~600秒        |
| pool_size=5  | ~40秒        | ~80秒         | ~400秒        |
| pool_size=10 | ~25秒        | ~50秒         | ~250秒        |

*基准测试基于稳定网络，每篇文章平均抓取时间 3 秒*

## 依赖

**核心**：
- `playwright>=1.40.0` - 浏览器自动化
- `lxml>=4.9.0` - HTML 解析（XPath）
- `click>=8.0.0` - CLI 框架
- `pyyaml>=6.0` - YAML 支持

**可选**：
- `ddddocr>=1.4.11` - 验证码 OCR
- `pytest>=7.0.0` - 测试
- `pytest-asyncio` - 异步测试支持

## 重要提示

### CNKI 特定注意事项
- CNKI 使用自定义验证（`.verifybox-top` 类）
- 尊重 `request_delay` 以避免被封锁
- 复杂查询使用专业搜索
- 遵守服务条款

### 反爬虫规避
- 从保守设置开始（pool_size=5）
- 根据验证码频率调整
- 使用真实浏览器用户代理字符串
- 尽可能随机化延迟

### 资源管理
- 始终关闭爬虫：`await scraper.close()` 或使用 `async with`
- PagePool 自动管理并发
- 浏览器启动成本高（~1-3秒）
- 尽可能使用上下文管理器

### 代码质量
- 遵循现有模式（facade、factory、strategy）
- 为新功能添加测试
- 更新文档
- 使用类型提示提高清晰度

## 版本历史

- **v1.0**：初始版本，包含简单搜索和文献转换
- **v1.1**：添加高级专业搜索和并发抓取
- **v1.2**：集成认证系统和验证码处理
- **v1.3**：添加 PDF 批处理和 YAML 导出

## 贡献指南

添加新功能时：

1. **先探索**：使用 Task 工具的 Explore agent 了解代码库
2. **规划变更**：重要功能使用 EnterPlanMode
3. **编写测试**：遵循 TDD 工作流（先写测试）
4. **代码审查**：实现后使用 code-reviewer agent
5. **更新文档**：保持 CLAUDE.md 文件最新

## 许可和伦理

- 仅用于学术研究
- 尊重 CNKI 的服务条款和 robots.txt
- 控制请求频率以避免服务器过载
- 考虑速率限制和并发池的影响
- 数据使用应遵守版权法律
