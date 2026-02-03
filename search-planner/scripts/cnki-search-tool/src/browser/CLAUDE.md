# 浏览器模块

## 概述

使用 Playwright 实现的浏览器生命周期和页面管理系统。实现了高效的连接池和并发页面处理，用于高性能爬虫。

## 架构

```
browser_manager.py（单例 - 浏览器生命周期）
    │
    ├── page_pool.py（并发页面管理）
    │   ├── 页面分配
    │   ├── 信号量控制
    │   └── 批处理
    │
    ├── auth_handler.py（认证集成）
    └── browser_utils.py（辅助工具）
```

## 模块说明

| 模块 | 职责 | 核心功能 |
|--------|----------------|--------------|
| **browser_manager.py** | 浏览器生命周期管理 | 单例模式、上下文复用、启动/关闭 |
| **page_pool.py** | 并发页面管理 | 页面池、信号量控制、批处理 |
| **auth_handler.py** | 认证集成 | 浏览器事件的认证模块包装器 |
| **browser_utils.py** | 工具函数 | 等待辅助、元素检测、重试逻辑 |

## 常见使用模式

### 1. 使用 BrowserManager（单例）

```python
from src.browser.browser_manager import BrowserManager

# 创建实例（每个 headless 设置一个单例）
manager = BrowserManager(headless=True)

# 启动浏览器
await manager.start()
context = manager.get_context()
page = await context.new_page()

# 始终清理资源
await manager.stop()
```

### 2. 使用 PagePool 实现并发

```python
from src.browser.page_pool import PagePool

# 创建包含 5 个并发页面的池
pool = PagePool(context, pool_size=5, request_delay=0.5)
await pool.initialize()

# 并发执行函数
async def scrape_article(url):
    async with pool.acquire() as page:
        await page.goto(url)
        return await page.content()

# 批处理
urls = ["url1", "url2", "url3", ...]
results = await pool.execute_batch(scrape_article, urls)

# 清理
await pool.cleanup()
```

### 3. 上下文管理器模式

```python
# PagePool 支持异步上下文管理器
async with PagePool(context, pool_size=5) as pool:
    results = await pool.execute_batch(scrape_func, items)
    # 退出时自动清理
```

### 4. 集成认证

```python
from src.browser.auth_handler import setup_auth_handlers

# 自动检测和处理验证
await setup_auth_handlers(page)
```

## PagePool 详细说明

### 核心概念

**单一上下文，多页面**：
- 一个 `BrowserContext`（共享 cookies、存储）
- 多个 `Page` 实例（并发请求）
- 信号量限制并发数（pool_size）
- 队列管理页面分配

### 池生命周期

```
1. 初始化（创建 N 个页面）
   └── 页面添加到队列

2. 获取（从队列获取页面）
   ├── 池耗尽时信号量阻塞
   └── 返回页面或创建新页面

3. 释放（返回页面到队列）
   └── 页面可用于下一个任务

4. 清理（关闭所有页面）
   └── 排空队列，关闭页面
```

### 批处理

```python
# PagePool.execute_batch() 处理：
# 1. 将项目拆分为批次
# 2. 控制并发
# 3. 错误隔离（单个失败 != 批次失败）
# 4. 进度跟踪

async def process_item(item):
    async with pool.acquire() as page:
        return await scrape(page, item)

# 使用 pool_size=5 处理 100 个项目
results = await pool.execute_batch(process_item, items)
```

## 配置

### 池大小指南

```python
# 快速网络，强大机器
pool_size = 10

# 平衡（推荐）
pool_size = 5

# 慢速网络，担心速率限制
pool_size = 3

# CNKI 特定：从 5 开始，根据验证码频率调整
```

### 请求延迟

```python
# 请求之间的延迟（秒）
request_delay = 0.5  # 500毫秒（默认）

# 减少验证码
request_delay = 1.0

# 更快但风险更高
request_delay = 0.3
```

