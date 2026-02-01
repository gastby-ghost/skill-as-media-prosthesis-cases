# 模板使用说明

## 概述

本选题探索 skill 使用模板文件来创建工作文档，确保格式统一、内容完整。

## 架构说明

根据三层分离架构，topic-explorer 作为**研究层协调器**：
- ✅ **管理自己的模板**：idea-log、optimization-notes、research-proposal、.growth/ 历史文件
- 🔄 **调用其他 skills**：search-planner、literature-dialogue 生成各自的输出

---

## 模板文件位置

所有模板位于：`templates/` 目录

### topic-explorer 管理的模板

- `project.json.template` - 项目配置文件
- `idea-log.md.template` - Idea 捕获日志
- `optimization-notes.md.template` - 选题优化记录
- `research-proposal.md.template` - 研究方案（最终输出）
- `timeline.md.template` - 项目时间线（.growth/）
- `epoch-template.md.template` - 时代记录模板（.growth/）
- `mutation-template.md.template` - 变更记录模板（.growth/）

### 其他 skills 管理的模板

以下文件不由 topic-explorer 管理，而是由相应的 skills 生成：

- `search-plan-v{N}.md` - 由 `search-planner` skill 生成
- `literature-matrix.md` - 由 `literature-dialogue` skill 生成
- `research-gap.md` - 由 `literature-dialogue` skill 生成
- `conversation-position.md` - 由 `literature-dialogue` skill 生成

---

## 模板使用流程

### 初始化项目时

```
用户：选题探索 [主题]

Skill: 【检测项目状态】
     检测结果：新选题

     【正在初始化...】
     ✓ 创建目录：topics/{选题}/
     ✓ 初始化 .growth/ 文件夹

[复制模板]
templates/project.json.template → project.json
templates/idea-log.md.template → exploration/idea-log.md
templates/timeline.md.template → .growth/timeline.md

【添加时间线记录】
2026-02-01T10:00:00Z | 选题创建 | exploration | 从模糊idea出发 | exploration/idea-log.md

【阶段 1：Idea 捕获】
```

### 调用其他 skills 时

```
用户：生成检索方向

Skill: 【准备调用 search-planner】

     【上下文准备】
     - 选题标题：移动设备使用与论证评估能力
     - 关键词：移动设备、论证评估、注意力分散
     - 研究空白：缺乏高等教育语境下的实证研究

     【正在调用 search-planner skill...】

     search-planner: [生成检索方向]

     ✓ planning/search-plan-v1.md 已生成（由 search-planner skill）
     ✓ timeline 已添加记录
```

---

## 模板结构说明

### 1. project.json.template

**用途**：项目配置文件，记录项目状态和元信息

**位置**：`topics/{选题}/project.json`

**关键字段**：
```json
{
  "title": "选题标题",
  "created_at": "2026-02-01T10:00:00Z",
  "current_stage": "exploration",
  "current_epoch": 1,
  "current_mutation": 0,
  "growth_initialized": true,
  "growth": {
    "timeline_entries": 1,
    "epochs_created": ["epoch-001-exploration"],
    "mutations_created": [],
    "last_mutation_number": 0
  }
}
```

### 2. idea-log.md.template

**用途**：记录 idea 捕获过程

**位置**：`topics/{选题}/exploration/idea-log.md`

**元数据区**（YAML front matter）：
```yaml
---
created_at: 2026-02-01T10:00:00Z
version: 1.0
stage: exploration
status: in_progress
---
```

**内容区**：
- 原始描述
- 关键词提炼
- 潜在矛盾/张力
- 可能的研究方向

**何时使用**：选题初始化时创建

### 3. optimization-notes.md.template

**用途**：记录优化过程和决策

**位置**：`topics/{选题}/exploration/optimization-notes.md`

**元数据区**：
```yaml
---
created_at: 2026-02-01T13:00:00Z
updated_at: 2026-02-01T15:00:00Z
version: 1.1
stage: exploration
status: in_progress
---
```

**内容区**：
- 原始选题
- 四维度评估
- 优化方案
- 最终决策
- 文献对话位置
- 风险与缓解

**何时使用**：选题优化阶段创建或更新

### 4. research-proposal.md.template

**用途**：最终研究方案（topic-explorer 的核心输出）

**位置**：`topics/{选题}/exploration/research-proposal.md`

