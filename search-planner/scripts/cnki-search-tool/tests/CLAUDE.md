# 测试模块

## 概述

测试套件覆盖单元、集成和端到端场景。使用 pytest 框架，对外部依赖（Playwright 浏览器、网络请求）使用 mock。

## 架构

```
test_cli.py (CLI 命令测试)
test_cnki_searcher.py (简单搜索爬虫测试)
test_search_page_parser.py (解析器测试)
test_citation_converter.py (文献转换测试)
test_browser_manager.py (浏览器生命周期测试)
test_auth_handler.py (认证测试)
test_json_storage.py (存储测试)
test_integration.py (端到端工作流测试)
```

## 测试说明

| 测试文件 | 覆盖范围 | 关键场景 |
|-----------|----------|---------------|
| **test_cli.py** | CLI 命令 | search、adv、batch、export 命令 |
| **test_cnki_searcher.py** | 简单爬虫 | 标题搜索、文献提取 |
| **test_search_page_parser.py** | 解析器 | HTML 解析、XPath 查询 |
| **test_citation_converter.py** | 文献转换器 | GB/T 7714 到 BibTeX |
| **test_browser_manager.py** | 浏览器管理 | 生命周期、页面池 |
| **test_auth_handler.py** | 认证 | 验证码检测、破解 |
| **test_json_storage.py** | 存储 | 读/写、原子操作 |
| **test_integration.py** | E2E 工作流 | 完整爬取工作流 |

## 运行测试

### 运行所有测试

```bash
# 运行所有测试
cd cnki-search-tool
pytest tests/

# 运行并显示详细输出
pytest tests/ -v

# 运行并生成覆盖率报告
pytest tests/ --cov=src --cov-report=html
```

### 运行特定测试

```bash
# 运行特定测试文件
pytest tests/test_parser.py

# 运行特定测试函数
pytest tests/test_parser.py::test_parse_abstract

# 运行匹配模式的测试
pytest tests/ -k "auth"
```

### 按分类运行

```bash
# 仅运行单元测试（快速）
pytest tests/ -m "not integration"

# 仅运行集成测试（慢，需要浏览器）
pytest tests/ -m integration

# 运行所有测试
pytest tests/ -m "unit or integration"
```

## 测试模式

### 1. 单元测试（快速，无浏览器）

```python
# test_citation_converter.py
def test_gbt7714_to_bibtex():
    """测试文献转换"""
    converter = CitationConverter()

    gbt = "[1]张三.人工智能研究[J].计算机学报,2024,47(1):1-15."
    bibtex = converter.gbt7714_to_bibtex(gbt)

    assert '@article{' in bibtex
    assert 'author={Zhang, San}' in bibtex
    assert 'year={2024}' in bibtex
```

### 2. 解析器测试（Mock HTML）

```python
# test_search_page_parser.py
def test_find_first_result():
    """测试搜索结果解析"""
    parser = SearchPageParser()

    html = """
    <table class="result-table-list">
        <tr>
            <td>
                <a class="fz14" href="/article/123">论文标题</a>
                <span class="author">张三, 李四</span>
            </td>
        </tr>
    </table>
    """
    tree = html.fromstring(html)
    result = parser.find_first_result(tree)

    assert result['title'] == '论文标题'
    assert result['authors'] == ['张三', '李四']
```

### 3. Mock 浏览器测试

```python
# test_cnki_searcher.py
import pytest
from unittest.mock import AsyncMock, MagicMock

@pytest.mark.asyncio
async def test_search_success():
    """使用 mock 浏览器测试搜索"""
    # Mock 浏览器管理器
    mock_manager = MagicMock()
    mock_manager.start = AsyncMock()
    mock_manager.get_context.return_value = MagicMock()

    # Mock 页面
    mock_page = AsyncMock()
    mock_page.goto = AsyncMock()
    mock_page.wait_for_selector = AsyncMock()
    mock_page.content = AsyncMock(return_value="<html>...</html>")

    # 测试
    searcher = CNKISearcher(browser_manager=mock_manager)
    result = await searcher.search("测试查询")

    assert result is not None
    assert result['title'] == 'Expected Title'
    mock_page.goto.assert_called_once()
```

### 4. 集成测试（真实浏览器）