## BrowserManager 实现

### 单例模式

```python
class BrowserManager:
    _instances = {}  # headless -> BrowserManager

    def __new__(cls, headless=True):
        key = (headless)
        if key not in cls._instances:
            cls._instances[key] = super().__new__(cls)
        return cls._instances[key]
```

**为什么使用单例？**
- Playwright 浏览器启动成本高（约 1-3 秒）
- 多个上下文共享同一浏览器实例
- 减少资源使用
- 防止端口冲突

### 上下文管理

```python
async def start(self):
    """创建浏览器和上下文"""
    if not self._browser:
        self._browser = await playwright.chromium.launch(
            headless=self.headless
        )
        self._context = await self._browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="..."
        )

async def stop(self):
    """关闭浏览器并清理"""
    if self._context:
        await self._context.close()
    if self._browser:
        await self._browser.close()
```

## 浏览器工具

### 等待辅助

```python
from src.browser.browser_utils import wait_for_selector, wait_for_navigation

# 等待元素出现，带超时
element = await wait_for_selector(
    page,
    "input.search-input",
    timeout=10000
)

# 等待导航
await wait_for_navigation(page, lambda: page.click("button.submit"))
```

### 重试逻辑

```python
from src.browser.browser_utils import retry_async

@retry_async(max_attempts=3, delay=1.0)
async def fragile_operation(page):
    # 可能因网络问题失败
    await page.goto("https://...")
    return await page.content()
```

### 元素检测

```python
from src.browser.browser_utils import element_exists, is_visible

if await element_exists(page, ".captcha-box"):
    logger.warning("检测到验证码")

if await is_visible(page, "button.submit"):
    await page.click("button.submit")
```

## 性能优化

### 内存管理

```python
# 长时间运行任务：定期清理
async def scrape_many():
    pool = PagePool(context, pool_size=5)
    await pool.initialize()

    for i, batch in enumerate(batches):
        results = await pool.execute_batch(process, batch)

        # 每 100 个项目，关闭并重新创建页面
        if i % 20 == 0:
            await pool.cleanup()
            await pool.initialize()

    await pool.cleanup()
```

### 连接复用

```python
# 在多个操作之间保持上下文活动
manager = BrowserManager(headless=True)
await manager.start()
context = manager.get_context()

# 多个爬虫共享上下文
scraper1 = MyScraper(context)
scraper2 = MyScraper(context)

# 最后一次性清理
await manager.stop()
```

## 故障排除

### 高内存使用

**原因**：页面过多、未关闭页面、内存泄漏

**解决方案**：
```python
# 减少池大小
pool_size = 3

# 显式清理
await pool.cleanup()

# 定期重新创建上下文
await manager.stop()
await manager.start()
```

### 页面创建缓慢

**原因**：并发上下文过多、浏览器开销

**解决方案**：
```python
# 使用 PagePool 而不是创建页面
# 错误：for url in urls: page = await context.new_page()
# 正确：pool = PagePool(context, pool_size=5)
```

### 上下文已关闭

**原因**：在 `manager.stop()` 后使用上下文

**解决方案**：
```python
# 检查上下文状态
if not manager._context:
    await manager.start()
```

## 重要提示

### 线程安全
- Playwright 是异步的，不是线程安全的
- 使用 `asyncio` 实现并发，而非 `threading`
- PagePool 是异步安全的（信号量保护）

### 资源清理
- **始终**调用 `await pool.cleanup()`
- **始终**调用 `await manager.stop()`
- 尽可能使用上下文管理器

### CNKI 特定
- 设置 `viewport: 1920x1080`（桌面站点）
- 使用真实浏览器 `user_agent`
- 尊重 `request_delay` 以避免验证码

### 浏览器上下文 vs 页面
- **上下文**：共享 cookies、存储、缓存
- **页面**：隔离的导航、DOM
- 一个浏览器 → 多个上下文 → 多个页面
