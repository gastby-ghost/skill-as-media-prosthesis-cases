---
name: topic-explorer
description: 学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea提炼可操作研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持社会科学/人文学科/跨学科研究。检索方向生成会调用 search-planner，文献对话会调用 reference-library。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。
---

# 选题探索与优化

## 核心职责

从模糊 idea 提炼可操作研究问题，最终输出 `exploration/research-proposal.md`。

## 项目状态检测

每次调用首先检测项目状态：

| 状态 | 识别标志 | 处理策略 |
|------|----------|----------|
| 新选题 | 无 project.json | 完整五阶段流程 |
| 结构化项目 | project.json + exploration/ | 增量优化 |
| 半结构化 | 部分文件存在 | 跳过已完成阶段 |

## 五阶段流程

| 阶段 | 执行 | 输出 |
|------|------|------|
| 1. Idea 捕获 | 直接执行 | `idea-log.md` |
| 2. 检索方向 | → search-planner | `search-plan-v{N}.md` |
| 3. 文献对话 | → reference-library | `literature-matrix.md`, `research-gap.md`, `conversation-position.md` |
| 4. 选题优化 | 直接执行 | `optimization-notes.md` |
| 5. 方案形成 | 直接执行 | `research-proposal.md` |

## 触发命令

```
选题探索 [想法]        # 完整流程
优化选题 [题目]        # 聚焦阶段4
继续选题 / 选题状态    # 续接现有项目
检索方向 [主题]        # 调用 search-planner
文献对话 [选题]        # 调用 reference-library
```

## 快速开始（3步完成）

1. **触发选题探索** - 使用 `选题探索 [你的想法]` 命令开始
2. **协作式讨论** - 通过 A/B/C 模式进行选题优化
3. **生成研究方案** - 完成五阶段流程，获得 `exploration/research-proposal.md`

## 断点续传机制

### 核心原理

讨论可能在任何阶段中断，系统通过「讨论进度追踪」区块记录进度，实现无缝续接。

### 进度追踪点

| 文件 | 追踪内容 |
|------|----------|
| `project.json` | `discussion_progress` 字段：当前阶段、已完成项、待讨论项、待澄清问题 |
| `idea-log.md` | 阶段 1 的子阶段进度：概念提炼、矛盾分析、方向探索 |
| `optimization-notes.md` | 阶段 4 的子阶段进度：四维度评估、优化方案比较 |

### 续接流程

```
用户: 继续选题

【检测】→ 读取 idea-log.md / optimization-notes.md 的「讨论进度追踪」
        → 读取 project.json 的 discussion_progress

【定位】→ 找到「待讨论项」列表
        → 显示「上次讨论摘要」

【恢复】→ 从「当前讨论点」继续
        → 先处理「待澄清问题」
        → 再完成「待讨论项」

【更新】→ 讨论后更新「已完成项」和「待讨论项」
        → 记录「关键共识」和「用户决策」
        → 更新 project.json 的 discussion_progress
```

### 续接提示语

系统恢复讨论时，应向用户展示：

```
【断点续传】上次讨论到「[阶段名称]」，摘要：
- 讨论内容：[...]
- 已完成：[已完成项 1, 已完成项 2]
- 待继续：[待讨论项]

准备继续：...
```

### 触发续接场景

| 命令 | 适用情况 |
|------|----------|
| `继续选题` | 从上次中断处继续讨论 |
| `选题状态` | 查看当前进度，不继续讨论 |
| `继续 [具体环节]` | 跳转到特定环节继续 |

## 上下文加载（按优先级）

1. `exploration/research-proposal.md` - 现有方案
2. `exploration/idea-log.md` - 想法记录（含讨论进度追踪）
3. `exploration/optimization-notes.md` - 优化记录（含讨论进度追踪）
4. `literature/literature-matrix.md` - 文献矩阵
5. `literature/research-gap.md` - 研究空白
6. `literature/conversation-position.md` - 对话位置
7. `design/research-plan.md` - 研究设计
8. `execution/iteration-history.md` - 迭代历史
9. `.growth/timeline.md` - 时间线
10. `project.json` - 项目元数据（含 discussion_progress）

## 协作式交互

| 模式 | 说明 |
|------|------|
| A | AI 建议主导 - 快速头脑风暴 |
| B | AI 分析主导 - 基于素材库严谨分析 |
| C | 用户主导 - 用户提出，AI 批判 |

## 项目结构

```
topics/{选题}/
├── project.json              # 项目元数据
├── .growth/timeline.md       # 时间线
├── exploration/              # 选题探索
│   ├── research-proposal.md  # 研究方案 ⭐
│   ├── idea-log.md           # Idea 捕获
│   └── optimization-notes.md # 优化记录
├── literature/               # 文献对话
│   ├── literature-matrix.md  # 文献矩阵
│   ├── research-gap.md       # 研究空白
│   └── conversation-position.md # 对话位置
├── design/                   # 研究设计
├── execution/                # 研究执行
└── assets/                   # 支持材料
```

## 工作流示例

```
用户: 选题探索 技术对教育的影响

【状态检测】→ 新选题
【阶段1】→ 输出 idea-log.md

用户: A
【阶段2】→ 调用 search-planner → search-plan.md

【阶段3】→ 调用 reference-library → literature-matrix.md, research-gap.md, conversation-position.md

用户: 继续选题
【断点续传】→ 读取「讨论进度追踪」，定位到「四维度评估」
        → 显示：上次讨论到「可行性评估」，已完成 2.1，待继续 2.2
        → 继续分析风险因素

【阶段4】→ 优化选题 → optimization-notes.md
【阶段5】→ 形成方案 → research-proposal.md
```

## 协作 Skills

- **输入**: reference-library → 文献对话分析
- **调用**: search-planner (阶段2)、reference-library (阶段3)
- **输出**: research-designer → 研究设计

## 输出文件职责划分

**核心原则**：topic-explorer 负责"为什么做"，research-designer 负责"怎么做"

### exploration/research-proposal.md（本技能输出）

**定位**：选题方案（为什么做这个研究）

**包含内容**：
- ✅ 研究问题（为什么重要）
- ✅ 研究假设/论点
- ✅ 研究意义（理论+实践）
- ✅ 文献综述
- ✅ **研究思路**（简要方法框架）
- ✅ 预期结果
- ✅ 可行性与局限

**不包含**：
- ❌ 详细研究设计（样本规模、工具设计、分析细节）
- ❌ 详细时间线
- ❌ 版本控制

### design/research-plan.md（research-designer 输出）

**定位**：执行计划（如何具体实施）

**包含内容**：
- ✅ **详细研究设计**
- ✅ 变量设计/论证结构
- ✅ 数据来源/史料
- ✅ 分析策略（详细）
- ✅ 详细时间线
- ✅ 版本控制

**协作流程**：
```
topic-explorer (生成 research-proposal.md)
    ↓ 包含：研究问题 + 简要思路
research-designer (基于 proposal 生成 research-plan.md)
    ↓ 生成：详细研究设计
用户执行研究
```

## 阶段详细文档

| 阶段 | 参考文档 |
|------|----------|
| 项目状态检测 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 五阶段流程 | [references/examples.md](references/examples.md) |
| 断点续传机制 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 协作式交互 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 输出模板 | [references/templates.md](references/templates.md) |

## 适用领域

- 社会科学: 实证研究，可证伪假设
- 人文学科: 阐释研究，有力论点
- 跨学科: 明确学科对话位置

## 参考文档

- 协作交互模式: [interaction-patterns.md](references/interaction-patterns.md)
- 模板索引: [templates.md](references/templates.md)
