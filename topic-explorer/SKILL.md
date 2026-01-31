---
name: topic-explorer
description: "选题探索与优化系统。从idea出发，生成检索方向，整理文献，优化选题，形成研究方向。支持社会科学和人文研究，协作式对话，素材库集成。使用「选题探索 [想法]」「优化选题 [题目]」「检索方向 [主题]」触发。"
---

# 选题探索与优化系统

## 核心理念

**好的选题不是拍脑袋想出来的，而是从模糊的 idea 出发，通过系统的探索、检索、对话、批判，逐步打磨出来的。**

本系统提供五阶段流程：
1. **Idea 捕获** - 从模糊想法到可操作的问题
2. **检索方向生成** - 基于素材库和主题特征生成多维检索方向
3. **文献整理与对话** - 建立文献库，定位研究空白
4. **选题优化** - 协作式批判性评估
5. **研究方向形成** - 输出结构化研究方案

**适用场景**：
- 社会科学实证研究（需要可证伪假设）
- 人文学科阐释研究（需要有力论点）
- 跨学科选题（需要明确学科对话位置）

---

## 快速导航

### 📚 模块索引

**阶段模块** (按需读取)
- `modules/idea-capture.md` - Idea 捕获与初步提炼
- `modules/search-directions.md` - 检索方向生成
- `modules/literature-review.md` - 文献整理与定位
- `modules/topic-optimization.md` - 选题优化与批判
- `modules/final-proposal.md` - 研究方案形成

**共用模块** (按需读取)
- `modules/collaborative-interaction.md` - 协作式交互原则
- `modules/material-integration.md` - 素材库集成
- `modules/templates.md` - 模板使用说明

---

## 触发命令

### 初始化选题探索

```bash
# 从 idea 开始
选题探索 [初步想法]
开始选题 [感兴趣的主题]

# 优化已有题目
优化选题 [已有题目]
选题评估 [题目]

# 生成检索方向
检索方向 [主题]
搜索建议 [关键词]

# 文献整理
导入文献 /path/to/paper.pdf
整理文献
分析文献 /path/to/paper.pdf

# 查看进度
选题状态
继续选题
```

---

## 项目结构

```
topics/{选题主题}/
├── project.json              # 选题状态管理
├── idea-log.md               # Idea 捕获日志
├── search-plan.md            # 检索方向与策略
├── literature-matrix.md      # 文献整理矩阵
├── optimization-notes.md     # 选题优化记录
├── research-proposal.md      # 最终研究方案
├── assets/                   # 支持材料
│   ├── imported/             # 导入的文献
│   └── notes/               # 阅读笔记
└── versions/                 # 版本历史
```

---

## 五阶段流程概览

### 阶段 1：Idea 捕获

**目标**：从模糊想法到可操作的初步问题

**输入**：用户感兴趣的现象、矛盾、问题
**输出**：`idea-log.md`（包含初步描述、兴趣点、潜在方向）

**对话引导**：
1. 让用户自由描述感兴趣的现象/问题
2. 引导提炼关键词和核心矛盾
3. 提供多种方向（实证/阐释/批判/应用）

详见：`modules/idea-capture.md`

---

### 阶段 2：检索方向生成

**目标**：生成多维度检索方向，避免遗漏

**输入**：Idea log、素材库（如有）
**输出**：`search-plan.md`（包含检索关键词、数据库、策略）

**三个维度**：
1. **理论维度**：相关理论框架、概念
2. **方法维度**：类似研究使用的方法
3. **实证维度**：相关案例、数据源

**协作交互**：
- A. 基于素材库自动生成（如有）
- B. 基于主题特征手动建议
- C. 用户主导 + AI 批判

详见：`modules/search-directions.md`

---

### 阶段 3：文献整理与对话

**目标**：建立有序的文献库，定位研究空白

**输入**：检索到的文献
**输出**：`literature-matrix.md`（带功能标签的文献表）

