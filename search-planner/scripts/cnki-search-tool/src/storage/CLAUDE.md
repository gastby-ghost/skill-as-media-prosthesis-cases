# 存储模块

## 概述

搜索结果的持久化存储层。支持 JSON 和 YAML 格式，具有原子写入、模式验证和增量更新功能。

## 架构

```
json_storage.py (JSON 格式存储)
    ├── Citation data (简单搜索结果)
    └── BibTeX export

yaml_storage.py (YAML 格式存储)
    ├── Advanced search results (高级搜索结果)
    ├── Article metadata (文章元数据)
    └── Execution statistics (执行统计)
```

## 模块说明

| 模块 | 职责 | 核心功能 |
|--------|----------------|--------------|
| **json_storage.py** | JSON 读写 | 简单搜索结果、文献列表 |
| **yaml_storage.py** | YAML 读写 | 高级搜索结果、嵌套元数据 |

## 常用模式

### 1. JSONStorage（简单搜索）

```python
from src.storage.json_storage import JSONStorage

# 初始化
storage = JSONStorage('citations.json')

# 加载现有数据
data = storage.load()
print(f"Loaded {len(data)} citations")

# 添加新文献
new_citation = {
    'title': 'Article Title',
    'bibtex': '@article{...}',
    'extracted_at': '2024-01-01T12:00:00'
}
storage.append(new_citation)

# 保存（原子写入）
storage.save(data)

# 检查文件是否存在
if storage.exists():
    data = storage.load()
```

**JSON 格式**（citations.json）：
```json
[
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
  },
  {
    "query": "another query",
    ...
  }
]
```

### 2. YAMLStorage（高级搜索）

```python
from src.storage.yaml_storage import YAMLStorage

# 初始化
storage = YAMLStorage('advanced_search_results.yaml')

# 保存搜索结果
results = [
    {
        'expression': "TI='人工智能'",
        'total_found': 127,
        'scraped_count': 5,
        'articles': [...],
        'execution_time': '2026-02-02T15:30:00'
    }
]

storage.save_search_results(
    results,
    success_count=1,
    error_count=0
)

# 加载现有结果
data = storage.load()
for expr_result in data['search_expressions']:
    print(f"{expr_result['expression']}: {expr_result['scraped_count']} articles")
```

**YAML 格式**（advanced_search_results.yaml）：
```yaml
search_expressions:
  - expression: "TI='人工智能' AND KY='深度学习'"
    execution_time: "2026-02-02T15:30:00"
    total_found: 127
    scraped_count: 5
    articles:
      - title: "人工智能在深度学习中的应用研究"
        url: "https://kns.cnki.net/kcms2/article/..."
        year: "2024"
        authors: ["张三", "李四"]
        detail:
          abstract: "本文研究了人工智能..."
          keywords: ["人工智能", "深度学习"]
          authors_detail: [...]
          institutions: [...]
          funds: [...]

metadata:
  scraped_at: "2026-02-02T15:35:00"
  total_expressions: 3
  total_articles: 15
  success_count: 15
  error_count: 0
```

## API 参考

### JSONStorage

```python
class JSONStorage:
    def __init__(self, file_path: str):
        """使用文件路径初始化存储"""

    def load(self) -> List[Dict]:
        """从文件加载 JSON 数据
        如果文件不存在则返回空列表"""

    def save(self, data: List[Dict]) -> None:
        """保存数据到文件（原子写入）"""

    def append(self, item: Dict) -> None:
        """将项目追加到现有数据并保存"""

    def exists(self) -> bool:
        """检查文件是否存在"""

    def delete(self) -> None:
        """删除存储文件"""
```

### YAMLStorage

```python
class YAMLStorage:
    def __init__(self, file_path: str):
        """使用文件路径初始化存储"""

    def load(self) -> Dict:
        """从文件加载 YAML 数据
        如果文件不存在则返回空字典"""

    def save(self, data: Dict) -> None:
        """保存数据到文件（原子写入）"""

    def save_search_results(
        self,
        results: List[Dict],
        success_count: int = 0,
        error_count: int = 0
    ) -> None:
        """保存带有元数据的高级搜索结果"""

    def append_expression_result(self, result: Dict) -> None:
        """将新的表达式结果追加到现有数据"""

    def update_metadata(self, **kwargs) -> None:
        """更新元数据字段"""

    def exists(self) -> bool:
        """检查文件是否存在"""

    def delete(self) -> None:
        """删除存储文件"""
```

## 设计模式

### 1. 原子写入模式

**问题**：写入中断时数据损坏

**解决方案**：写入临时文件，然后重命名

```python
def save(self, data):
    # 1. 写入临时文件
    temp_path = f"{self.file_path}.tmp"
    with open(temp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # 2. 原子重命名（操作系统保证原子性）
    os.replace(temp_path, self.file_path)
```

### 2. 不可变数据模式

**问题**：意外修改已加载的数据

**解决方案**：返回副本，强制不可变性

```python
def load(self) -> List[Dict]:
    if not self.exists():
        return []

    with open(self.file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 返回深拷贝以防止修改
    return copy.deepcopy(data)
```

