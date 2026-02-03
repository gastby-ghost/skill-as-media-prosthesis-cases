# 解析器模块

## 概述

使用 lxml（XPath）和正则表达式的 HTML 和内容解析系统。从 CNKI 页面提取结构化数据，包括搜索结果、文章详情和引用。

## 架构

```
search_page_parser.py (搜索结果解析)
    │
    ├── advanced_search_parser.py (高级搜索结果)
    │
    ├── article_detail_parser.py (文章元数据提取)
    │   └── 提取内容：摘要、关键词、作者、机构、基金
    │
    └── citation_converter.py (GB/T 7714-2015 到 BibTeX)
```

## 模块说明

| 模块 | 职责 | 核心功能 |
|--------|----------------|--------------|
| **search_page_parser.py** | 解析搜索结果列表 | 从结果表中提取标题、URL、元数据 |
| **advanced_search_parser.py** | 解析高级搜索结果 | 处理专业搜索输出、分页 |
| **article_detail_parser.py** | 解析文章详情页 | 提取完整元数据（摘要、作者、基金等） |
| **citation_converter.py** | 引用格式转换 | GB/T 7714-2015 → BibTeX 转换 |

## 常用使用模式

### 1. SearchPageParser（简单搜索结果）

```python
from src.parser.search_page_parser import SearchPageParser
from lxml import html

parser = SearchPageParser()
tree = html.fromstring(page_content)

# 查找第一个结果
result = parser.find_first_result(tree)
print(result['title'])      # 文章标题
print(result['url'])        # 文章 URL
print(result['journal'])    # 期刊名称
```

**提取字段**：
- `title`：文章标题
- `url`：详情页 URL
- `authors`：作者姓名列表
- `journal`：期刊名称
- `year`：发表年份
- `issue`：期号信息

### 2. AdvancedSearchParser（专业搜索结果）

```python
from src.parser.advanced_search_parser import AdvancedSearchParser

parser = AdvancedSearchParser()
tree = html.fromstring(page_content)

# 解析页面上的所有结果
results = parser.parse_results_page(tree)
print(f"找到 {len(results)} 篇文章")

# 获取分页信息
total_count = parser.parse_total_count(tree)
print(f"总结果数：{total_count}")
```

**提取字段**（每篇文章）：
- `title`：标题
- `url`：详情 URL
- `year`：年份
- `authors`：作者列表
- `journal`：期刊
- `source`：来源信息

### 3. ArticleDetailParser（完整元数据）

```python
from src.parser.article_detail_parser import ArticleDetailParser

parser = ArticleDetailParser()
tree = html.fromstring(page.content())

# 提取所有详情
detail = parser.parse_article_detail(tree, page.url)

print(detail['abstract'])      # 摘要文本
print(detail['keywords'])       # 关键词列表
print(detail['authors_detail']) # 详细作者信息
print(detail['institutions'])   # 机构列表
print(detail['funds'])          # 基金信息
```

**提取结构**：
```python
{
    'abstract': '...',
    'keywords': ['关键词1', '关键词2'],
    'authors_detail': [
        {'name': '张三', 'institution': '北京大学'},
        {'name': '李四', 'institution': '清华大学'}
    ],
    'institutions': [
        {'name': '北京大学', 'department': '计算机学院'},
        {'name': '清华大学', 'department': '自动化系'}
    ],
    'funds': [
        {'project_number': '62073001', 'project_title': '...', 'project_type': '国家自然科学基金'}
    ],
    'doi': '10.xxxx/xxxxx',
    'downloads': 1234
}
```

### 4. CitationConverter（GB/T 7714 → BibTeX）

```python
from src.parser.citation_converter import CitationConverter

converter = CitationConverter()

# 转换单个引用
gbt_string = "[1]张三.人工智能研究[J].计算机学报,2024,47(1):1-15."
bibtex = converter.gbt7714_to_bibtex(gbt_string)
print(bibtex)

# 使用元数据转换
bibtex = converter.convert_with_metadata(
    title="人工智能研究",
    authors=["张三", "李四"],
    journal="计算机学报",
    year="2024",
    volume="47",
    issue="1",
    pages="1-15",
    doi="10.1234/5678"
)
```

**输出格式**：
```bibtex
@article{zhang2024renngong,
  title={人工智能研究},
  author={Zhang, San and Li, Si},
  journal={计算机学报},
  year={2024},
  volume={47},
  number={1},
  pages={1--15},
  doi={10.1234/5678}
}
```

## XPath 选择器

### 搜索页

```python
# 结果表行
tree.xpath('//table[@class="result-table-list"]//tr')

# 标题链接
'.//a[@class="fz14"]/@title'
'.//a[@class="fz14"]/@href'

# 作者
'.//span[@class="author"]//text()'

# 期刊/年份
'.//span[@class="source"]//text()'
'.//span[@class="year"]//text()'
```

### 文章详情页

```python
# 摘要
'//div[@id="ChDivSummary"]//text()'

# 关键词
'//label[@id="catalog_KEYWORD"]/following-sibling::a//text()'

# 作者（含机构）
'//div[@class="author"]/a[@class="GetMore"]'

# 基金信息
'//div[@class="headline"]//a[contains(@onclick, "getFundProject")]'
```

