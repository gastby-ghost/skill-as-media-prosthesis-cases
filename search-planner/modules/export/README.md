# 导出模块

本目录包含 Search Planner 的 JSON 导出功能。

## 功能说明

Search Planner 支持将检索计划导出为 JSON 格式,便于自动化工具使用。

## 导出方式

### 1. 直接导出

**触发命令**:
- `检索方向 [主题] 导出:JSON`

**工作流程**:
1. 生成检索计划 (search-plan.md)
2. 同时生成 JSON 格式 (search-plan.json)
3. 两个文件内容完全对应

### 2. 后续导出

**触发命令**:
- `导出 JSON` (假设已有 search-plan.md)

**工作流程**:
1. 读取现有的 search-plan.md
2. 解析 YAML frontmatter
3. 转换为 JSON 格式
4. 保存为 search-plan.json

## JSON 格式

### 结构

JSON 格式与 `search-plan.md` 的 YAML frontmatter 完全对应:

```json
{
  "search_plan": {
    "topic": "技术媒介与认知能力",
    "dimensions": [
      {
        "dimension": "理论",
        "keywords": ["媒介环境学", "技术哲学", "认知理论"],
        "databases": ["JSTOR", "Google Scholar", "CNKI"],
        "search_strategy": "优先检索经典理论文献,关注 Postman, McLuhan, Ong 的核心著作"
      },
      {
        "dimension": "方法",
        "keywords": ["文本分析", "话语分析", "案例研究"],
        "databases": ["Google Scholar", "Web of Science"],
        "search_strategy": "寻找质性研究方法,特别关注媒介研究的定性方法"
      },
      {
        "dimension": "实证",
        "keywords": ["数字媒体", "认知能力", "注意力", "深度阅读"],
        "databases": ["PsycINFO", "ERIC", "Google Scholar"],
        "search_strategy": "检索近5年实证研究,关注数字媒体对认知的影响"
      }
    ],
    "expected_outputs": [
      "经典理论文献: 10-15篇",
      "方法论文献: 5-8篇",
      "实证研究: 15-20篇",
      "综述文章: 3-5篇"
    ]
  },
  "metadata": {
    "version": "v1.0",
    "created_at": "2026-01-31T00:00:00Z",
    "updated_at": "2026-01-31T00:00:00Z",
    "generated_by": "search-planner",
    "iteration_history": []
  }
}
```

### 字段说明

| 字段路径 | 类型 | 说明 |
|---------|------|------|
| `search_plan.topic` | string | 检索主题 |
| `search_plan.dimensions` | array | 检索维度数组 |
| `search_plan.dimensions[].dimension` | string | 维度名称(理论/方法/实证) |
| `search_plan.dimensions[].keywords` | array[string] | 关键词列表 |
| `search_plan.dimensions[].databases` | array[string] | 数据库列表 |
| `search_plan.dimensions[].search_strategy` | string | 检索策略说明 |
| `search_plan.expected_outputs` | array[string] | 预期产出 |
| `metadata.version` | string | 版本号 |
| `metadata.created_at` | string | 创建时间(ISO 8601) |
| `metadata.updated_at` | string | 更新时间(ISO 8601) |
| `metadata.generated_by` | string | 生成来源 |
| `metadata.iteration_history` | array | 迭代历史 |

## 使用场景

### 1. 自动化工具集成

将 JSON 格式导入自动化工具,批量生成检索式:

```python
import json

with open('search-plan.json', 'r') as f:
    plan = json.load(f)

for dimension in plan['search_plan']['dimensions']:
    keywords = ' OR '.join(dimension['keywords'])
    print(f"维度: {dimension['dimension']}")
    print(f"检索式: ({keywords})")
    print(f"数据库: {', '.join(dimension['databases'])}")
```

### 2. 数据分析

分析多个检索计划的模式:

```python
import json
import glob

plans = []
for file in glob.glob('projects/*/search-plan.json'):
    with open(file, 'r') as f:
        plans.append(json.load(f))

# 统计最常用的关键词
from collections import Counter
all_keywords = []
for plan in plans:
    for dim in plan['search_plan']['dimensions']:
        all_keywords.extend(dim['keywords'])

print(Counter(all_keywords).most_common(10))
```

### 3. 跨平台分享

JSON 格式便于在不同系统间共享检索计划:
- 导入文献管理工具 (如 Zotero)
- 导入检索辅助工具 (如 Connected Papers)
- 导入研究协作平台

## 验证规则

导出 JSON 时确保:

1. **完整性**: 包含所有 YAML frontmatter 中的字段
2. **一致性**: JSON 字段名与 YAML 键名完全对应
3. **类型正确**: 字符串、数组、对象类型正确
4. **格式规范**: 符合标准 JSON 格式
5. **编码正确**: 使用 UTF-8 编码

## 与 search-plan.md 的对应关系

| YAML | JSON | 示例 |
|------|------|------|
| `search_plan.topic: "..."` | `"search_plan": {"topic": "..."}` | `"topic": "技术媒介与认知能力"` |
| `search_plan.dimensions:` | `"search_plan": {"dimensions": [...]}` | `"dimensions": [{...}, {...}]` |
| `- dimension: "理论"` | `{"dimension": "理论"}` | `{"dimension": "理论", ...}` |
| `keywords: [a, b]` | `"keywords": ["a", "b"]` | `"keywords": ["媒介环境学", ...]` |

## 输出位置

JSON 文件与对应的 search-plan.md 保存在同一目录:

```
assets/search-plans/
├── search-plan.md
└── search-plan.json
```

## 相关文档

- [Skill 定义](../../SKILL.md)
- [共享接口格式](../../../shared/interfaces.md)
- [YAML to JSON 转换工具](https://www.convertjson.com/yaml-to-json.htm)