### 3. 模式验证（未来增强）

**问题**：无效的数据结构

**解决方案**：保存前验证

```python
from pydantic import BaseModel

class CitationModel(BaseModel):
    title: str
    bibtex: str
    extracted_at: str

def save(self, data: List[Dict]):
    # 验证
    validated = [CitationModel(**item) for item in data]

    # 保存
    json.dump([v.dict() for v in validated], f)
```

## 在爬虫中的使用

### CNKISearcher

```python
class CNKISearcher:
    def __init__(self, output_file='citations.json'):
        self.storage = JSONStorage(output_file)

    async def search(self, query: str) -> Dict:
        # ... 抓取逻辑 ...

        # 保存结果
        result = {
            'query': query,
            'title': title,
            'bibtex': bibtex,
            ...
        }
        self.storage.append(result)

        return result
```

### AdvancedSearchScraper

```python
class AdvancedSearchScraper:
    def __init__(self, output_file='advanced_search_results.yaml'):
        self.storage = YAMLStorage(output_file)

    async def execute_multiple_expressions(self, expressions: List[str]):
        results = []

        for expr in expressions:
            result = await self.execute_expression(expr)
            results.append(result)

        # 保存带有元数据
        self.storage.save_search_results(
            results,
            success_count=len(results),
            error_count=0
        )

        return results
```

## 错误处理

### 文件不存在

```python
storage = JSONStorage('nonexistent.json')

# load() 返回空列表（无错误）
data = storage.load()
assert data == []

# 如果需要，显式检查
if not storage.exists():
    logger.warning("File does not exist, creating new")
```

### 权限错误

```python
try:
    storage.save(data)
except PermissionError:
    logger.error(f"Cannot write to {storage.file_path}")
    logger.error("Check file permissions or if file is open in another program")
```

### 无效的 JSON/YAML

```python
try:
    data = storage.load()
except json.JSONDecodeError as e:
    logger.error(f"Invalid JSON: {e}")
    logger.error("File may be corrupted, manual recovery needed")
except yaml.YAMLError as e:
    logger.error(f"Invalid YAML: {e}")
```

### 磁盘已满

```python
import os

def save(self, data):
    # 检查磁盘空间
    stat = os.statvfs(os.path.dirname(self.file_path))
    free_space = stat.f_bavail * stat.f_frsize

    if free_space < 10 * 1024 * 1024:  # 10 MB
        raise IOError("Insufficient disk space")

    # 正常保存
    ...
```

## 性能考虑

### 大文件

**问题**：加载/保存大文件（10,000+ 篇文章）很慢

**解决方案**：增量更新、流式处理

```python
# 当前：加载全部、修改、保存全部
data = storage.load()  # 加载 10,000 个项目
data.append(new_item)
storage.save(data)  # 写入 10,001 个项目

# 改进：仅追加（未来增强）
storage.append(new_item)  # 仅写入新项目
```

### 内存使用

**问题**：将大文件加载到内存

**解决方案**：流式处理（未来增强）

```python
# 当前：全部加载到内存
data = storage.load()

# 未来：逐行流式处理
for item in storage.stream():
    process(item)
```

### 写入频率

**问题**：每篇文章后保存很慢

**解决方案**：批量写入

```python
# 错误：每篇文章后保存
for article in articles:
    result = await scrape(article)
    storage.append(result)  # 每次迭代磁盘 I/O

# 正确：批量保存
batch = []
for article in articles:
    result = await scrape(article)
    batch.append(result)

    if len(batch) >= 100:  # 每 100 篇文章保存一次
        storage.extend(batch)
        batch = []

# 保存剩余部分
if batch:
    storage.extend(batch)
```

## 数据迁移

### JSON 到 YAML

```python
# 将 citations.json 转换为 citations.yaml
json_storage = JSONStorage('citations.json')
yaml_storage = YAMLStorage('citations.yaml')

data = json_storage.load()

yaml_storage.save({
    'citations': data,
    'metadata': {
        'converted_at': datetime.now().isoformat(),
        'total_citations': len(data)
    }
})
```

### 模式迁移

```python
# 为所有现有记录添加新字段
data = storage.load()

for citation in data:
    if 'new_field' not in citation:
        citation['new_field'] = default_value

storage.save(data)
```

## 重要提示

### 编码
- 对于中文字符始终使用 **UTF-8** 编码
- `json.dump(..., ensure_ascii=False)` 保留中文
- YAML 自动处理 UTF-8

### 文件路径
- 使用绝对路径以保持一致性
- 小心处理相对路径（工作目录可能会改变）
- 如果需要，创建父目录：`os.makedirs(dirname, exist_ok=True)`

### 备份
- 无自动备份（用户责任）
- 建议对重要数据使用版本控制（git）
- 或在修改前手动备份

### 并发访问
- 无锁定（单进程设计）
- 不要在多个进程间共享文件路径
- 对于并发访问，请改用 SQLite

### 未来增强
- 添加 SQLite 后端以获得更好的性能
- 使用 Pydantic 添加模式验证
- 为大文件添加流式支持
- 添加增量更新（仅追加）
- 添加压缩以提高存储效率