```python
# test_integration.py
@pytest.mark.integration
@pytest.mark.asyncio
async def test_end_to_end_search():
    """使用真实浏览器测试完整搜索工作流"""
    searcher = CNKISearcher(headless=True)

    try:
        result = await searcher.search("新质生产力")

        assert result is not None
        assert 'title' in result
        assert 'bibtex' in result
        assert '@article{' in result['bibtex']
    finally:
        await searcher.close()
```

## Fixtures

### 通用 Fixtures (conftest.py)

```python
import pytest
from playwright.async_api import async_playwright

@pytest.fixture
async def browser_context():
    """为测试提供浏览器上下文"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        yield context
        await context.close()
        await browser.close()

@pytest.fixture
def sample_html():
    """为解析器测试提供示例 HTML"""
    return """
    <html>
        <body>
            <table class="result-table-list">
                <tr>
                    <td>
                        <a class="fz14" href="/article/123">测试论文</a>
                    </td>
                </tr>
            </table>
        </body>
    </html>
    """

@pytest.fixture
def temp_json_file(tmp_path):
    """提供临时 JSON 文件"""
    file_path = tmp_path / "test.json"
    yield str(file_path)
    # 自动清理
```

### 使用 Fixtures

```python
def test_parser_with_fixture(sample_html):
    """使用 fixture 测试"""
    parser = SearchPageParser()
    tree = html.fromstring(sample_html)
    result = parser.find_first_result(tree)
    assert result is not None

@pytest.mark.asyncio
async def test_with_browser(browser_context):
    """使用浏览器 fixture 测试"""
    page = await browser_context.new_page()
    await page.goto("https://example.com")
    assert await page.title() != ""
```

## 测试分类

### 单元测试

**特点**：
- 快速（毫秒级）
- 无外部依赖
- 全部 mock
- 测试单个函数/类

**示例**：
- 文献转换逻辑
- 解析器 XPath 查询
- 存储读/写
- 配置加载

### 集成测试

**特点**：
- 较慢（秒级）
- 真实浏览器（Playwright）
- 真实网络请求
- 测试组件交互

**示例**：
- 完整搜索工作流
- 使用页面池的高级搜索
- 认证处理

### E2E 测试

**特点**：
- 最慢（分钟级）
- 真实环境
- 完整用户工作流
- 无 mock

**示例**：
- CLI 命令执行
- 多表达式搜索
- 批量处理

## 标记 (Markers)

### 定义标记

```python
# pytest.ini
[pytest]
markers =
    unit: 单元测试（快速，无浏览器）
    integration: 集成测试（需要浏览器）
    slow: 慢速测试（网络、真实爬取）
    auth: 需要验证码处理的测试
```

### 使用标记

```python
@pytest.mark.unit
def test_fast_unit_test():
    pass

@pytest.mark.integration
@pytest.mark.asyncio
async def test_browser_integration():
    pass

@pytest.mark.slow
@pytest.mark.auth
def test_captcha_handling():
    pass
```

### 运行带标记的测试

```bash
# 仅运行单元测试
pytest tests/ -m unit

# 仅运行集成测试
pytest tests/ -m integration

# 跳过慢速测试
pytest tests/ -m "not slow"
```

## 覆盖率目标

### 目标：80% 覆盖率

```bash
# 检查覆盖率
pytest tests/ --cov=src --cov-report=term-missing

# 生成 HTML 报告
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html
```

### 各模块覆盖率

