---
name: topic-explorer
description: 学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea提炼可操作研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持社会科学/人文学科/跨学科研究。检索方向生成会调用 search-planner，文献对话会调用 reference-library。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。
---

# 选题探索与优化

## 核心职责

从模糊 idea 提炼可操作研究问题，最终输出 `exploration/research-proposal.md`。

## 选题原则（CRAFT 框架）

所有选题必须遵循 **CRAFT 原则**，并在五阶段流程中持续验证：

### C - Clear（清晰明确）

**原则**：研究问题必须清晰、具体、无歧义

**验证标准**：
- ✅ 研究问题可以一句话表述清楚
- ✅ 核心概念有明确定义
- ✅ 研究范围边界明确

**失败案例**：
- ❌ "技术对教育的影响"（太宽泛）
- ❌ "人工智能与学习"（概念模糊）

**改进方向**：
- ✅ "移动设备使用频率与大学生论证评估能力的关系"

### R - Researchable（可研究）

**原则**：问题必须能用学术方法研究

**验证标准**：
- ✅ 有成熟的研究方法（实证/阐释）
- ✅ 数据/史料可获得
- ✅ 可证伪（实证）或可论证（阐释）

**失败案例**：
- ❌ "人类意识的本质"（超出当前研究能力）
- ❌ "教育的终极意义"（哲学思辨，非学术研究）

**改进方向**：
- ✅ 聚焦到可测量的变量或可分析的文本

### A - Actionable（可操作）

**原则**：研究问题可以转化为具体的研究操作

**验证标准**：
- ✅ 能分解为具体的子问题（RQ1, RQ2, RQ3）
- ✅ 能设计明确的研究步骤
- ✅ 能定义预期的结果形式

**失败案例**：
- ❌ "让教育变得更好"（无法操作化）
- ❌ "促进深度学习"（如何测量？）

**改进方向**：
- ✅ 定义可测量的变量或可分析的文本特征

### F - Feasible（可行）

**原则**：在现有条件下可以完成

**验证标准**：
- ✅ 时间可行（如：硕士论文1-2年，博士论文3-5年）
- ✅ 资源可及（数据库、受访者、文本）
- ✅ 技术可行（研究者掌握方法或可学习）
- ✅ 伦理可通过（如有需要）

**失败案例**：
- ❌ "中国教育30年变迁"（范围过大）
- ❌ 需要访问受限档案但未获批准

**改进方向**：
- ✅ 缩小范围或调整研究设计

### T - Theoretical（理论价值）

**原则**：研究必须有理论或实践意义

**验证标准**：
- ✅ 填补研究空白
- ✅ 修正前人研究
- ✅ 提供新视角
- ✅ 连接不同领域
- ✅ 实践应用价值

**失败案例**：
- ❌ 重复已有研究
- ❌ 纯描述性，无理论对话

**改进方向**：
- ✅ 明确与现有理论的对话关系

---

## 评估标准

### 社会科学实证研究

| 维度 | 权重 | 评估问题 |
|------|------|----------|
| **问题质量** | 30% | 是否清晰、具体、可研究？ |
| **创新性** | 25% | 是否填补空白或提供新视角？ |
| **可行性** | 25% | 时间、资源、技术是否可行？ |
| **理论价值** | 20% | 是否有理论或实践意义？ |

**PASS标准**：总分 ≥ 80分，且各维度 ≥ 60分

### 人文学科阐释研究

| 维度 | 权重 | 评估问题 |
|------|------|----------|
| **问题质量** | 25% | 是否清晰、有阐释空间？ |
| **原创性** | 30% | 是否有新的解读或论证？ |
| **可行性** | 20% | 史料/文本是否可获取？ |
| **论证深度** | 25% | 是否能深入对话？ |

**PASS标准**：总分 ≥ 75分，且各维度 ≥ 60分

---

## 原则应用时机

### 阶段1：Idea捕获（初步筛选）

**应用原则**：Quick Check（快速检查）

**检查项**：
- [ ] 问题是否清晰？（C）
- [ ] 是否可研究？（R）
- [ ] 大致范围是否可行？（F）

**输出**：如果 Quick Check 不通过，立即讨论调整方向

### 阶段4：选题优化（深度评估）

**应用原则**：Full Assessment（完整评估）

**评估维度**：
1. 问题质量（C + R）
2. 创新性/原创性（T）
3. 可行性（F）
4. 理论/论证价值（T + A）

**输出**：`optimization-notes.md` 中的四维度评估

### 阶段5：方案形成（最终验证）

**应用原则**：Final Validation（最终验证）

**验证内容**：
- [ ] 所有 CRAFT 原则是否满足？
- [ ] 评估分数是否达标？
- [ ] 是否有明确的改进计划（如有缺陷）？

**输出**：`research-proposal.md` 的"可行性"章节

---

## 项目状态检测

每次调用首先检测项目状态：

| 状态 | 识别标志 | 处理策略 |
|------|----------|----------|
| 新选题 | 无 project.json | 完整五阶段流程 |
| 结构化项目 | project.json + exploration/ | 增量优化 |
| 半结构化 | 部分文件存在 | 跳过已完成阶段 |

## 五阶段流程

| 阶段 | 执行 | 输出 | 原则应用 |
|------|------|------|----------|
| 1. Idea 捕获 | 直接执行 | `idea-log.md` | **Quick Check**（C, R, F 初步验证） |
| 2. 检索方向 | → search-planner | `search-plan-v{N}.md` | 基于初步问题 |
| 3. 文献对话 | → reference-library | `literature-matrix.md`, `research-gap.md`, `conversation-position.md` | 验证理论价值（T） |
| 4. 选题优化 | 直接执行 | `optimization-notes.md` | **Full Assessment**（完整 CRAFT 评估） |
| 5. 方案形成 | 直接执行 | `research-proposal.md` | **Final Validation**（最终验证） |

**原则遵循**：每个阶段都持续应用 CRAFT 原则，确保选题质量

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