**元数据区**（完整的 YAML Front Matter）：
```yaml
---
title: "选题标题"
version: 1.0
created: "TEMPLATE_TIME"
modified: "TEMPLATE_TIME"
author: "研究者姓名"
stage: exploration
status: in_progress
depends_on:
  - "../planning/literature-matrix.md"
  - "exploration/idea-log.md"
changelog:
  - version: 1.0
    date: "TEMPLATE_TIME"
    description: "初始研究方案"
lineage:
  - epoch-001
  - current
---
```

**内容区**：
- 基本信息
- 研究问题（RQ）
- 假设/论点
- 研究意义
- 文献综述
- 研究设计
- 预期结果
- 伦理考虑
- 可行性与局限
- 所需资源
- 时间表
- 参考文献

**特点**：
- 最完整的文档，可直接用于开题报告
- 支持版本管理（小版本/大版本递增）
- 完整的依赖追踪（depends_on）
- 演化历史（lineage）

### 5. timeline.md.template

**用途**：项目时间线，记录所有关键事件

**位置**：`topics/{选题}/.growth/timeline.md`

**结构**：
```markdown
# Timeline: 项目时间线

| 时间戳 | 事件 | 阶段 | 详细说明 | 关联文件 |
|--------|------|------|----------|----------|
| TEMPLATE_TIME | 选题创建 | exploration | 从模糊idea出发 | exploration/idea-log.md |
```

**何时使用**：
- 初始化时创建
- 每次重要事件后自动更新（调用其他 skills、创建 mutation、完成 epoch）

### 6. epoch-template.md.template

**用途**：时代记录，标记项目的重大阶段完成

**位置**：`topics/{选题}/.growth/epochs/epoch-{编号}-{阶段}.md`

**结构**：
```markdown
# Epoch {{EPOCH_NUMBER}}: {{STAGE}} 阶段

**时间范围**: {{TIME_RANGE}}
**阶段**: {{STAGE}}
**版本**: research-proposal.md v{{VERSION}}

## 完成的工作
- [{{WORK_ITEMS}}]

## 产出文件
- [{{OUTPUT_FILES}}]

## 遗留问题
- [{{ISSUES}}]
```

**何时使用**：完成一个重要阶段时创建

### 7. mutation-template.md.template

**用途**：变更记录，记录重要的项目调整（如研究问题修订）

**位置**：`topics/{选题}/.growth/mutations/mutation-{编号}.md`

**结构**：
```markdown
# Mutation {{MUTATION_NUMBER}}: {{TYPE}}

**时间**: {{TIMESTAMP}}
**类型**: {{TYPE}} (major/minor)
**版本变更**: v{{OLD_VERSION}} → v{{NEW_VERSION}}

## 变更原因
{{REASON}}

## 变更内容
{{CHANGES}}

## 影响分析
{{IMPACT}}
```

**何时使用**：
- 研究问题重大调整时
- 研究设计重大变更时
- 其他需要大版本号递增的变更

---

## 模板使用原则

### 1. 必须从模板创建

❌ **错误**：手动创建文件
```
用户：我想创建一个 idea-log.md
Skill: 好，直接创建空文件...
```

✅ **正确**：从模板复制
```
用户：我想创建一个 idea-log.md
Skill: 好的，从模板创建...

[复制 templates/idea-log.md.template → idea-log.md]
[更新元数据区的时间戳和版本]
```

### 2. 保留元数据区

所有模板都包含 YAML front matter（元数据区），必须保留：

```yaml
---
created_at: 2026-01-27T10:00:00Z
version: 1.0
stage: idea_capture
status: in_progress
---
```

**作用**：
- 追踪创建时间
- 版本控制
- 阶段识别
- 状态管理

**更新规则**：
- `created_at`：创建时设置，之后不变
- `updated_at`：每次重大更新时修改
- `version`：每次重大更新时递增（1.0 → 1.1 → 1.2...）
- `stage`：阶段标识，不变
- `status`：in_progress → completed

### 3. 版本历史记录

在元数据区之后，可以添加版本历史：

```yaml
---
version: 1.2
updated_at: 2026-01-27T15:00:00Z
changes:
  - version: 1.2
    date: 2026-01-27T15:00:00Z
    change: 从宽泛题目缩小到具体题目
    reason: 选题优化阶段的建议
  - version: 1.1
    date: 2026-01-27T12:00:00Z
    change: 添加混合方法设计
    reason: 文献综述发现混合方法研究较少
---
```