| 模块 | 目标 | 当前 |
|--------|--------|---------|
| **parser/** | 90% | - |
| **storage/** | 90% | - |
| **auth/** | 80% | - |
| **browser/** | 70% | - |
| **scraper/** | 75% | - |
| **cli/** | 70% | - |

## Mock 策略

### Mock Playwright 浏览器

```python
from unittest.mock import AsyncMock, MagicMock

def test_with_mocked_browser():
    # Mock 浏览器
    mock_browser = MagicMock()
    mock_context = MagicMock()
    mock_page = AsyncMock()

    mock_browser.new_context.return_value = mock_context
    mock_context.new_page.return_value = mock_page

    # 在测试中使用
    searcher = CNKISearcher(browser_manager=mock_browser)
```

### Mock 网络请求

```python
import pytest
from aioresponses import aioresponses

@pytest.mark.asyncio
async def test_with_mocked_http():
    with aioresponses() as m:
        # Mock HTTP 响应
        m.get('https://www.cnki.net', status=200, body='<html>...</html>')

        # 测试发起 HTTP 请求的代码
        result = await fetch_page('https://www.cnki.net')
        assert result == '<html>...</html>'
```

### Mock 文件系统

```python
import pytest
from pathlib import Path

def test_with_mocked_file(tmp_path):
    # tmp_path 是 pytest fixture（自动清理）

    # 创建测试文件
    test_file = tmp_path / "test.json"
    test_file.write_text('{"key": "value"}')

    # 测试读取文件的代码
    storage = JSONStorage(str(test_file))
    data = storage.load()
    assert data == {"key": "value"}
```

## 测试数据管理

### 测试数据目录

```
tests/
├── fixtures/
│   ├── html/
│   │   ├── search_results.html
│   │   ├── article_detail.html
│   │   └── advanced_search.html
│   ├── citations.json
│   └── results.yaml
└── ...
```

### 加载测试数据

```python
import pytest
from pathlib import Path

@pytest.fixture
def search_results_html():
    """加载测试 HTML"""
    path = Path(__file__).parent / "fixtures" / "html" / "search_results.html"
    return path.read_text(encoding='utf-8')

def test_with_real_html(search_results_html):
    parser = SearchPageParser()
    tree = html.fromstring(search_results_html)
    results = parser.parse_results_page(tree)
    assert len(results) > 0
```

## 最佳实践

### 1. 测试隔离

```python
# 好：每个测试独立
def test_feature_a():
    setup = create_test_setup()
    result = perform_action(setup)
    assert result == expected

def test_feature_b():
    setup = create_test_setup()  # 新的 setup
    result = perform_other_action(setup)
    assert result == other_expected

# 坏：测试依赖执行顺序
test_setup = None

def test_feature_a():
    global test_setup
    test_setup = create_setup()

def test_feature_b():
    # 依赖 test_feature_a 先运行
    result = perform_action(test_setup)
```

### 2. 描述性命名

```python
# 好：清楚测试内容
def test_convert_gbt7714_with_chinese_authors_to_bibtex():
    pass

# 坏：模糊不清
def test_conversion():
    pass
```

### 3. 每个测试一个断言

```python
# 好：每个断言独立测试
def test_bibtex_contains_article_type():
    bibtex = converter.convert(...)
    assert '@article{' in bibtex

def test_bibtex_contains_year():
    bibtex = converter.convert(...)
    assert 'year={2024}' in bibtex

# 可接受：多个相关断言
def test_bibtex_structure():
    bibtex = converter.convert(...)
    assert '@article{' in bibtex
    assert 'title=' in bibtex
    assert 'author=' in bibtex
    assert 'year=' in bibtex
```

### 4. 设置/清理

```python
# 好：使用 fixtures 进行设置/清理
@pytest.fixture
async def scraper():
    searcher = CNKISearcher(headless=True)
    yield searcher
    await searcher.close()

@pytest.mark.asyncio
async def test_search(scraper):
    result = await scraper.search("测试")
    assert result is not None
    # 自动清理

# 坏：手动设置/清理
@pytest.mark.asyncio
async def test_search():
    searcher = CNKISearcher(headless=True)
    try:
        result = await searcher.search("测试")
        assert result is not None
    finally:
        await searcher.close()
```

## CI/CD 集成

### GitHub Actions 示例

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.10'
      - name: 安装依赖
        run: |
          pip install -r requirements.txt
          playwright install
      - name: 运行测试
        run: pytest tests/ --cov=src --cov-report=xml
      - name: 上传覆盖率
        uses: codecov/codecov-action@v2
```

## 重要提示

### 测试速度
- 单元测试：< 1 秒总计
- 集成测试：< 30 秒总计
- 开发期间频繁运行单元测试
- 提交前运行集成测试

### 测试可靠性
- 测试应该是确定性的（每次运行结果相同）
- 避免依赖外部状态（网络、文件）
- 对外部依赖使用 mock
- 清理资源（关闭浏览器、删除临时文件）

### 不稳定测试
- 如果测试间歇性失败，它是不稳定的
- 常见原因：竞态条件、时序问题、网络
- 修复或标记为 `@pytest.mark.flaky`

### 测试维护
- 保持测试与代码变更同步更新
- 删除过时的测试
- 像生产代码一样重构测试代码
- 使用 fixtures 减少重复
