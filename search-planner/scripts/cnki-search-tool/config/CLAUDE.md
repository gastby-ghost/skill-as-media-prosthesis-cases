# 配置模块

## 概述

集中配置管理，用于浏览器设置、认证场景、性能调优和 PDF 处理参数。

## 配置文件

**文件**：`config/settings.json`

**格式**：JSON

**加载**：由 CLI 命令和爬虫自动加载

## 配置结构

```json
{
  "browser": {
    "headless": true,
    "pool_size": 5,
    "request_delay": 0.5,
    "viewport": {
      "width": 1920,
      "height": 1080
    },
    "user_agent": "Mozilla/5.0 ..."
  },
  "auth": {
    "scenario": "aggressive",
    "auto_solve": true,
    "manual_wait_seconds": 1800
  },
  "pdf_processing": {
    "filename_pattern": "**/*.pdf",
    "title_extraction": "underscore_split"
  },
  "performance": {
    "batch_size": 10,
    "max_retries": 3,
    "search_timeout": 30000,
    "result_timeout": 20000,
    "citation_timeout": 10000
  }
}
```

## 配置章节

### 1. 浏览器配置

控制 Playwright 浏览器行为和并发设置。

```json
{
  "browser": {
    "headless": true,              // 在无头模式下运行浏览器（无 GUI）
    "pool_size": 5,                // 并发页面数（推荐 3-10）
    "request_delay": 0.5,          // 请求之间的延迟（秒）（0.3-2.0）
    "viewport": {
      "width": 1920,               // 浏览器视口宽度（桌面站点）
      "height": 1080               // 浏览器视口高度
    },
    "user_agent": "Mozilla/5.0 ..." // 浏览器用户代理字符串
  }
}
```

#### 指导原则

**headless**：
- `true`：更快，内存更少，无 GUI（生产环境）
- `false`：更慢，可见浏览器（调试、验证码处理）

**pool_size**：
- `3`：保守（不稳定网络、速率限制）
- `5`：平衡（推荐大多数用户）
- `10`：激进（快速网络、强大机器）
- 更高的值会触发更多验证码

**request_delay**：
- `0.3`：快速（更多验证码）
- `0.5`：平衡（默认）
- `1.0-2.0`：保守（更少验证码）

**viewport**：
- 使用桌面分辨率（1920x1080）获取完整站点
- CNKI 移动站点有不同的布局

**user_agent**：
- 使用真实浏览器字符串以避免检测
- 浏览器更新时定期更新

### 2. 认证配置

控制验证码检测和处理行为。

```json
{
  "auth": {
    "scenario": "aggressive",       // 检测策略
    "auto_solve": true,             // 自动解决验证码
    "manual_wait_seconds": 1800     // 手动干预超时（30 分钟）
  }
}
```

#### 场景

**default**：平衡检测和处理
- 中等敏感度
- 启用自动解决
- 3 次失败后手动回退

**aggressive**：主动检测（推荐）
- 低检测阈值
- 快速检测验证码
- 更多自动解决尝试

**minimal**：仅明显验证码
- 高检测阈值
- 仅处理清晰的验证页面
- 更少中断，可能遗漏一些验证码

**manual**：始终提示用户
- 无自动解决
- 用户处理所有验证
- 用于调试或复杂验证码

**auto_only**：从不提示
- 仅自动解决
- 自动解决失败则失败
- 用于自动化工作流

#### manual_wait_seconds

等待用户完成手动验证的时间：
- `600`：10 分钟（快速会话）
- `1800`：30 分钟（默认，舒适）
- `3600`：60 分钟（复杂验证码）

### 3. PDF 处理配置

控制批量 PDF 处理行为。

```json
{
  "pdf_processing": {
    "filename_pattern": "**/*.pdf",  // PDF 文件的 Glob 模式
    "title_extraction": "underscore_split"  // 如何从文件名提取标题
  }
}
```

#### filename_pattern

查找 PDF 的 Glob 模式：
- `**/*.pdf`：递归（所有子目录）
- `*.pdf`：仅当前目录
- `papers/**/*.pdf`：特定子目录

#### title_extraction

从 PDF 文件名提取标题的策略：

**underscore_split**（默认）：
```
research_paper_on_ai.pdf -> Research paper on ai
machine_learning_2024.pdf -> Machine learning 2024
```

**full_filename**：
```
research_paper_on_ai.pdf -> research_paper_on_ai.pdf
```

**first_author**（未来增强）：
```
zhang_2024_ai_research.pdf -> Zhang et al. (2024) AI Research
```

### 4. 性能配置

控制超时、重试和批量大小。

```json
{
  "performance": {
    "batch_size": 10,              // 每批文章数（5-20）
    "max_retries": 3,              // 重试失败操作（1-5）
    "search_timeout": 30000,       // 搜索页面加载超时（毫秒）
    "result_timeout": 20000,       // 结果解析超时（毫秒）
    "citation_timeout": 10000      // 文献提取超时（毫秒）
  }
}
```

#### 指导原则

**batch_size**：
- `5`：保守（更低内存）
- `10`：平衡（默认）
- `20`：激进（更高内存，更快）

**max_retries**：
- `1`：快速失败（不稳定网络）
- `3`：平衡（默认）
- `5`：持久（可靠网络，重要数据）