---

## 实际使用示例

### 示例 1：初始化项目（新架构）

```
用户：选题探索 技术与教育

Skill: 【检测项目状态】
     检测结果：新选题
     → 需要创建项目目录结构
     → 初始化 .growth/ 文件夹

     【正在初始化...】

[执行操作]
mkdir -p topics/技术与教育/{exploration,planning,design,execution,output,assets/material_cards,.growth/{epochs,mutations}}
cp templates/project.json.template topics/技术与教育/project.json
cp templates/idea-log.md.template topics/技术与教育/exploration/idea-log.md
cp templates/timeline.md.template topics/技术与教育/.growth/timeline.md

[更新元数据]
sed -i 's/TEMPLATE_TIME/2026-02-01T10:00:00Z/' topics/技术与教育/.growth/timeline.md

[更新 project.json]
{
  "title": "技术与教育",
  "created_at": "2026-02-01T10:00:00Z",
  "current_stage": "exploration",
  "growth_initialized": true
}

✓ 项目已初始化
✓ idea-log.md 已从模板创建
✓ timeline.md 已初始化

【添加时间线记录】
2026-02-01T10:00:00Z | 选题创建 | exploration | 从模糊idea出发 | exploration/idea-log.md

【阶段 1：Idea 捕获】
```

### 示例 2：调用其他 skills

```
用户：生成检索方向

Skill: 【上下文加载】
     正在按优先级加载项目上下文...
     ✓ exploration/idea-log.md
     ✓ .growth/timeline.md

     【准备调用 search-planner skill】

[准备调用参数]
{
  "topic_title": "技术与教育",
  "keywords": ["教育技术", "批判性思维", "学习成果"],
  "current_stage": "exploration",
  "material_cards_count": 0,
  "previous_searches": []
}

[调用 search-planner skill]
search-planner: [生成检索方向]

✓ planning/search-plan-v1.md 已生成（由 search-planner skill）
✓ 验证：文件格式正确，内容完整
✓ project.json 已更新
✓ timeline 已添加记录：
  2026-02-01T11:00:00Z | 检索方向生成 | planning | 调用 search-planner | planning/search-plan-v1.md
```

### 示例 3：创建 mutation

```
用户：修订研究问题

Skill: 【读取现有研究方案】
     标题：移动设备使用对论证评估能力的影响
     研究问题：RQ1: 移动设备使用频率与论证评估能力是否呈负相关？

     【创建 mutation 记录】

[执行操作]
cp templates/mutation-template.md.template topics/技术与教育/.growth/mutations/mutation-001.md

[填写 mutation 内容]
# Mutation 1: major

**时间**: 2026-03-15T10:00:00Z
**类型**: major
**版本变更**: v2.0 → v3.0

## 变更原因
初步数据显示使用类型比使用时长更重要

## 变更内容
研究问题从"使用频率的影响"修订为"使用类型的差异化影响"

## 影响分析
需要重新设计问卷，增加使用类型测量

✓ mutation-001.md 已创建
✓ research-proposal.md 版本更新：v2.0 → v3.0
✓ timeline 已添加记录
✓ 创建 epoch-004-execution
```

---

## 注意事项

### 模板完整性

- ✅ **必须保留**元数据区（YAML front matter）
- ✅ **必须保留**模板结构（标题、章节）
- ✅ **必须更新**时间戳和版本号
- ❌ **不要删除**模板中的占位符说明（如 `[...]`）

### 模板定制

用户可以根据需要定制模板：

```
用户：我想自定义 research-proposal 模板

Skill: 你可以编辑 templates/research-proposal.md.template

     定制后的模板将用于所有新项目。

     要定制当前项目的文档，直接编辑项目文件即可：
     topics/{主题}/research-proposal.md

     你希望：

     A. 编辑全局模板（影响所有新项目）
     B. 编辑当前项目文档
     C. 先看看模板结构
```

### 模板更新

当 skill 更新时，模板可能也会更新。如何处理？

```
Skill: 检测到新版本的模板文件。

     当前项目使用旧模板（v1.0）
     新模板版本：v1.1

     变更：
     - 添加了"伦理考虑"章节
     - 调整了"研究意义"结构

     你希望：

     A. 更新当前项目文档（保留你的内容，添加新章节）
     B. 保持当前文档
     C. 先看看变更内容
```
