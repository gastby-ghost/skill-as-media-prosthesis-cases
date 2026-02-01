---
name: search-planner
description: 为研究选题生成系统性检索方向，支持多次迭代优化。读取项目完整上下文（历史检索记录、研究方案、文献矩阵、研究设计等），生成 planning/search-plan-v{N}.md（版本号自动递增）。增量优化：基于历史版本迭代，避免重复检索。适用于选题探索后的研究规划阶段。**输出包含各数据库的高级检索式、布尔逻辑组合、必读书目分级清单（含ISBN）及z-lib下载建议**。
---

# Search Planner - 检索方向规划

## 核心功能

为研究选题生成系统性检索方向，支持多次迭代优化。基于项目完整上下文生成检索策略，每次调用都能基于现有检索计划进行优化。

## 触发命令

- `检索方向 [选题]` - 为指定选题生成或更新检索方向
- `检索方向 @topics/xxx` - 基于 topic 目录生成检索方向
- `检索方向 @论文.pdf` - 基于单篇论文生成检索方向

## 输入输出说明

### 输入：项目上下文（按优先级自动加载）

**优先级 1: 历史检索记录**（最高优先级）
- 自动检测并读取最新的 `planning/search-plan-v{N}.md`
- 首次调用：无历史记录
- 后续调用：读取所有历史版本（v1, v2...），基于最新版本迭代

**优先级 2-10: 项目状态文件**
1. `exploration/research-proposal.md` - 现有研究方案
2. `exploration/idea-log.md` - 选题想法记录
3. `planning/literature-matrix.md` - 文献整理矩阵
4. `planning/research-gap.md` - 研究空白分析
5. `design/research-plan.md` - 研究设计
6. `execution/iteration-history.md` - 迭代历史
7. `.growth/timeline.md` - 项目时间线
8. `assets/material_cards/*.md` - 素材卡片
9. `project.json` - 项目元数据

### 输出：`planning/search-plan-v{N}.md`

**版本管理**：
- `v{N}` 为版本号，自动递增（v1, v2, v3...）
- 自动检测现有版本号：扫描 `planning/` 目录中的 `search-plan-v*.md` 文件
- 新版本号 = 最新版本号 + 1
- 保留所有历史版本，便于追溯和对比

## 高级检索输出规范

### 输出结构

```yaml
---
title: "检索方向规划 v{N}"
version: {N}
created: "2026-02-01T10:00:00Z"
modified: "2026-02-01T10:00:00Z"
author: "search-planner"
depends_on:
  - "../exploration/research-proposal.md"
changelog:
  - version: {N}
    date: "2026-02-01"
    description: "生成初始检索方向" 或 "基于 v{N-1} 优化，调整...维度"
lineage:
  - epoch-001
  - current
---

# 检索方向规划 v{N}

## 研究问题

[从 exploration/research-proposal.md 提取]

## 检索维度

### 1. 理论维度

**检索目标**：
- 构建理论框架
- 识别核心概念和关键学者

**核心必读书目（必读，按优先级排序）**：
| 优先级 | 书名 | 作者 | ISBN | z-lib建议 | 备注 |
|--------|------|------|------|-----------|------|
| P0 | [书名] | [作者] | [ISBN] | 必下载 | 核心理论基础 |

**高级检索式**：
- **知网（CNKI）**：
  ```
  ( 关键词1 + 关键词2 ) * ( 关键词3 + 关键词4 )
  ```
- **谷歌学术**：
  ```
  "exact phrase" OR (keyword1 AND keyword2) -exclude
  ```
- **Web of Science**：
  ```
  (TS=(keyword1 OR keyword2)) AND TS=(keyword3 OR keyword4)
  ```

**预期产出**：
- [如：经典理论文献 10-15 篇]

### 2. 方法维度

**检索目标**：
- 寻找合适的研究方法
- 学习数据收集和分析方法

**核心必读书目**：
| 优先级 | 书名 | 作者 | ISBN | 备注 |
|--------|------|------|------|------|
| P0 | [书名] | [作者] | [ISBN] | 方法论基础 |

**高级检索式**：
[同上格式]

**预期产出**：
- [如：方法论文献 5-8 篇]

### 3. 实证维度

**检索目标**：
- 获取实证证据
- 了解最新研究进展

**核心必读书目**：
| 优先级 | 书名 | 作者 | ISBN | 备注 |
|--------|------|------|------|------|
| P1 | [书名] | [作者] | [ISBN] | 案例研究 |

**高级检索式**：
[同上格式]

**预期产出**：
- [如：实证研究 15-20 篇]
```

## 高级检索语法指南

### 1. 通用布尔逻辑

| 运算符 | 含义 | 示例 |
|--------|------|------|
| AND / + | 同时包含 | `media AND materiality` |
| OR | 任一包含 | `media OR medium` |
| NOT / - | 排除 | `television -broadcast` |
| "" | 精确短语 | `"media archaeology"` |
| () | 优先级分组 | `(media OR medium) AND archaeology` |
| * | 截词符 | `communic*` 匹配 communication 等 |
| ? | 单字符通配 | `wom?n` 匹配 women, woman |

