# 阶段4: 补充书籍清单 + 生成检索信息总结

## 路径说明

**所有路径都是基于选题目录的相对路径**：
- **选题目录格式**: `topics/<选题名称>/`
- **完整路径示例**: `topics/人机物共进化传播史/`

## 输入
- **文件**: `planning/temp/iter-{N}/*.yaml`（检索结果，已包含 grade 和 reason 字段）
- **完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/*.yaml`
- **内容**: 所有 P0/P1 论文的完整信息，包括摘要、等级、评估理由
- **其他输入**:
  - `planning/search-strategy-v{N}.md`（检索策略）
  - `exploration/research-proposal.md` 或 `idea-log.md`（研究背景，自动加载）

## 输出
- **文件**: `planning/search-summary-v{N}.md`（检索信息总结）
- **完整路径**: `topics/<选题名称>/planning/search-summary-v{N}.md`
- **文件**: `planning/books-reading-list.md`（**唯一文件**：补充后的书籍清单）
- **完整路径**: `topics/<选题名称>/planning/books-reading-list.md`
- **格式**: Markdown 格式的检索总结和书籍清单

## 执行方式
- **是否使用 subagent**: 是（必须）
- **原因**:
  - 生成清单和总结需要读取大量论文信息
  - 需要基于论文内容进行推断和提取
  - 不应占用主任务的上下文

## 工作流程

```
┌─────────────────────────────────────────────┐
│ 阶段4: 补充书籍清单 + 生成检索信息总结        │
│ ├─ 读取 YAML 文件（唯一输入，含 grade/reason） │
│ ├─ 补充书籍清单（基于论文中有意思的信息）      │
│ └─ 生成 search-summary-v{N}.md               │
└─────────────────────────────────────────────┘
```

## 步骤详解

### 步骤1: 读取检索结果

**输入**: `planning/temp/iter-{N}/*.yaml`（所有检索结果 YAML 文件）
**处理**: 读取并解析 YAML 文件，提取所有 P0/P1 论文
**输出**: 内存中的论文数据结构

**执行方式**:
```bash
# 脚本自动读取
Read: topics/<选题名称>/planning/temp/iter-${iteration}/*.yaml
```

**为什么**:
- YAML 文件已包含所有 P0/P1 论文的完整信息（由阶段3添加 grade 和 reason 字段）
- 结构化格式便于读取和处理
- 是本阶段的核心输入

---

### 步骤2: 补充书籍清单（增量更新）

**输入**:
- `planning/temp/iter-{N}/*.yaml` 中的论文数据
- 现有的 `books-reading-list.md`（如果存在）

**处理**: 读取现有书籍清单，在其末尾追加新发现的书籍
**输出**: `planning/books-reading-list.md`（**更新现有文件**）

**执行方式**:
```bash
# 读取现有书籍清单（如果有）
Read: topics/<选题名称>/planning/books-reading-list.md

# 分析 YAML 文件中的论文数据，识别需要补充的书籍
# 在现有清单末尾追加新书籍，更新"更新历史"部分
Write: topics/<选题名称>/planning/books-reading-list.md
```

**为什么这么做**:
- 论文中可能提到经典理论著作或核心参考文献
- 基于论文内容推断需要补充的必读书籍
- 每轮迭代持续丰富书籍清单，但只维护一个文件

**补充来源**:
1. 论文中提到的经典理论著作
2. 论文引用的核心著作（如果摘要中提到了）
3. 基于论文内容推断的必读书籍
4. 方法论相关著作

**增量更新步骤**:
1. 读取现有 `books-reading-list.md` 文件
2. 分析 YAML 文件中的论文数据，识别需要补充的书籍
3. 在相应分类（核心理论著作/方法论著作）末尾追加新书籍
4. 更新统计信息（总书籍数）
5. 在"更新历史"部分追加本次迭代的记录
6. 更新"最后更新"时间

**书籍清单格式**:
```markdown
# 必读书籍清单

**选题**: [选题名称]
**创建时间**: [首次创建时间]
**最后更新**: [当前迭代时间]

---

## 统计信息
- **总书籍数**: X本
- **核心理论著作**: X本
- **方法论著作**: X本

---

## 核心理论著作（按重要性排序）

### [序号]. [书名]
- **作者**: [作者]
- **出版社**: [出版社]
- **出版年份**: [年份]
- **推荐理由**: [说明为什么这本著作对研究问题重要]
- **核心观点**: [书籍的核心理论贡献]
- **来源**: 迭代X（[来源说明]）

[现有书籍...]

### [新序号]. [新增书名]
- **作者**: [作者]
- **出版社**: [出版社]
- **出版年份**: [年份]
- **推荐理由**: [推荐理由]
- **核心观点**: [核心观点]
- **来源**: 迭代N（基于论文X补充）

---

## 方法论著作

[现有方法论著作...]

### [新序号]. [新增方法论书名]
- **作者**: [作者]
- **出版社**: [出版社]
- **出版年份**: [年份]
- **推荐理由**: [推荐理由]
- **核心方法**: [核心方法]
- **来源**: 迭代N（基于论文补充）

---

## 更新历史

### 迭代1（时间）
- 新增X本核心理论著作
- 基于研究问题识别

[之前的更新记录...]

### 迭代N（当前时间）
- 新增X本[类型]著作
- 基于论文[补充来源]
```

---

### 步骤3: 生成检索信息总结（⚠️ 使用脚本自动生成）

**输入**:
- `planning/temp/iter-{N}/*.yaml`（论文数据，已包含 grade 和 reason）
- `planning/search-strategy-v{N}.md`（检索策略）
- `exploration/research-proposal.md` 或 `idea-log.md`（研究背景，自动加载）

**处理**: 调用 `generate_search_summary.py`，使用 DeepSeek API 自动生成总结

**输出**: `planning/search-summary-v{N}.md`

**目的**: 为下一阶段（优化决策）提供上下文，帮助判断是否需要迭代优化。

**执行方式**:
```bash
uv run .claude/skills/search-planner/scripts/generate_search_summary.py \
  --temp-dir planning/temp/iter-${iteration} \
  --topic-dir . \
  --strategy-md planning/search-strategy-v${iteration}.md \
  --output planning/search-summary-v${iteration}.md
```

**脚本特性**:
- ✅ **自动加载研究背景**（research-proposal.md、deepening-proposal、idea-log.md）
- ✅ **基于实际论文数据生成**（不是模板填充）
- ✅ **精简输出**（统计 + 主要发现 + 研究空白）
- ✅ **不占用主任务上下文**（使用 DeepSeek API 独立处理）
- ✅ **支持大量论文**（DeepSeek 128k 上下文，100+ 篇无压力）

**总结结构**: 详细说明见 [summary-structure.md](../summary-structure.md)

**输出内容**:
1. **检索结果统计** - 原始检索数、保留数、P0/P1 分布、质量目标达成
2. **主要发现** - 理论框架覆盖、关键学者覆盖、研究主题分布、研究方法与类型
3. **研究空白** - 主题空白、方法空白、视角空白、时间/地域空白

**设计优势**:
- **职责单一**: 只负责总结，不提供建议（建议由阶段5处理）
- **数据驱动**: 所有判断基于实际论文内容，有数据支持
- **上下文感知**: 自动加载研究背景和检索策略，生成贴合选题的分析
- **高效处理**: 使用 DeepSeek API，不占用主任务上下文

## 目录结构

```
topics/<选题名称>/planning/
├── temp/iter-1/
│   └── *.yaml                          # 检索结果（仅 P0/P1，含 grade/reason）
├── books-reading-list.md              # 书籍清单（增量更新，阶段4输出）
└── search-summary-v1.md               # 检索信息总结（阶段4输出）
```

## 数据流

```
YAML 文件（含 grade/reason）
    ↓
    ├─→ books-reading-list.md (增量更新：在现有基础上追加)
    └─→ search-summary-v{N}.md (检索信息总结)
```

## 设计优势

### 1. 深入的内容分析
- 不只是简单统计数量，而是深入分析理论框架、学者覆盖、研究主题分布
- 使用表格、星级评分等可视化方式，直观展示覆盖情况
- 基于论文摘要和评估内容，梳理研究脉络和理论源流
- 新增"研究方法与类型"分析，全面把握研究特征

### 2. 高效的信息传递
- 阶段5 读取 `search-summary-v{N}.md`（已生成的总结）
- **无需重复处理 YAML**（总结已包含所有关键信息）
- 显著减少阶段5的 I/O 和解析开销

### 3. 识别论文研究空白
- 指出论文研究在主题、方法、视角上的不足
- 指出时间/地域覆盖的偏向
- 提供数据支持的空白分析（如：X%理论 vs Y%实证）
- 为下一阶段（优化决策）提供完整上下文

### 4. 职责单一
- 本阶段只负责总结和描述，不提供建议和决策
- 优化建议和决策在后续阶段处理

### 5. 书籍清单增量更新
- 阶段1生成初始书籍清单（基于研究问题识别）
- 阶段4每轮补充书籍清单（基于论文中有意思的信息）
- **单一文件管理**：每次迭代读取现有清单，在其末尾追加新书籍
- **更新历史追踪**：文件末尾保留"更新历史"记录每次迭代的追加内容
- 每轮迭代持续丰富书籍清单，最终形成完整的必读书目

## 完整示例

```bash
# ===== 阶段4: 补充书籍清单 + 生成检索信息总结 =====
# 脚本自动读取 YAML 文件，生成：
# books-reading-list.md（增量更新：在现有基础上追加新书籍）
# search-summary-v1.md（检索信息总结）

# 生成检索总结
uv run .claude/skills/search-planner/scripts/generate_search_summary.py \
  --temp-dir planning/temp/iter-1 \
  --topic-dir . \
  --strategy-md planning/search-strategy-v1.md \
  --output planning/search-summary-v1.md

# 查看生成的文件
cat topics/媒介物质性研究/planning/books-reading-list.md
cat topics/媒介物质性研究/planning/search-summary-v1.md
```

## 故障排除

### 检索总结不准确

**可能原因**:
- P0/P1 论文数量过少（< 10篇）
- 论文摘要质量不高

**解决方法**:
- 增加检索轮次
- 调整检索策略，提高相关性

## 下一步

进入 **[阶段5: 优化决策](06-optimization-decision.md)**，基于检索总结判断是否需要继续迭代。
