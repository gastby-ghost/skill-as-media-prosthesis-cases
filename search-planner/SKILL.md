# Search Planner - 检索方向规划

## 核心功能

Search Planner 是一个独立的检索方向规划工具,帮助研究者为任何研究主题快速生成系统化的文献检索策略。

## 研究层定位

Search Planner 属于**研究层** skill,位于研究流程的早期阶段:

```
选题探索 (topic-explorer)
    ↓
检索方向规划 (search-planner)  ← 当前 skill
    ↓
文献调研 (用户手动检索)
    ↓
素材库建立 (reference-library)
```

## 触发命令

### 基本命令

- `检索方向 [主题]` - 为指定主题生成检索计划
- `检索方向 [主题] 维度:理论` - 指定检索维度(理论/方法/实证)
- `检索方向 [主题] 模式:A` - 指定交互模式(A/B/C)

### 示例

```
用户: 检索方向 技术媒介对认知能力的影响

AI: 好的,我将为"技术媒介对认知能力的影响"生成检索计划。
请选择交互模式:

A. AI 建议检索策略 (基于主题自动生成)
B. 基于素材库的检索策略 (利用已有文献)
C. 用户主导的检索策略 (完全自定义)

(默认选择 A)
```

## 接口格式

Search Planner 遵循共享接口规范,生成 `search-plan.md` 格式的输出文件。

**详细定义**: [shared/interfaces.md](../shared/interfaces.md)

### search-plan.md 格式概要

```yaml
---
search_plan:
  topic: "检索主题"
  dimensions:
    - dimension: "理论"
      keywords: ["关键词1", "关键词2"]
      databases: ["数据库1", "数据库2"]
      search_strategy: "检索策略说明"
    - dimension: "方法"
      # ...
    - dimension: "实证"
      # ...
  expected_outputs:
    - "预期产出1"
    - "预期产出2"

metadata:
  version: "v1.0"
  created_at: "2026-01-31T00:00:00Z"
  updated_at: "2026-01-31T00:00:00Z"
  generated_by: "search-planner"
---
```

## 三种检索维度

### 1. 理论维度
- **目的**: 构建理论框架
- **关键词类型**: 理论框架、核心概念、关键学者
- **数据库**: Google Scholar, JSTOR, CNKI
- **策略**: 优先检索经典理论文献

### 2. 方法维度
- **目的**: 寻找研究方法
- **关键词类型**: 研究方法、数据来源、分析工具
- **数据库**: Google Scholar, Web of Science
- **策略**: 寻找方法论相关文献

### 3. 实证维度
- **目的**: 获取实证证据
- **关键词类型**: 案例研究、实证证据、最新进展
- **数据库**: PsycINFO, ERIC, Google Scholar
- **策略**: 检索近5年实证研究

## A/B/C 协作式交互

### 选项 A: AI 建议检索策略

**触发**: 默认模式,或显式指定 `模式:A`

**特点**:
- AI 基于主题自动生成检索策略
- 无需额外输入,快速获得完整的检索计划
- 适合探索性研究或不熟悉领域的初步检索

**示例流程**:
```
用户: 检索方向 技术媒介与认知能力

AI: [自动生成]
理论维度:
- 关键词: 媒介环境学、技术哲学、认知理论...
- 数据库: JSTOR, Google Scholar
- 策略: 优先检索 Postman, McLuhan, Ong 的经典著作

方法维度:
- 关键词: 文本分析、话语分析、案例研究...
- 数据库: Web of Science
- 策略: 寻找质性研究方法

实证维度:
- 关键词: 数字媒体、认知能力、注意力...
- 数据库: PsycINFO, ERIC
- 策略: 检索近5年实证研究
```

### 选项 B: 基于素材库的检索策略

**触发**: `模式:B`

**特点**:
- 利用项目已有的文献库生成检索策略
- 基于现有文献的引用网络和关键词扩展
- 适合已有初步文献积累的项目

**前置条件**: 需要项目中有 `literature-matrix.md` 或其他文献素材

**示例流程**:
```
用户: 检索方向 技术媒介与认知能力 模式:B

AI: [分析现有文献库]
发现已有核心文献:
- Postman《技术垄断》
- McLuhan《理解媒介》

基于已有文献生成检索策略:
理论维度:
- 扩展关键词: 从 Postman 的引用中提取 "technological determinism", "media ecology"
- 追踪引用: 检索引用这些著作的最新研究

方法维度:
- [根据现有文献的方法论标签生成]

实证维度:
- [根据现有文献的实证研究标签生成]
```

### 选项 C: 用户主导的检索策略

**触发**: `模式:C`

**特点**:
- 完全由用户自定义检索策略
- AI 提供结构化建议和验证
- 适合有明确检索目标的研究者

