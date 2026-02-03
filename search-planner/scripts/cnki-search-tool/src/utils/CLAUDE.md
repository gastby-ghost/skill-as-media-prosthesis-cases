# 工具模块

## 概述

提供日志记录、配置和辅助函数等横切关注点的工具模块。

## 架构

```
logger.py (日志配置)
    ├── Structured logging (结构化日志)
    ├── File/console output (文件/控制台输出)
    └── Log levels (DEBUG, INFO, WARNING, ERROR)
```

## 模块说明

| 模块 | 职责 | 核心功能 |
|--------|----------------|--------------|
| **logger.py** | 日志设置 | 彩色控制台输出、文件日志、格式配置 |

## 日志配置

### 基本用法

```python
from src.utils.logger import get_logger

# 获取当前模块的 logger
logger = get_logger(__name__)

# 不同级别的日志
logger.debug("Detailed debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.exception("Exception with traceback")

# 带参数
logger.info("Scraping article: %s", title)
logger.error("Failed to scrape %s: %s", url, error)
```

### 日志级别

| 级别 | 用途 | 示例 |
|-------|-------|---------|
| **DEBUG** | 详细诊断信息 | "Created page 3/5", "Request delay: 0.5s" |
| **INFO** | 一般进度 | "Scraping article 10/50", "Found 127 results" |
| **WARNING** | 可恢复的问题 | "CAPTCHA detected, solving...", "Retry 1/3" |
| **ERROR** | 失败的操作 | "Failed to scrape article", "Network timeout" |
| **EXCEPTION** | 带有追踪的错误 | "Unexpected error during scraping" |

### 日志格式

```
2024-02-02 15:30:45 [INFO] src.scraper.cnki_searcher: Searching for: 人工智能
2024-02-02 15:30:47 [DEBUG] src.scraper.cnki_searcher: Found 127 results
2024-02-02 15:30:50 [INFO] src.scraper.cnki_searcher: Extracted citation successfully
```

### 配置

```python
# 在 logger.py 中
def get_logger(name: str) -> logging.Logger:
    """
    获取已配置的 logger

    Args:
        name: Logger 名称（通常是 __name__）

    Returns:
        已配置的 logger 实例
    """
```

**默认设置**：
- **格式**：`%(asctime)s [%(levelname)s] %(name)s: %(message)s`
- **日期格式**：`%Y-%m-%d %H:%M:%S`
- **控制台输出**：彩色（如果可用）
- **文件输出**：未启用（可以添加）

### 高级配置

```python
import logging

# 获取根 logger（影响所有模块）
root_logger = logging.getLogger()
root_logger.setLevel(logging.DEBUG)  # 显示所有级别

# 添加文件处理器
file_handler = logging.FileHandler('scraper.log')
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
))
root_logger.addHandler(file_handler)

# 抑制冗长的第三方日志
logging.getLogger('playwright').setLevel(logging.WARNING)
```

## 日志最佳实践

### 1. 使用适当的日志级别

```python
# 正确：在正确的场合使用正确的级别
logger.debug(f"Page pool size: {pool_size}")  # 诊断
logger.info(f"Scraping {len(urls)} articles")  # 进度
logger.warning(f"Retry {i}/{max_retries}")    # 非关键问题
logger.error(f"Failed to scrape: {url}")      # 失败

# 错误：使用错误的级别
logger.info("DEBUG: Page pool size: 5")  # 应该是 debug 级别
logger.debug("Error occurred")            # 应该是 error 级别
```

### 2. 延迟格式化

```python
# 正确：延迟格式化（仅在启用日志级别时才格式化）
logger.info("Scraping article: %s", title)

# 错误：总是格式化字符串
logger.info(f"Scraping article: {title}")  # 即使未启用 INFO 也会格式化
```

### 3. 上下文丰富的消息

```python
# 正确：包含上下文
logger.error("Failed to scrape article %s (URL: %s, attempt %d/%d): %s",
             title, url, attempt, max_attempts, error)

# 错误：模糊的消息
logger.error("Scraping failed")
```

### 4. 异常处理

```python
try:
    result = await risky_operation()
except Exception as e:
    # 正确：记录带有追踪的异常
    logger.exception("Failed to execute operation: %s", e)

    # 错误：仅记录错误消息
    logger.error(f"Failed: {e}")  # 无追踪
```

### 5. 结构化日志（未来）

```python
# 未来增强：JSON 结构化日志
logger.info("Scraping progress", extra={
    'total': 100,
    'completed': 50,
    'failed': 2,
    'success_rate': 0.96
})
```