**timeouts**（毫秒）：
- `search_timeout`：等待搜索页面加载的时间
- `result_timeout`：等待结果表的时间
- `citation_timeout`：等待文献导出的时间

**超时调优**：
- 在慢速网络上增加：`30000` → `60000`
- 减少以更快检测失败：`20000` → `10000`

## 加载配置

### 编程方式加载

```python
import json
from pathlib import Path

# 加载配置
config_path = Path("config/settings.json")
with open(config_path, 'r', encoding='utf-8') as f:
    config = json.load(f)

# 访问值
pool_size = config['browser']['pool_size']
headless = config['browser']['headless']

# 在爬虫中使用
scraper = AdvancedSearchScraper(
    headless=headless,
    pool_size=pool_size
)
```

### 环境变量覆盖

```python
import os
import json

# 加载配置
with open("config/settings.json") as f:
    config = json.load(f)

# 用环境变量覆盖
if 'CNKI_POOL_SIZE' in os.environ:
    config['browser']['pool_size'] = int(os.environ['CNKI_POOL_SIZE'])

if 'CNKI_HEADLESS' in os.environ:
    config['browser']['headless'] = os.environ['CNKI_HEADLESS'].lower() == 'true'
```

### 命令行覆盖

```python
@click.option('--pool-size', '-p', default=None, type=int)
def cli(pool_size):
    # 加载配置
    config = load_config()

    # 如果指定则覆盖
    if pool_size is not None:
        config['browser']['pool_size'] = pool_size

    # 使用配置
    scraper = AdvancedSearchScraper(pool_size=config['browser']['pool_size'])
```

## 配置配置文件

### 开发配置文件

```json
{
  "browser": {
    "headless": false,
    "pool_size": 3,
    "request_delay": 1.0
  },
  "auth": {
    "scenario": "manual",
    "auto_solve": false
  },
  "performance": {
    "batch_size": 5,
    "max_retries": 1
  }
}
```

**用于**：调试、测试、开发

### 生产配置文件

```json
{
  "browser": {
    "headless": true,
    "pool_size": 7,
    "request_delay": 0.5
  },
  "auth": {
    "scenario": "aggressive",
    "auto_solve": true
  },
  "performance": {
    "batch_size": 15,
    "max_retries": 3
  }
}
```

**用于**：自动化工作流、批量处理

### 保守配置文件

```json
{
  "browser": {
    "headless": true,
    "pool_size": 3,
    "request_delay": 2.0
  },
  "auth": {
    "scenario": "minimal",
    "auto_solve": true
  },
  "performance": {
    "batch_size": 5,
    "max_retries": 5
  }
}
```

**用于**：不稳定网络、避免验证码

## 验证

### Schema 验证（未来增强）

```python
from pydantic import BaseModel, Field

class BrowserConfig(BaseModel):
    headless: bool = True
    pool_size: int = Field(ge=1, le=20, default=5)
    request_delay: float = Field(ge=0.1, le=10.0, default=0.5)

class Config(BaseModel):
    browser: BrowserConfig
    auth: AuthConfig
    performance: PerformanceConfig

# 验证配置
config = Config(**raw_config)
```

### 手动验证

```python
def validate_config(config: dict) -> List[str]:
    """验证配置，返回错误列表"""
    errors = []

    # 验证 pool_size
    pool_size = config['browser']['pool_size']
    if not (1 <= pool_size <= 20):
        errors.append(f"Invalid pool_size: {pool_size} (must be 1-20)")

    # 验证超时
    for key in ['search_timeout', 'result_timeout', 'citation_timeout']:
        timeout = config['performance'][key]
        if timeout < 1000 or timeout > 120000:
            errors.append(f"Invalid {key}: {timeout} (must be 1000-120000 ms)")

    return errors
```

## 常见修改

### 减少验证码频率

```json
{
  "browser": {
    "pool_size": 3,        // 减少并发
    "request_delay": 1.5   // 增加延迟
  },
  "auth": {
    "scenario": "minimal"  // 不那么激进的检测
  }
}
```

### 提高速度

```json
{
  "browser": {
    "pool_size": 10,       // 增加并发
    "request_delay": 0.3   // 减少延迟
  },
  "performance": {
    "batch_size": 20       // 更大批量
  }
}
```

### 调试

```json
{
  "browser": {
    "headless": false      // 显示浏览器
  },
  "auth": {
    "scenario": "manual",  // 手动干预
    "manual_wait_seconds": 3600  // 更多时间
  }
}
```

## 重要提示

### 文件编码
- 使用 **UTF-8** 编码
- JSON 自动处理 UTF-8
- JSON 中不允许注释（使用 JSON5 或单独文档）

### 向后兼容性
- 使用默认值添加新字段
- 不删除现有字段
- 在版本历史中记录破坏性更改

### 安全性
- 不提交敏感数据（API 密钥、密码）
- 使用环境变量存储密钥
- 考虑对生产配置进行加密

### 验证
- 在启动时验证配置
- 提供清晰的错误消息
- 使用合理的默认值

### 配置文件管理
- 存储多个配置文件：`settings.dev.json`、`settings.prod.json`
- 使用符号链接：`settings.json` → `settings.dev.json`
- 或通过环境变量选择：`CONFIG_PROFILE=dev`