### 2. 知网（CNKI）高级检索

**检索式模板**：
```
( 关键词A + 关键词B ) * ( 关键词C + 关键词D )
```
- `+` = OR，`*` = AND

**主题检索**：
```
SU=( '媒介物质性'+'media materiality' ) * ( '考古学'+'archaeology' )
```

**期刊检索示例**：
```
SU=('媒介环境学' OR 'media ecology') AND SU=('技术哲学' OR 'philosophy of technology')
```

**学位论文检索**：
```
(DD=硕士 OR DD=博士) AND SU=(行动者网络 OR 'Actor-Network Theory')
```

### 3. 谷歌学术（Google Scholar）高级检索

**检索式模板**：
```
"exact phrase" OR (keyword1 AND keyword2) -exclude_word
```

**引文追踪**：
```
"title of paper" -cited by 查看引用
cites:10.1234/journal.article 精确定位引用
```

**时间范围**：
```
"media archaeology" after:2015 before:2024
```

**学科筛选**：
```
"media materiality" site:edu OR site:ac.uk
```

**精确作者检索**：
```
author:"Lisa Gitelman" OR author:"John Durham Peters"
```

### 4. Web of Science 高级检索

**检索式模板**：
```
TS=(keyword1 OR keyword2) AND TS=(keyword3 OR keyword4)
```

**主题检索**：
```
TS=("media materiality" OR "material turn") AND TS=(archaeology OR genealogy)
```

**作者检索**：
```
AU=(Gitelman L OR Peters JD) AND TS=(media OR medium)
```

**期刊检索**：
```
SO=(New Media & Society OR Media, Culture & Society) AND TS=(digital OR platform)
```

**时间限定**：
```
TS=(media archaeology) AND PY=(2010-2024)
```

### 5. 核心著者检索策略

**引文树构建**：
1. 找到领域奠基之作
2. 查看其引用文献（references）
3. 查看引用它的文献（cited by）
4. 追踪高被引文献的作者
5. 检索这些作者的后续著作

**示例 - 媒介物质性**：
```
Gitelman L[Author] OR Peters JD[Author] OR Hayles NK[Author]
```

## 必读书目分级标准

### 分级定义

| 级别 | 符号 | 定义 | 下载建议 |
|------|------|------|----------|
| 核心必读 | ⭐⭐⭐ | 奠基之作，不读无法理解该领域 | 必须下载 |
| 重要参考 | ⭐⭐ | 关键补充，理解深化 | 建议下载 |
| 一般参考 | ⭐ | 背景知识，可选阅读 | 可选下载 |

### 常见核心理论书目标注

```
⭐⭐⭐ 核心必读
├── Geoffrey Ingham - The Nature of Technology [ISBN: 978-0141013917]
├── Lisa Gitelman - Always Already New [ISBN: 978-0262572490]
├── John Durham Peters - The Marvelous Clouds [ISBN: 978-0226386069]
├── Marshall McLuhan - Understanding Media [ISBN: 978-0262631593]
└── Bruno Latour - We Have Never Been Modern [ISBN: 978-0674496144]

⭐⭐ 重要参考
├── N. Katherine Hayles - How We Became Posthuman [ISBN: 978-0226321466]
├── Wolfgang Ernst - Digital Memory and the Archive [ISBN: 978-0816687302]
└── Walter Ong - Orality and Literacy [ISBN: 978-0415038402]

⭐ 一般参考
├── 相关领域专著和论文集
```

### z-lib 下载建议

**使用方式**：
1. 访问 z-lib（注意：可能需要代理）
2. 搜索书名或 ISBN
3. 下载 EPUB/PDF 格式

**快速检索格式**：
```
书名 + 作者名 + ISBN
```

**优先级**：
1. ⭐⭐⭐ 必读书目全部下载
2. ⭐⭐ 按需下载核心章节
3. ⭐ 仅下载无法通过其他渠道获取的

## 工作流程

### 第1步：读取项目上下文

支持两种输入模式：

**模式 A：轻量模式（用户只提供 @topic 或 @论文）**
```
检索方向 @人机物共进化传播史
检索方向 @topics/xxx/exploration/research-proposal.md
检索方向 @某篇论文.pdf
```
- 识别输入类型：topic 目录路径 或 论文文件
- 读取并解析引用内容，提取核心概念和关键词
- 从文件名推断研究领域
- 基于核心概念生成检索方向

**模式 B：完整模式（有完整项目上下文）**

按优先级顺序加载项目状态文件：

1. **检查历史检索记录**
   ```bash
   ls topics/{选题}/planning/search-plan-v*.md
   ```
   - 如存在：读取所有历史版本，提取已检索的关键词、数据库、策略
   - 如不存在：首次生成，从 v1 开始

2. **读取项目状态文件**
   - 优先读取 `exploration/research-proposal.md` 了解研究问题
   - 读取 `planning/literature-matrix.md` 了解已有文献
   - 读取其他文件获取项目全貌

### 第2步：生成或优化检索方向

