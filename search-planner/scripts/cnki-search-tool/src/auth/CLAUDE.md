# 认证模块

## 概述

用于 CNKI 验证挑战的综合认证和反爬虫处理系统。支持滑块验证码检测、基于 OCR 的解决、拖动模拟和手动干预回退。

## 架构

```
auth_manager_facade.py (Facade - 公共 API)
    │
    ├── auth_manager_core.py (核心实现)
    │   ├── auth_detection_strategy.py (检测逻辑)
    │   ├── auth_anticrawl_handler.py (反爬虫处理)
    │   └── auth_statistics.py (统计跟踪)
    │
    ├── auth_detection.py (基于 URL/模式检测)
    ├── auth_drag.py (滑块拖动模拟)
    ├── auth_ocr.py (基于 ddddocr 的验证码解决)
    ├── slider_auth_api.py (外部 API 集成)
    │
    ├── verification_result.py (结果数据结构)
    ├── auth_config.py (配置场景)
    └── timeout_config.py (超时常量)
```

## 模块描述

| 模块 | 职责 | 关键特性 |
|--------|----------------|--------------|
| **auth_manager_facade.py** | 公共 API facade | 重新导出所有接口，向后兼容 |
| **auth_manager_core.py** | 核心管理器类 | 编排、状态管理、重试逻辑 |
| **auth_detection_strategy.py** | 检测策略 | 多维检测（URL、标题、内容、CSS） |
| **auth_anticrawl_handler.py** | 反爬虫处理 | 等待策略、用户提示、自动恢复 |
| **auth_statistics.py** | 统计跟踪 | 验证码频率、成功率、检测计数 |
| **auth_detection.py** | 基于模式检测 | URL 模式、关键字匹配、CSS 类检测 |
| **auth_drag.py** | 滑块模拟 | 轨迹计算、类似人类的移动 |
| **auth_ocr.py** | 验证码 OCR | ddddocr 集成、背景减法 |
| **slider_auth_api.py** | 外部 API | 可选的第三方验证码解决 |
| **verification_result.py** | 结果结构 | 成功/失败、持续时间、元数据 |
| **auth_config.py** | 场景 | default、aggressive、minimal、manual、auto_only |
| **timeout_config.py** | 超时 | 页面加载、元素等待、重试延迟 |

## 常见使用模式

### 1. 使用 Facade（推荐）

```python
from src.auth.auth_manager_facade import (
    UnifiedAuthManager,
    create_auth_manager,
    handle_verification_unified
)

# 选项 1：使用工厂函数
auth_manager = create_auth_manager(scenario='aggressive')

# 选项 2：使用全局实例
from src.auth.auth_manager_facade import get_global_auth_manager
auth_manager = get_global_auth_manager()
```

### 2. 在爬虫中处理验证

```python
from src.auth.auth_detection import detect_auth_required
from src.auth.auth_manager_facade import handle_verification_unified

# 检查是否需要验证
if detect_auth_required(page):
    result = await handle_verification_unified(page)

    if result.success:
        logger.info(f"验证通过，耗时 {result.duration}s")
    else:
        logger.error(f"验证失败：{result.error_message}")
```

### 3. 自定义配置场景

```python
# 在 auth_config.py 中定义的场景
# - default: 平衡的自动/手动处理
# - aggressive: 更主动的检测和自动解决
# - minimal: 仅处理明显的验证码
# - manual: 始终提示用户
# - auto_only: 从不提示，如果自动解决失败则失败

auth_manager = create_auth_manager(
    scenario='aggressive',
    auto_solve=True,
    manual_wait_seconds=1800
)
```

### 4. 检测策略

```python
from src.auth.auth_detection_strategy import (
    AuthDetectionStrategy,
    URLDetectionStrategy,
    TitleDetectionStrategy,
    ContentDetectionStrategy,
    CSSDetectionStrategy
)

# 使用特定策略
strategy = AuthDetectionStrategy()
is_blocked = await strategy.detect(page)

# 组合多个策略
strategies = [
    URLDetectionStrategy(),
    TitleDetectionStrategy(),
    CSSDetectionStrategy()
]
any_blocked = any([await s.detect(page) for s in strategies])
```

## 关键设计模式

### 1. Facade 模式
- **auth_manager_facade.py** 提供简单接口
- 隐藏多个子模块的复杂性
- 在重构期间保持向后兼容性

### 2. Strategy 模式
- **auth_detection_strategy.py**：可插拔检测策略
- 易于添加新的检测方法
- 可组合策略用于多维检测

### 3. Factory 模式
- **auth_manager_factory.py**：集中实例创建
- 全局单例管理
- 基于场景的配置

### 4. Result Object 模式
- **verification_result.py**：不可变结果 dataclass
- 清晰的成功/失败语义
- 丰富的元数据（持续时间、方法、统计）

## 配置

### 场景（auth_config.py）

```python
SCENARIOS = {
    'default': {
        'auto_solve': True,
        'manual_wait': 1800,
        'detection_threshold': 'medium'
    },
    'aggressive': {
        'auto_solve': True,
        'manual_wait': 1800,
        'detection_threshold': 'low'  # 更敏感
    },
    'minimal': {
        'auto_solve': True,
        'manual_wait': 600,
        'detection_threshold': 'high'  # 不太敏感
    }
}
```

### 超时（timeout_config.py）

```python
TIMEOUTS = {
    'page_load': 30000,      # 30s
    'element_wait': 10000,   # 10s
    'slider_wait': 5000,     # 5s
    'ocr_retry': 3000        # 3s
}
```

## 反爬虫检测

### 检测方法

1. **URL 模式匹配**
   - `/verify/`、`/verifyconf/`、`/wapverify/`
   - `index=vrverify`

2. **标题关键字匹配**
   - "验证"、"安全验证"、"人机识别"
   - "请完成以下验证"、"请滑动滑块"

3. **内容检测**
   - 文本内容分析
   - 中文验证短语

4. **CSS 类检测**
   - `verifybox-top`（CNKI 特定）
   - `slide-verify`、`geetest`

### 特殊 CNKI 行为

CNKI 使用自定义验证类：
- `.verifybox-top` - 主验证容器
- `.slide-verify-box` - 滑块验证码
- `.nc_wrapper` - 网易验证码集成

## 统计跟踪

```python
from src.auth.auth_statistics import AuthStatistics

stats = auth_manager.get_statistics()
print(f"总检测次数：{stats.total_detections}")
print(f"成功率：{stats.success_rate:.2%}")
print(f"验证码计数：{stats.captcha_count}")
```

## 重要提示

### 添加新检测方法时
1. 在 **auth_detection_strategy.py** 中创建新策略类
2. 实现 `detect(page) -> bool` 方法
3. 添加到 **auth_manager_core.py** 中的默认策略列表

### 添加新验证码类型时
1. 在 **auth_detection.py** 中实现检测逻辑
2. 在 **auth_ocr.py** 或 **auth_drag.py** 中添加解决逻辑
3. 如果需要新元数据，更新 **verification_result.py**

### 性能考虑
- 检测操作应该快速（<100ms）
- OCR 操作昂贵（~500ms-2s）
- 拖动模拟中等（~200-500ms）
- 手动干预可变（30s-30min）

### 安全注意事项
- 永远不要硬编码验证码解决 API 密钥
- 对外部服务使用环境变量
- 为外部 API 实施速率限制
- 记录所有验证尝试以供审计