## 引用解析

### GB/T 7714-2015 格式

```
[序号]主要责任者.题名:其他题名信息[文献类型标志].其他责任者.版本项.出版地:出版者,出版年:引文页码[引用日期].获取和访问路径.
```

### 正则表达式模式

```python
citation_pattern = r'''
    \[(?P<seq>\d+)\]                    # [序号]
    (?P<authors>.+?)\.                   # 主要责任者.
    (?P<title>[^[]+?)\.?                 # 题名.
    \[(?P<type>[A-Z/]+)\]                # [J/OL] or [M]
    (.*?,\s*                             # publication info
    (?P<year>\d{4})                      # year
    .*?,?\s*
    (?P<volume>\d+)?\)?                  # volume (optional)
    (:\s*(?P<pages>\d+-\d+))?            # pages (optional)
    (?:\[(?P<date>\d{4}-\d{2}-\d{2})\])? # [date] (optional)
    .*?\.?
    (?:doi:(?P<doi>[^\s\.]+))?           # doi:... (optional)
    '''.strip()
```

## 中文姓名拼音化

### 规则

```python
# 简单转换
张三 -> Zhang San
李四 -> Li Si
欧阳修 -> Ouyang Xiu

# 特殊情况
# 移除点号：Zhang.San -> Zhang San
# 姓氏首字母大写：zhang -> Zhang
```

### 实现

```python
def pinyinize_name(chinese_name: str) -> str:
    # 1. 分离姓氏和名字
    # 2. 转换为拼音（使用外部库或映射）
    # 3. 首字母大写
    # 4. 用空格连接
    pass
```

**注意**：当前实现使用简单的占位符。生产环境建议集成：
- `pypinyin` 库：`pip install pypinyin`
- 常用姓氏的自定义映射
- 转换失败时回退到原始中文

## 错误处理

### 缺失字段

```python
# SearchPageParser：如果没有结果返回 None
result = parser.find_first_result(tree)
if result is None:
    logger.warning("未找到搜索结果")

# ArticleDetailParser：提供默认值
detail = parser.parse_article_detail(tree, url)
abstract = detail.get('abstract', '')  # 默认空字符串
keywords = detail.get('keywords', [])  # 默认空列表
```

### 无效引用

```python
# CitationConverter：验证输入
try:
    bibtex = converter.gbt7714_to_bibtex(gbt_string)
except ValueError as e:
    logger.error(f"引用格式无效：{e}")
    return None
```

### 解析失败

```python
# 对 XPath 操作使用 try-except
try:
    abstract = tree.xpath('//div[@id="ChDivSummary"]//text()')[0]
except (IndexError, AttributeError):
    abstract = ""
```

## 性能优化

### 缓存解析树

```python
from lxml import html

# 错误：多次解析
title1 = tree.xpath('//title')[0].text
title2 = tree.xpath('//title')[0].text

# 正确：解析一次，重复使用
title_elem = tree.xpath('//title')[0]
title1 = title_elem.text
title2 = title_elem.text
```

### 批量处理

```python
# 高效解析多篇文章
articles = tree.xpath('//table[@class="result-table-list"]//tr')
results = [parser.parse_result_row(row) for row in articles]
```

### 延迟求值

```python
# ArticleDetailParser：只提取需要的内容
def parse_article_detail(tree, url, fields=None):
    if fields is None:
        fields = ['abstract', 'keywords', 'authors', 'funds']

    result = {}
    if 'abstract' in fields:
        result['abstract'] = self._parse_abstract(tree)
    if 'keywords' in fields:
        result['keywords'] = self._parse_keywords(tree)
    # ...
    return result
```

## 解析器测试

### 单元测试

```python
# 使用模拟 HTML 测试
html_content = """
<table class="result-table-list">
    <tr>
        <td>
            <a class="fz14" href="/article/123">论文标题</a>
            <span class="author">张三, 李四</span>
        </td>
    </tr>
</table>
"""

parser = SearchPageParser()
tree = html.fromstring(html_content)
result = parser.find_first_result(tree)

assert result['title'] == '论文标题'
assert result['authors'] == ['张三', '李四']
```

### 集成测试

```python
# 使用真实页面内容测试
async with Page() as page:
    await page.goto("https://kns.cnki.net/...")
    content = await page.content()

    parser = ArticleDetailParser()
    detail = parser.parse_article_detail(html.fromstring(content), page.url)

    assert 'abstract' in detail
    assert len(detail['keywords']) > 0
```

## 重要说明

### 编码
- CNKI 使用 **UTF-8** 编码
- lxml 自动处理 UTF-8
- 手动请求时设置：`response.encoding = 'utf-8'`

### XPath 与 CSS 选择器
- 本模块使用 **XPath**（lxml）
- 比 CSS 选择器更强大
- 处理复杂条件（文本内容、属性）

### 健壮性
- CNKI HTML 结构可能变化
- 使用防御性编程（try-except、默认值）
- 为关键解析逻辑添加测试
- 记录解析失败以便调试

### 中文文本处理
- 去除空白：`.strip()`
- 标准化空格：`' '.join(text.split())`
- 移除特殊字符：`re.sub(r'\s+', ' ', text)`