**首次生成（v1）**：
- 基于研究问题（research-proposal.md）生成初始检索方向
- 规划三个维度的检索策略：
  - **理论维度**：理论框架、核心概念、关键学者
  - **方法维度**：研究方法、数据来源、分析工具
  - **实证维度**：案例研究、实证证据、最新进展

**迭代优化（v{N+1}）**：
- 分析最新版本 search-plan-v{N}.md 的检索结果
- 识别尚未覆盖的研究空白
- 基于项目进展调整检索策略：
  - 从 `planning/literature-matrix.md` 识别文献缺口
  - 从 `planning/research-gap.md` 调整检索重点
  - 从 `design/research-plan.md` 调整方法检索
  - 从 `execution/iteration-history.md` 识别新的检索需求

### 第3步：生成版本化的检索计划

输出 `planning/search-plan-v{N}.md`，包含：

**YAML Front Matter**（必需）：
```yaml
---
title: "检索方向规划 v{N}"
version: {N}
created: "2026-02-01T10:00:00Z"
modified: "2026-02-01T10:00:00Z"
author: "search-planner"
depends_on:
  - "../exploration/research-proposal.md"
changelog:
  - version: {N}
    date: "2026-02-01"
    description: "生成初始检索方向" 或 "基于 v{N-1} 优化，调整...维度"
lineage:
  - epoch-001
  - current
---

# 检索方向规划 v{N}

## 研究问题

[从 exploration/research-proposal.md 提取]

## 检索维度

### 1. 理论维度

**检索目标**：
- 构建理论框架
- 识别核心概念和关键学者

**关键词**：
- [列出关键词，如：媒介环境学、技术哲学、认知理论]

**数据库**：
- [列出数据库，如：JSTOR, Google Scholar, CNKI]

**检索策略**：
- [详细说明，如：优先检索 Postman, McLuhan, Ong 的经典著作]

**预期产出**：
- [如：经典理论文献 10-15 篇]

### 2. 方法维度

**检索目标**：
- 寻找合适的研究方法
- 学习数据收集和分析方法

**关键词**：
- [如：文本分析、话语分析、案例研究]

**数据库**：
- [如：Web of Science, Google Scholar]

**检索策略**：
- [如：寻找质性研究方法，特别是文本分析方法]

**预期产出**：
- [如：方法论文献 5-8 篇]

### 3. 实证维度

**检索目标**：
- 获取实证证据
- 了解最新研究进展

**关键词**：
- [如：数字媒体、认知能力、注意力、深度阅读]

**数据库**：
- [如：PsycINFO, ERIC, Google Scholar]

**检索策略**：
- [如：检索近5年实证研究，关注教育技术效果]

**预期产出**：
- [如：实证研究 15-20 篇]

## 基于历史的优化（仅 v{N>1}）

**上一版本（v{N-1}）回顾**：
- [总结上一版本的检索结果]
- [识别哪些检索策略有效，哪些需要调整]

**本次优化的调整**：
- [说明相比上一版本的调整]
- [解释调整理由，基于哪个项目文件]

**新的检索重点**：
- [列出新增的检索方向]
```

## 设计理念

### 1. 完整上下文感知

基于整个项目状态生成检索方向，而非仅基于初始想法：
- 从研究方案了解核心问题
- 从文献矩阵识别已有文献
- 从研究空白调整检索重点
- 从研究设计匹配方法需求

### 2. 增量优化

每次调用都能基于现有检索计划进行优化，而非从零开始：
- 读取历史检索记录，了解已检索的内容
- 基于项目进展调整检索策略
- 避免重复检索，持续改进检索方向

### 3. 阶段感知

根据项目所处阶段调整检索策略：
- **exploration 阶段**：广泛检索，构建理论框架
- **planning 阶段**：聚焦文献对话，识别研究空白
- **design 阶段**：深入检索方法论，匹配研究设计
- **execution 阶段**：补充检索，支持迭代优化

### 4. 历史意识

通过历史检索记录和 `.growth/` 文件夹了解演化历史：
- 避免重复检索
- 追溯检索策略的演化
- 对比不同版本的检索效果

## 与其他 Skills 的关系

### 调用者
- **topic-explorer** - 在选题探索后调用 search-planner 生成初始检索方向

### 协作者
- **literature-dialogue** - 基于检索方向进行文献对话
- **reference-library** - 将检索到的文献导入素材库

### 消费者
- **research-designer** - 基于检索结果和研究空白进行研究设计
- **research-iterator** - 在迭代过程中可能需要补充检索

## 质量保证

生成检索方向时，确保：

1. **覆盖全面**：三个维度（理论/方法/实证）全面覆盖研究领域
2. **关键词准确**：基于研究主题和学术规范生成关键词
3. **数据库合理**：推荐适合学科特点的数据库
4. **策略清晰**：每个维度都有明确的检索策略说明
5. **增量优化**：基于历史版本持续改进，而非重复生成
6. **版本管理**：保留所有历史版本，便于追溯和对比

## 相关文档

- [共享接口格式定义](../shared/interfaces.md)
- [项目总体架构](../../../structure.md)