**文献功能标签**：
- 🔵 **支持型**：支持你的假设/论点
- 🔴 **反对型**：与你的观点对立
- 🟡 **方法型**：提供可借鉴的方法
- 🟢 **定义型**：提供概念定义和框架
- ⚪ **空白型**：指出未被研究的问题

详见：`modules/literature-review.md`

---

### 阶段 4：选题优化

**目标**：通过批判性对话，打磨选题

**输入**：Idea log、文献矩阵
**输出**：`optimization-notes.md`（包含优化建议、决策记录）

**优化维度**：
1. **理论/实践意义**：是否填补空白、修正前人、提供新视角
2. **可行性**：数据可获得性、时间成本、技术难度
3. **创新性**：是否真正有新贡献
4. **清晰度**：问题是否具体、可辩论

**批判性问题**：
- "你的选题与 X 研究（文献A）的区别是什么？"
- "如果出现反面证据（文献B），你的论点如何回应？"
- "这个题目是否太大？能否缩小到具体案例/时期？"

详见：`modules/topic-optimization.md`

---

### 阶段 5：研究方向形成

**目标**：输出结构化的研究方案

**输入**：前面所有阶段的产物
**输出**：`research-proposal.md`（可直接用于开题报告）

**方案结构**：
1. **研究问题（RQ）**：清晰、具体的问题陈述
2. **论点/假设**：社会科学用假设，人文学科用论点
3. **研究意义**：理论/实践贡献
4. **文献对话位置**：与现有研究的关系
5. **研究设计概要**：方法、数据、预期结果
6. **所需材料清单**：需要收集的文献/数据

详见：`modules/final-proposal.md`

---

## 协作式交互原则

### 核心原则

**提供选项，而非单向提问**

❌ 不好的交互：
```
Skill: 你的研究问题是什么？
User: [被迫回答]
```

✅ 好的交互：
```
Skill: 你希望如何确定研究问题？

A. 让我基于你的 idea 快速给出 3-5 个可能方向
   → 头脑风暴式，快速迭代

B. 让我先在你的素材库中检索，基于具体文献给出建议
   → 严谨分析，引用具体材料

C. 你已经想好了，直接告诉我，我来批判性地评估
   → 你主导，我提供批判

你的选择？
```

### 三选项模式（A/B/C）

每个阶段都提供 A/B/C 三选项：

**A. AI 建议主导**
- 适合：用户刚开始探索，没有明确想法
- 特点：快速、多选项、不需要太严谨

**B. AI 检索/分析主导**
- 适合：有素材库，需要严谨分析
- 特点：基于具体材料，引用原文

**C. 用户主导**
- 适合：用户已有明确想法
- 特点：用户提供内容，AI 批判性评估

详见：`modules/collaborative-interaction.md`

---

## 素材库集成

本 skill 可与现有素材库系统集成：

```bash
# 如果已有 reference-library skill 的素材库
导入素材 /path/to/folder/*.pdf
→ 自动建立索引
→ 检索方向阶段可直接使用

# 也可以在本 skill 中导入文献
导入文献 /path/to/paper.pdf
→ 自动分析并添加到 literature-matrix.md
```

详见：`modules/material-integration.md`

---

## 工作流程

### 完整流程示例

```
用户：选题探索 技术对教育的影响

Skill:【阶段 1：Idea 捕获】
     让我们先把你感兴趣的现象描述清楚。

     你观察到什么现象或问题？

     A. 自由描述
     B. 从素材库中选择（如有）
     C. 提供已有的初步想法

User: A。我注意到学校买了大量 iPad，但学生批判性思维并没有提升

Skill: 很好。这是一个有趣的观察。
     让我记录到 idea-log.md...

     基于你的描述，我提炼出几个关键词：
     - 技术整合（technology integration）
     - 教育技术工具（educational technology tools）
     - 批判性思维（critical thinking）
     - 技术决定论（technological determinism）

     你希望如何生成检索方向？

     A. 基于这些关键词自动生成检索方向
     B. 先建立素材库，然后基于素材库生成
     C. 你有特定的数据库或检索策略

[... 继续阶段 2-5 ...]
```

