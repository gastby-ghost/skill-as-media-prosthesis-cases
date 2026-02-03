# 爬虫模块

## 概述

使用 Playwright 浏览器自动化的高级爬虫编排系统。协调浏览器、解析器、认证和存储模块来执行 CNKI 搜索和提取工作流程。

## 架构

```
cnki_searcher.py（简单搜索爬虫）
    ├── 按标题搜索
    ├── 提取 GB/T 7714 引用
    └── 转换为 BibTeX

advanced_search_scraper.py（专业搜索爬虫）
    ├── 执行搜索表达式
    ├── 解析结果列表
    ├── 并发详情抓取（PagePool）
    └── 导出为 YAML
```

## 模块说明

| 模块 | 职责 | 核心功能 |
|--------|----------------|--------------|
| **cnki_searcher.py** | 简单标题搜索 | 单篇文章搜索、引用提取 |
| **advanced_search_scraper.py** | 专业搜索 | 表达式执行、并发抓取、YAML 导出 |

## 常用使用模式

### 1. CNKISearcher（简单搜索）

```python
from src.scraper.cnki_searcher import CNKISearcher

# 初始化
searcher = CNKISearcher(headless=True, output_file='citations.json')

# 搜索单篇文章
result = await searcher.search("新质生产力赋能乡村文化振兴")

print(result['title'])    # 文章标题
print(result['gbt7714'])  # GB/T 7714 引用
print(result['bibtex'])   # BibTeX 格式

# 搜索多篇文章
queries = ["论文1", "论文2", "论文3"]
results = await searcher.search_multiple(queries)

# 清理
await searcher.close()
```