## 常见模式

### 模式 1：进度跟踪

```python
logger.info("Starting batch scrape: %d articles", len(articles))

for i, article in enumerate(articles, 1):
    logger.info("Scraping article %d/%d: %s", i, len(articles), article['title'])
    # ...
    logger.debug("Extracted %d keywords", len(article.get('keywords', [])))

logger.info("Completed batch scrape: %d/%d successful", success, len(articles))
```

### 模式 2：重试逻辑

```python
for attempt in range(1, max_retries + 1):
    try:
        result = await operation()
        logger.info("Operation succeeded on attempt %d/%d", attempt, max_retries)
        break
    except Exception as e:
        if attempt < max_retries:
            logger.warning("Attempt %d/%d failed: %s, retrying...", attempt, max_retries, e)
            await asyncio.sleep(delay)
        else:
            logger.error("All %d attempts failed: %s", max_retries, e)
            raise
```

### 模式 3：性能日志

```python
import time

start_time = time.time()

# ... 操作 ...

duration = time.time() - start_time
logger.info("Operation completed in %.2f seconds", duration)

# 对于长时间操作，显示定期更新
for i, item in enumerate(items):
    if i % 10 == 0:  # 每 10 个项目
        elapsed = time.time() - start_time
        eta = elapsed / (i + 1) * (len(items) - i - 1)
        logger.info("Progress: %d/%d (%.1f%%), ETA: %.1fs",
                    i + 1, len(items), (i + 1) / len(items) * 100, eta)
```

### 模式 4：条件日志

```python
# 仅在开发中记录调试信息
if os.getenv('DEBUG'):
    logger.debug("Detailed debug info: %s", detailed_info)

# 替代方案：检查日志级别
if logger.isEnabledFor(logging.DEBUG):
    logger.debug("Expensive debug info: %s", expensive_function())
```

## 添加文件日志

### 选项 1：简单文件日志

```python
import logging

# 添加文件处理器
file_handler = logging.FileHandler('scraper.log', encoding='utf-8')
file_handler.setLevel(logging.DEBUG)

# 控制台处理器（仅错误）
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# 配置根 logger
logging.basicConfig(
    level=logging.DEBUG,
    handlers=[file_handler, console_handler],
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
```

### 选项 2：轮转文件处理器

```python
from logging.handlers import RotatingFileHandler

# 在 10 MB 时轮转，保留 5 个备份
file_handler = RotatingFileHandler(
    'scraper.log',
    maxBytes=10*1024*1024,  # 10 MB
    backupCount=5,
    encoding='utf-8'
)
```

### 选项 3：定时轮转

```python
from logging.handlers import TimedRotatingFileHandler

# 每天轮转，保留 30 天
file_handler = TimedRotatingFileHandler(
    'scraper.log',
    when='midnight',
    interval=1,
    backupCount=30,
    encoding='utf-8'
)
```

## 故障排除

### 无日志输出

**原因**：日志级别太高、未配置处理器

**解决方案**：
```python
# 检查日志级别
logger.setLevel(logging.DEBUG)

# 确保已配置处理器
logging.basicConfig(level=logging.DEBUG)
```

### 重复日志

**原因**：根 logger 上附加了多个处理器

**解决方案**：
```python
# 清除现有处理器
root_logger = logging.getLogger()
root_logger.handlers = []

# 添加新处理器
root_logger.addHandler(new_handler)
```

### 缺少追踪

**原因**：使用 `logger.error()` 而不是 `logger.exception()`

**解决方案**：
```python
# 在 except 块内
try:
    ...
except Exception:
    logger.exception("Error message")  # 包含追踪
```

## 重要提示

### 性能
- 日志是同步的（可能会降低异步代码速度）
- 使用延迟格式化：`logger.info("Message: %s", value)`
- 在生产环境中禁用调试日志：`logger.setLevel(logging.INFO)`

### 线程安全
- Python 的日志模块是线程安全的
- 可以在多线程环境中安全使用
- 对于异步，考虑 `alog` 库（未来增强）

### 日志文件
- 默认未启用（仅控制台）
- 添加文件处理器以持久化日志
- 记得轮转日志以避免磁盘空间问题

### 敏感数据
- **永远不要**记录密码、API 密钥、令牌
- 记录前清理用户输入
- 注意个人信息（GDPR、隐私）

### 第三方日志
- 抑制冗长的第三方日志：
  ```python
  logging.getLogger('playwright').setLevel(logging.WARNING)
  logging.getLogger('httpx').setLevel(logging.WARNING)
  ```