### 跳跃式工作

支持用户随时跳转到任何阶段：

```bash
用户：优化选题 技术垄断与教育

Skill: 读取 idea-log.md 和 literature-matrix.md...
     【阶段 4：选题优化】

     我看到你的初步想法是"技术垄断对教育的影响"。
     让我们进行批判性评估...

     理论意义检查：
     ⚠️ "技术垄断"概念较宽泛，建议缩小到具体机制（如：
        - 信息茧房效应
        - 注意力经济
        - 算法偏见）

     你希望如何调整？

     A. 聚焦到"注意力经济对课堂讨论的影响"
     B. 聚焦到"算法偏见对教育公平的影响"
     C. 保持原题，但需要更强的论证

[...]
```

---

## 状态管理

### project.json 结构

```json
{
  "topic_id": "unique-id",
  "title": "选题标题",
  "created_at": "2026-01-27T10:00:00Z",
  "current_stage": 3,
  "stages": {
    "idea_capture": {
      "status": "completed",
      "keywords": ["技术", "教育", "批判性思维"],
      "initial_observations": ["学校买iPad但思维没提升"]
    },
    "search_directions": {
      "status": "completed",
      "databases": ["Google Scholar", "JSTOR"],
      "search_terms": {...}
    },
    "literature_review": {
      "status": "in_progress",
      "papers_imported": 12,
      "papers_analyzed": 8
    }
  }
}
```

---

## 使用指南

### 对于实现者

**初始化时**：
1. 读取本文件（SKILL.md）
2. 读取 `modules/collaborative-interaction.md`（协作交互原则）
3. 读取 `modules/material-integration.md`（素材库集成）
4. 创建项目结构

**进入新阶段时**：
1. 读取对应的模块文件（`modules/{stage-name}.md`）
2. 验证前置阶段状态
3. 按照模块概览执行任务
4. 更新 project.json

### 复查清单

各阶段复查清单已内置在对应的模块文件末尾。

---

## 模板文件索引

所有模板位于 `templates/` 目录：

- `idea-log.md.template` - Idea 捕获日志
- `search-plan.md.template` - 检索方向计划
- `literature-matrix.md.template` - 文献整理矩阵
- `optimization-notes.md.template` - 优化记录
- `research-proposal.md.template` - 研究方案

详见：`modules/templates.md`

---

## 注意事项

### 对话流程
- **协作优先**：始终提供 A/B/C 选项
- **批判性思维**：AI 给出建议时必须包含自我批判
- **鼓励迭代**：随时可以回退修改

### 学术规范
- **社会科学**：强调可证伪性、数据可获得性
- **人文学科**：强调解释力、史料批判
- **跨学科**：明确学科对话位置

### 文件管理
- 只在 `topics/` 目录下工作
- 保持 project.json 与实际文件状态同步
- 从模板创建文件，保留元数据区

---

## 相关文档

- [接口格式定义](../shared/interfaces.md) - 所有接口文件的详细格式定义
- [工作流程示例](../shared/workflow-examples.md) - 完整的工作流程示例，包括线性流程、非线性迭代、灵活衔接和跳跃式流程
- [研究层 skills](../) - 研究层 skills 目录
  - [search-planner](../search-planner/) - 检索方向规划 skill
  - [research-designer](../research-designer/) - 研究设计 skill
  - [research-iterator](../research-iterator/) - 迭代优化 skill
- [输出层 skills](../) - 输出层 skills 目录
  - [paper-writing-sop](../paper-writing-sop/) - 社会科学论文写作 skill
  - [humanities-paper-writing-sop](../humanities-paper-writing-sop/) - 人文学科论文写作 skill