**功能说明**：
1. 打开 CNKI 首页 (https://www.cnki.net/)
2. 在搜索框输入查询词
3. 点击搜索按钮
4. 查找第一个结果
5. 点击引用导出按钮
6. 解析 GB/T 7714 格式
7. 转换为 BibTeX
8. 保存到 JSON 文件

**输出格式**：
```json
{
  "query": "search query",
  "title": "article title",
  "url": "article URL",
  "authors": ["author1", "author2"],
  "journal": "journal name",
  "year": "2024",
  "gbt7714": "[1]Author.Title[J/OL].Journal,1-10[2024-01-01].doi",
  "bibtex": "@article{...}",
  "extracted_at": "2024-01-01T12:00:00"
}
```

### 2. AdvancedSearchScraper（专业搜索）

```python
from src.scraper.advanced_search_scraper import AdvancedSearchScraper

# 上下文管理器（自动清理）
async with AdvancedSearchScraper(
    headless=True,
    pool_size=5,
    articles_per_expression=5,
    output_file="results.yaml"
) as scraper:
    # 执行单个表达式
    result = await scraper.execute_expression("TI='人工智能' AND KY='深度学习'")
    print(f"找到 {result['total_found']} 篇文章")

    # 执行多个表达式
    results = await scraper.execute_multiple_expressions([
        "TI='人工智能'",
        "TI='机器学习'",
        "TI='深度学习'"
    ])

# 结果自动保存到 YAML
```

**功能说明**：
1. 打开 CNKI 高级搜索页面
2. 点击"专业检索"标签
3. 在文本框输入表达式
4. 点击搜索按钮
5. 解析结果表（标题、URL、元数据）
6. 打开 PagePool 进行并发抓取
7. 抓取文章详情（摘要、关键词、作者、基金）
8. 保存到 YAML，包含完整元数据

**工作流程**：
```
首页 → 高级搜索 → 输入表达式
    → 结果列表 → 解析标题/URL
        → PagePool（并发）
            → 文章详情页 → 提取元数据
                → YAML 存储
```

## AdvancedSearchScraper 详细说明

### URL 和选择器

```python
HOMEPAGE_URL = "https://www.cnki.net/"
ADVANCED_SEARCH_URL = "https://kns.cnki.net/starter/advanced?rt=..."

HIGH_SEARCH_BTN = "#highSearch"
MAJOR_SEARCH_TAB = "//li[@name='majorSearch']"
TEXTAREA_INPUT = "//textarea[contains(@class, 'majorSearch')]"
SEARCH_BUTTON = "//input[@class='btn-search']"
RESULT_TABLE = "table.result-table-list"
```

### 搜索表达式执行

```python
async def execute_expression(self, expression: str) -> Dict[str, Any]:
    # 1. 从池中获取页面
    async with self.page_pool.acquire() as page:
        # 2. 导航到高级搜索
        await page.goto(self.ADVANCED_SEARCH_URL)

        # 3. 点击专业搜索标签
        await page.click(self.MAJOR_SEARCH_TAB)

        # 4. 输入表达式
        await page.fill(self.TEXTAREA_INPUT, expression)

        # 5. 点击搜索
        await page.click(self.SEARCH_BUTTON)

        # 6. 等待结果
        await page.wait_for_selector(self.RESULT_TABLE)

        # 7. 解析结果
        tree = html.fromstring(await page.content())
        results = self.search_parser.parse_results_page(tree)

        # 8. 限制为 articles_per_expression
        results = results[:self.articles_per_expression]

        # 9. 并发抓取详情
        articles = await self._scrape_articles_concurrent(results)

        return {
            'expression': expression,
            'total_found': len(all_results),
            'scraped_count': len(articles),
            'articles': articles,
            'execution_time': datetime.now().isoformat()
        }
```

### 并发详情抓取

```python
async def _scrape_articles_concurrent(self, articles: List[Dict]) -> List[Dict]:
    """
    使用 PagePool 抓取文章详情

    参数：
        articles: 包含 URL 字段的文章列表

    返回：
        添加了详情字段的文章列表
    """
    async def scrape_detail(article):
        async with self.page_pool.acquire() as page:
            await page.goto(article['url'])
            await page.wait_for_load_state('networkidle')

            # 需要时处理认证
            if self.auth_manager.detect_auth_required(page):
                await self.auth_manager.handle_verification(page)

            # 解析详情
            tree = html.fromstring(await page.content())
            detail = self.detail_parser.parse_article_detail(tree, article['url'])

            article['detail'] = detail
            return article

    # 并发执行
    tasks = [scrape_detail(a) for a in articles]
    return await asyncio.gather(*tasks)
```

### 生命周期管理

```python
# 使用 async 上下文管理器
async with AdvancedSearchScraper(...) as scraper:
    results = await scraper.execute_multiple_expressions(exprs)
# 自动调用：await scraper.close()

# 手动生命周期管理
scraper = AdvancedSearchScraper(...)
await scraper.start()  # 初始化浏览器、页面池
results = await scraper.execute_multiple_expressions(exprs)
await scraper.close()  # 清理页面、浏览器
```

## CNKISearcher 详细说明

### 搜索流程

```python
async def search(self, query: str) -> Dict[str, Any]:
    # 1. 创建页面
    page = await self.context.new_page()

    # 2. 导航到首页
    await page.goto("https://www.cnki.net/")

    # 3. 查找搜索输入框
    search_input = await page.wait_for_selector("#searchInput")
    await search_input.fill(query)

    # 4. 点击搜索按钮
    await page.click(".search-btn")

    # 5. 等待结果
    await page.wait_for_selector("table.result-table-list")

    # 6. 解析第一个结果
    tree = html.fromstring(await page.content())
    result = self.parser.find_first_result(tree)

    # 7. 导航到详情页
    await page.goto(result['url'])

    # 8. 导出引用
    await page.click("a:has-text('导出参考文献')")
    citation_text = await page.text_content("#citationText")

    # 9. 解析和转换
    bibtex = self.converter.gbt7714_to_bibtex(citation_text)

    # 10. 返回结果
    return {
        'query': query,
        'title': result['title'],
        'url': result['url'],
        'gbt7714': citation_text,
        'bibtex': bibtex,
        'extracted_at': datetime.now().isoformat()
    }
```

## 配置

### 池大小指南

```python
# 快速网络，强大机器
pool_size = 10

# 平衡（推荐）
pool_size = 5

# 减少验证码
pool_size = 3

# 对于 CNKI：从 5 开始，根据成功率调整
```

### 每个表达式的文章数

```python
# 快速测试
articles_per_expression = 3

# 适量
articles_per_expression = 5  # 默认

# 大规模
articles_per_expression = 20

# 注意：文章越多 = 执行时间越长
# 公式：time = (num_articles / pool_size) * avg_scrape_time
# 示例：50 篇文章，pool_size=5，avg_scrape_time=3s
#       time = (50 / 5) * 3 = 30 秒
```

## 错误处理

### 搜索无结果

```python
result = await searcher.search("不存在的查询")
if result is None:
    logger.warning("未找到结果")
```

### 抓取期间出现验证码

```python
# 由 auth_manager 自动检测
# AdvancedSearchScraper 自动：
# 1. 检测验证码
# 2. 调用 auth_manager 解决
# 3. 等待完成
# 4. 重试抓取

# 手动干预模式：浏览器暂停，用户解决验证码
```

### 网络超时

```python
# PagePool 实现重试逻辑
# 失败的任务最多重试 max_retries 次

# 在 settings.json 中配置：
{
  "performance": {
    "max_retries": 3,
    "result_timeout": 20000
  }
}
```

### 部分失败

```python
# 部分文章失败，其他成功
results = await scraper.execute_expression("TI='人工智能'")

# 检查错误计数
print(f"已抓取：{results['scraped_count']}")
print(f"总共找到：{results['total_found']}")

# 单篇文章错误
for article in results['articles']:
    if 'error' in article:
        logger.error(f"抓取失败 {article['url']}：{article['error']}")
```

## 性能优化

### 批量大小调优

```python
# AdvancedSearchScraper 使用 PagePool 的批量处理
# 在 settings.json 中配置：
{
  "performance": {
    "batch_size": 10  # 一次处理 10 篇文章
  }
}

# 较小批量：内存较低，迭代次数较多
# 较大批量：内存较高，迭代次数较少
```

### 请求延迟

```python
# 请求间延迟（减少验证码）
page_pool = PagePool(context, pool_size=5, request_delay=1.0)

# 权衡：
# - 较高延迟：验证码较少，执行较慢
# - 较低延迟：验证码较多，执行较快
```

### 内存管理

```python
# 大规模抓取（100+ 篇文章）
# 定期重启浏览器

async def scrape_large_scale():
    async with AdvancedSearchScraper(...) as scraper:
        for i, expr in enumerate(expressions):
            result = await scraper.execute_expression(expr)

            # 每 50 篇文章重启浏览器
            if (i + 1) % 10 == 0:  # 10 个表达式 * 5 篇文章 = 50
                await scraper.restart_browser()
```

## 故障排除

### 成功率低

**症状**：许多文章抓取失败

**原因**：
- 池大小太高（触发验证码）
- 请求延迟太低
- 网络问题

**解决方案**：
```python
# 减少并发
pool_size = 3

# 增加延迟
request_delay = 1.0

# 添加重试逻辑
max_retries = 5
```

### 执行缓慢

**症状**：抓取时间过长

**原因**：
- 池大小太低
- 请求延迟太高
- 网络延迟

**解决方案**：
```python
# 增加并发
pool_size = 10

# 减少延迟
request_delay = 0.3

# 性能分析以找到瓶颈
```

### 浏览器崩溃

**症状**：浏览器进程意外退出

**原因**：
- 内存泄漏（许多页面，长时间运行）
- 并发上下文太多
- 系统资源限制

**解决方案**：
```python
# 减少池大小
pool_size = 3

# 定期重启
await scraper.restart_browser()

# 使用无头模式（更少内存）
headless = True
```

## 重要说明

### Async/Await
- 所有爬虫方法都是异步的
- 调用爬虫方法时始终使用 `await`
- 顶层执行使用 `asyncio.run()`

### 资源清理
- 完成后**必须**关闭爬虫
- 尽可能使用上下文管理器（`async with`）
- 手动清理：`await scraper.close()`

### 认证
- AdvancedSearchScraper 自动处理验证码
- CNKISearcher：需要手动处理
- 使用 `--no-headless` 查看验证码

### 并发抓取
- PagePool 自动管理并发
- 不要在爬虫中手动创建页面
- 遵守 pool_size 限制

### CNKI 特定注意事项
- 从 pool_size=5 开始
- 根据验证码频率调整
- 复杂查询使用专业搜索
- 遵守 robots.txt 和服务条款