**示例流程**:
```
用户: 检索方向 技术媒介与认知能力 模式:C

AI: 好的,我们将使用用户主导模式。
请回答以下问题以定制你的检索策略:

1. **理论维度**
   - 你关注哪些理论传统? (例如: 媒介环境学、技术哲学、认知科学)
   - 有哪些关键学者必须检索?

2. **方法维度**
   - 你计划使用什么研究方法? (例如: 定量、定性、混合)
   - 需要寻找方法论指导吗?

3. **实证维度**
   - 你需要哪个时间范围的实证研究? (例如: 近5年、近10年)
   - 有特定的期刊或会议吗?

4. **数据库偏好**
   - 你有访问权限的数据库有哪些?

[根据用户回答生成定制化的检索计划]
```

## JSON 导出功能

Search Planner 支持将检索计划导出为 JSON 格式,便于自动化工具使用。

### 导出命令

- `导出 JSON` - 将当前检索计划导出为 JSON
- `检索方向 [主题] 导出:JSON` - 生成检索计划并直接导出为 JSON

### JSON 格式

与 `search-plan.md` 的 YAML frontmatter 完全对应,便于程序化处理。

```json
{
  "search_plan": {
    "topic": "技术媒介与认知能力",
    "dimensions": [
      {
        "dimension": "理论",
        "keywords": ["媒介环境学", "技术哲学"],
        "databases": ["JSTOR", "Google Scholar"],
        "search_strategy": "优先检索经典理论文献"
      }
    ],
    "expected_outputs": [
      "经典理论文献: 10-15篇",
      "实证研究: 15-20篇"
    ]
  },
  "metadata": {
    "version": "v1.0",
    "created_at": "2026-01-31T00:00:00Z",
    "updated_at": "2026-01-31T00:00:00Z",
    "generated_by": "search-planner"
  }
}
```

## 使用场景

### 1. 选题后初步检索
```
用户: 选题探索 技术媒介对认知的影响
[... topic-explorer 生成 research-proposal.md ...]

用户: 检索方向 技术媒介对认知的影响
[... search-planner 生成 search-plan.md ...]

用户: [根据 search-plan.md 在学术数据库中检索]
```

### 2. 迭代优化检索
```
用户: 检索方向 技术媒介对认知的影响 模式:B
[... search-planner 基于已有文献库生成检索计划 ...]

用户: [检索并导入新文献到 reference-library]

用户: 检索方向 技术媒介对认知的影响 模式:B
[... search-planner 基于更新的文献库生成新的检索计划 ...]
```

### 3. 聚焦特定维度
```
用户: 检索方向 技术媒介对认知的影响 维度:实证
[... search-planner 只生成实证维度的检索计划 ...]
```

## 输出文件

Search Planner 生成以下文件:

1. **search-plan.md** - 检索计划(标准输出)
2. **search-plan.json** - 检索计划的 JSON 格式(可选)

文件通常保存在项目的 `assets/search-plans/` 目录。

## 与其他 Skills 的关系

### 输入来源
- **topic-explorer** - 提供 `research-proposal.md`,帮助理解研究主题
- **reference-library** - 提供已有文献库(模式 B 需要)

### 输出目标
- **用户手动检索** - 用户根据 `search-plan.md` 在学术数据库中检索
- **reference-library** - 检索到的文献导入素材库

### 不直接生成文献
Search Planner **不直接检索文献**,而是生成检索计划供用户执行。这是设计上的刻意选择:
- 保持 skill 的独立性和可控性
- 用户可以使用任何数据库和检索工具
- 避免依赖特定的 API 或数据库访问权限

## 质量保证

生成检索计划时,Search Planner 确保:

1. **覆盖全面**: 三个维度(理论/方法/实证)全面覆盖研究领域
2. **关键词准确**: 基于研究主题和学术规范生成关键词
3. **数据库合理**: 推荐适合学科特点的数据库
4. **策略清晰**: 每个维度都有明确的检索策略说明
5. **格式规范**: 严格遵循 `search-plan.md` 接口格式

## 相关文档

- [共享接口格式定义](../shared/interfaces.md)
- [工作流程示例](../shared/workflow-examples.md)
- [项目总体说明](../../../../../CLAUDE.md)

## 模块结构

```
search-planner/
├── SKILL.md           # 本文件
├── README.md          # 详细使用说明
├── modules/           # 实现模块
│   ├── dimensions/    # 检索维度模块(理论/方法/实证)
│   ├── interaction/   # 交互模式模块(A/B/C)
│   └── export/        # 导出模块(JSON)
└── templates/         # 输出模板
    ├── search-plan.md.template
    └── search-plan.json.template
```

## 更新历史

- **v1.0** (2026-01-31): 初始版本,支持三种检索维度和 A/B/C 交互模式
