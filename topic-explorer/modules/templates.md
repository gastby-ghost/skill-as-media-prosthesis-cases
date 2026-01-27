# 模板使用说明

## 概述

本选题探索 skill 使用模板文件来创建各个阶段的工作文档，确保格式统一、内容完整。

---

## 模板文件位置

所有模板位于：`templates/` 目录

- `idea-log.md.template` - Idea 捕获日志
- `search-plan.md.template` - 检索方向计划
- `literature-matrix.md.template` - 文献整理矩阵
- `optimization-notes.md.template` - 选题优化记录
- `research-proposal.md.template` - 研究方案

---

## 模板使用流程

### 初始化项目时

```
用户：选题探索 [主题]

Skill: 创建项目目录...

[复制模板]
templates/project.json.template → project.json
templates/idea-log.md.template → idea-log.md

【阶段 1 开始】
```

### 进入新阶段时

```
用户：进入阶段 2

Skill: 读取阶段 2 模板...

[复制模板]
templates/search-plan.md.template → search-plan.md

【阶段 2 开始】
```

---

## 模板结构说明

### 1. idea-log.md.template

**用途**：记录 idea 捕获过程

**元数据区**（YAML front matter）：
```yaml
---
created_at: 2026-01-27T10:00:00Z
version: 1.0
stage: idea_capture
status: in_progress
---
```

**内容区**：
- 原始描述
- 关键词提炼
- 潜在矛盾/张力
- 可能的研究方向
- 初步选择

**何时复制**：阶段 1 开始时

### 2. search-plan.md.template

**用途**：记录检索方向和策略

**元数据区**：
```yaml
---
created_at: 2026-01-27T11:00:00Z
version: 1.0
stage: search_directions
status: in_progress
---
```

**内容区**：
- 检索关键词
- 检索式（多个数据库）
- 数据库列表
- 检索策略
- 素材库集成情况

**何时复制**：阶段 2 开始时

### 3. literature-matrix.md.template

**用途**：文献整理和对话

**元数据区**：
```yaml
---
created_at: 2026-01-27T12:00:00Z
updated_at: 2026-01-27T14:30:00Z
version: 1.2
stage: literature_review
status: in_progress
total_papers: 15
---
```

**内容区**：
- 统计概览
- 文献对话分析
- 文献矩阵（表格）
- 详细文献记录

**何时复制**：阶段 3 开始时

**特点**：动态更新，每次添加文献时更新 version

### 4. optimization-notes.md.template

**用途**：记录优化过程和决策

**元数据区**：
```yaml
---
created_at: 2026-01-27T13:00:00Z
updated_at: 2026-01-27T15:00:00Z
version: 1.1
stage: topic_optimization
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

**何时复制**：阶段 4 开始时

### 5. research-proposal.md.template

**用途**：最终研究方案

**元数据区**：
```yaml
---
created_at: 2026-01-27T14:00:00Z
version: 1.0
stage: final_proposal
status: completed
---
```

**内容区**：
- 基本信息
- 研究问题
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
- 附录

**何时复制**：阶段 5 开始时

**特点**：最完整的文档，可直接用于开题报告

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

### 示例 1：初始化项目

```
用户：选题探索 技术与教育

Skill: 创建项目目录...

[执行操作]
mkdir -p topics/技术与教育/
cp templates/project.json.template topics/技术与教育/project.json
cp templates/idea-log.md.template topics/技术与教育/idea-log.md

[更新元数据]
sed -i 's/created_at: TEMPLATE_TIME/created_at: 2026-01-27T10:00:00Z/' topics/技术与教育/idea-log.md

✓ 项目已初始化
✓ idea-log.md 已从模板创建

【阶段 1：Idea 捕获】
```

### 示例 2：进入新阶段

```
用户：进入阶段 2

Skill: 检查前置阶段...

✓ 阶段 1 已完成

[复制模板]
cp templates/search-plan.md.template topics/技术与教育/search-plan.md

[更新元数据]
created_at: 当前时间
version: 1.0
stage: search_directions
status: in_progress

✓ search-plan.md 已从模板创建

【阶段 2：检索方向生成】
```

### 示例 3：动态更新文档

```
用户：导入文献 /path/to/new_paper.pdf

Skill: 正在导入文献...

[添加文献到 literature-matrix.md]
[更新元数据]
version: 1.1 → 1.2
updated_at: 当前时间

[添加变更记录]
changes:
  - version: 1.2
    date: 当前时间
    change: 添加文献 "Title of Paper"
    reason: 用户新导入

✓ 文献已添加
✓ literature-matrix.md 已更新（v1.2）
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
