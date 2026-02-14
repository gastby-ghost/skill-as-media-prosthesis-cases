---
name: topic-explorer
description: 学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea协作探索为有价值的研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持所有学科：自然科学、工程技术、社会科学、人文学科及其跨学科研究。⚠️ 核心理念：研究初始阶段依赖好的直觉，而非论文检索。AI作为协作思考者帮助用户发掘idea的最大价值。检索方向生成会调用 search-planner，文献对话会调用 reference-library。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。
---

# 选题探索与优化

## 核心职责

**协作探索**如何让研究最有价值，最终输出 `exploration/research-proposal.md`。

**核心理念**：研究初始阶段依赖**好的直觉**，而非论文。论文是后续验证工具，不是初始判断依据。

**AI角色**：协作思考者，通过深度讨论帮助用户：
1. 发掘idea的最大研究价值
2. 探索不同的研究路径和角度
3. 诊断问题并提供改进方向
4. 只在充分探索后仍无价值时，才建议放弃

## 学科范围

本系统支持**所有学科类型**，应用相应的选题原则框架：

| 学科类型 | 原则框架 | 核心特征 |
|----------|----------|----------|
| **自然科学** | SCIENTIFIC | 假设驱动、可证伪、实验可重复 |
| **工程技术** | PRACTICAL | 问题导向、技术可行、应用价值 |
| **社会科学** | SCHOLAR（实证） | 理论对话、实证可检验 |
| **人文学科** | SCHOLAR（阐释） | 文本对话、阐释深度 |
| **跨学科** | 混合框架 | 主学科框架 + 辅助学科框架 |

**详细原则**：完整的选题原则、验证标准、失败案例，见 [references/principles.md](references/principles.md)

## 项目状态检测

### 检测逻辑（基于文件系统）

每次调用首先检测项目状态，**以文件系统实际存在为准**，而非仅依赖 project.json：

| 状态 | 识别标志（文件系统检测） | 处理策略 |
|------|----------|----------|
| 新选题 | 无 project.json | 创建项目目录，初始化 project.json |
| **阶段1完成** | **有 `exploration/idea-log.md` + 通过严格筛选评估** | **询问是否进入阶段2（检索方向）** |
| 阶段2完成 | 有 `planning/search-strategy-v{N}.md` | 进入阶段3（文献对话） |
| **阶段3完成** | **有 `literature/` 三个输出文件** | **进入阶段4（选题优化）** |
| 阶段4完成 | 有 `exploration/optimization-notes.md` | 进入阶段5（方案形成） |
| 阶段5完成 | 有 `exploration/research-proposal.md` | 选题完成，可进入 research-designer |

### 关键：阶段1完成检测

**阶段1（Idea 严格筛选）完成标志**：
- ✅ `exploration/idea-log.md` 存在
- ✅ 通过 Full Assessment 评估（总分 ≥ 75，各维度 ≥ 70）
- ✅ 有明确的研究问题/假设/论点
- ✅ 记录了筛选过程的批判性讨论

**如果 idea 未通过评估**：
- ❌ **不允许进入阶段2**
- ✅ 必须在 `exploration/idea-log.md` 中记录：
  - 否定理由（具体到评估维度）
  - 改进建议（引导用户完善或放弃）
  - 用户决定（完善后重评 / 放弃此想法）

### 关键：文献对话完成检测

**阶段3（文献对话）完成标志**：
- ✅ `literature/literature-matrix.md` 存在
- ✅ `literature/research-gap.md` 存在
- ✅ `literature/conversation-position.md` 存在

**如果三个文件都存在** → 自动跳过文献对话，直接进入选题优化阶段

**详细说明**：状态检测的伪代码逻辑见 [references/project-state-detection.md](references/project-state-detection.md)

## 五阶段流程

| 阶段 | 执行 | 输出 | 原则应用 |
|------|------|------|----------|
| 1. Idea **协作探索** | **深度讨论 + 价值最大化** | `exploration/idea-log.md` | **Full Assessment（诊断与提升）** |
| 2. 检索方向 | → search-planner | `search-strategy-v{N}.md` | 基于有价值的研究问题 |
| 3. 文献对话 | → reference-library | `literature-matrix.md`, `research-gap.md`, `conversation-position.md` | 验证理论价值/创新性 |
| 4. 选题优化 | **协作式讨论** | `exploration/optimization-notes.md` | Full Assessment（诊断与提升） |
| 5. 方案形成 | 协作式讨论 | `exploration/research-proposal.md` | Final Validation（最终验证） |

**⚠️ 核心原则：研究初始阶段依赖好的直觉，而非论文**

这意味着：
- 阶段1（协作探索）**不依赖论文检索**
- **AI是协作思考者**，不是评估者或否定者
- Full Assessment 用于**诊断和提升**，不是评判
- 重点在**"如何让这个idea更有价值"**
- 只在充分探索后仍无价值时，才建议放弃
- 只到找到有价值的方向，才推荐检索

**⚠️ 重要依赖关系**：
- **阶段5依赖阶段4**：必须先完成选题优化（`exploration/optimization-notes.md`），才能生成方案（`exploration/research-proposal.md`）
- **检测逻辑**：见 [references/project-state-detection.md](references/project-state-detection.md)

**防止跳过选题优化**：
- 如果检测到有 `literature/` 输出但无 `exploration/optimization-notes.md`，提示：*"检测到文献对话已完成，建议先进行选题优化（阶段4），再生成方案（阶段5）"*
- 不允许直接从阶段3跳到阶段5

**阶段1完成标准**：
- 通过充分协作讨论，找到有研究价值的方向
- Full Assessment 诊断达到合理水平（不必是完美分数，但要有明确的价值）
- 在 `exploration/idea-log.md` 中记录探索过程和最终决定

**关于放弃**：
- 只在充分探索多个角度、尝试各种改进方向后，仍无法找到有价值的研究路径时，才建议放弃
- 放弃是**最后的手段**，不是首选
- 放弃前应记录探索历程，说明为什么这个idea无法转化为有价值的研究

---

### 阶段1：Idea 协作探索（深度讨论 + 价值最大化）

**⚠️ 核心理念：研究初始阶段依赖好的直觉，而非论文**

这一阶段的目标是：**通过协作讨论，探索如何让研究最有价值**。

**AI角色**：协作思考者，而不是评估者

**交互模式**：A/B/C 三选项
- **A. AI 探索主导**：基于你的 idea，主动探索多个可能的研究路径和角度
- **B. AI 诊断主导**：使用 Full Assessment 诊断idea的潜力，识别价值提升空间
- **C. 用户主导 + AI 协作**：你提出想法，AI 帮助深化和拓展

**评估工具**（Full Assessment，见 [references/principles.md](references/principles.md)）：

| 学科类型 | 评估维度 | 参考标准 |
|----------|----------|----------|
| **自然科学** | 科学问题质量(25%)、创新性(30%)、可行性(25%)、理论价值(20%) | 总分≥75，各维度≥70 |
| **工程技术** | 问题重要性(20%)、技术创新性(30%)、技术可行性(25%)、应用价值(25%) | 总分≥75，各维度≥70 |
| **社会科学** | 问题质量(30%)、创新性(25%)、可行性(25%)、理论价值(20%) | 总分≥75，各维度≥70 |
| **人文学科** | 问题质量(25%)、原创性(30%)、可行性(20%)、论证深度(25%) | 总分≥70，各维度≥70 |

**Full Assessment 的使用方式**：
- 作为**诊断工具**：识别idea的潜力和短板
- 作为**提升指南**：指出哪些方面可以改进
- 作为**协作基础**：让我们讨论聚焦在具体维度上
- **不是评判标准**：不必追求完美分数，重点是找到有价值的研究路径

**协作探索示例**：

```
【AI诊断】
让我用 Full Assessment 诊断一下这个idea的潜力：

当前状态：
- 问题质量：65/100 - 有基础，但可以更聚焦
  → "技术对教育的影响"是个好起点
  → 我们可以聚焦到具体语境和机制

- 创新性：60/100 - 常见主题，但有创新空间
  → 这是一个研究较多的领域
  → 但我们可以寻找独特角度

【价值提升探索】
我想和你一起探索几个方向：

方向1：聚焦到"移动设备使用对论证评估能力的影响"
- 优势：问题更具体，可操作
- 理论：注意力分散、认知负荷理论
- 创新点：高等教育语境下的实证研究较少

方向2：转向阐释性研究
- RQ: 教育技术话语如何建构"学习"的概念？
- 方法：话语分析，批判理论视角
- 创新点：概念历史化，批判理论对话

方向3：探索机制研究
- RQ: 技术使用的注意力分散机制如何影响学习？
- 方法：实验研究 + 访谈
- 理论贡献：揭示机制，不仅关注相关性

【你的想法】
- 这些方向中，哪个更符合你的兴趣？
- 或者你有其他的想法？我们可以继续探索
```

**关于放弃**（最后手段）：

只在我们充分探索多个角度、尝试各种改进方向后，仍无法找到有价值的研究路径时，才建议放弃。

```
【放弃建议】（只在充分探索后）

经过我们的探索，这个idea目前的挑战是：
- [列出探索过的方向]
- [每个方向的核心问题]
- [为什么无法转化为有价值的研究]

如果你同意，我们可以：
A. 暂时放下这个idea，探索其他方向
B. 再尝试一个不同的角度
C. 把这个idea作为未来研究方向，先做其他题目
```

**输出**：`exploration/idea-log.md`
- 原始 idea 记录
- Full Assessment 诊断结果
- 探索过的多个方向和理由
- 协作讨论过程
- 最终决定（继续探索这个idea / 暂时放下 / 尝试其他方向）

**详细交互模式**：见 [references/interaction-patterns.md](references/interaction-patterns.md)

---

### 阶段2：检索方向（→ search-planner）

**只在找到有价值的方向后推荐**

此阶段调用 `search-planner`，基于协作探索结果生成检索策略。

**注意**：
- 检索是**验证工具**，不是判断idea价值的依据
- 目的是了解研究现状，验证我们的直觉判断
- idea的价值已在阶段1通过协作讨论确定

---

### 阶段3：文献对话（→ reference-library）

此阶段调用 `reference-library`，基于检索结果生成文献分析。

---

### 阶段4：选题优化（协作式讨论）

**基于文献对话结果，与用户协作优化选题**

**交互模式**：A/B/C 三选项
- **A. AI 建议主导**：提供多个优化方案，快速迭代
- **B. AI 分析主导**：基于文献对话结果，深度分析评估
- **C. 用户主导**：用户提出优化方向，AI 批判性评估

**评估维度**（Full Assessment）：
- 问题质量：是否清晰、具体、可研究？
- 创新性：是否填补空白或提供新视角？
- 可行性：数据、方法、资源是否可行？
- 理论价值：是否有理论或实践意义？

**输出**：`exploration/optimization-notes.md`
- 优化过程记录
- 最终确定的研究方向、假设、方案框架

**详细交互模式**：见 [references/interaction-patterns.md](references/interaction-patterns.md)

---

### 阶段5：方案形成（协作式讨论）

**基于选题优化结果，生成最终研究方案**

**交互模式**：A/B/C 三选项
- **A. AI 生成主导**：基于 `exploration/optimization-notes.md` 自动生成方案框架
- **B. 协作式生成**：逐节讨论，用户确认后继续
- **C. 用户主导**：用户提供方案框架，AI 批判性评估

**输出**：`exploration/research-proposal.md`
- 研究问题、假设/论点
- 文献综述（简要）
- 研究思路（简要方法框架）
- 预期结果、可行性

**⚠️ 职责边界**：
- topic-explorer 负责"为什么做"（研究问题、意义、思路）
- research-designer 负责"怎么做"（详细设计、变量、时间线）

## 触发命令

```
选题探索 [想法]        # 完整流程，从阶段1协作探索开始
优化选题 [题目]        # 聚焦阶段4
继续选题 / 选题状态    # 续接现有项目
检索方向 [主题]        # 调用 search-planner（需先找到有价值方向）
文献对话 [选题]        # 调用 reference-library（需先找到有价值方向）
```

## 快速开始（协作探索流程）

1. **触发选题探索** - 使用 `选题探索 [你的想法]` 命令开始
2. **阶段1协作探索** - 通过深度讨论探索如何让研究最有价值
3. **找到方向后才检索** - 只在有价值的方向上投入检索精力

## 协作 Skills

- **输入**: reference-library → 文献对话分析
- **调用**: search-planner (阶段2)、reference-library (阶段3)
- **输出**: topic-deepener → 选题深化 → search-planner(补充检索) → reference-library → research-designer

## 输出文件职责划分

**核心原则**：topic-explorer 负责"为什么做"，research-designer 负责"怎么做"

### exploration/research-proposal.md（本技能输出）

**定位**：选题方案（为什么做这个研究）

**包含内容**：
- ✅ 研究问题、假设/论点、研究意义
- ✅ 文献综述
- ✅ 研究思路（简要方法框架）
- ✅ 预期结果、可行性

**不包含**：
- ❌ 详细研究设计、样本规模、工具设计
- ❌ 详细时间线、版本控制

### design/research-plan.md（research-designer 输出）

**定位**：执行计划（如何具体实施）

**包含内容**：
- ✅ 详细研究设计、变量设计、数据来源
- ✅ 分析策略、详细时间线、版本控制

**协作流程**：
```
topic-explorer (研究问题 + 简要思路)
  ↓
research-designer (详细研究设计 + 时间线)
  ↓
用户执行研究
```

## 阶段详细文档

| 内容 | 参考文档 |
|------|----------|
| 选题原则框架 | [references/principles.md](references/principles.md) ⭐ |
| 评估标准（Full Assessment） | [references/principles.md](references/principles.md) ⭐ |
| **阶段1协作探索** | **[references/phase1-collaborative-exploration.md](references/phase1-collaborative-exploration.md) ⭐** |
| **项目状态检测** | **[references/project-state-detection.md](references/project-state-detection.md) ⭐** |
| 五阶段流程 | [references/examples.md](references/examples.md) |
| 断点续传机制 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 协作式交互 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 输出模板 | [references/templates.md](references/templates.md) | |

## 参考文档

- [project-state-detection.md](references/project-state-detection.md) - 项目状态检测逻辑 ⭐
- [principles.md](references/principles.md) - 选题原则框架详细说明
- [interaction-patterns.md](references/interaction-patterns.md) - 交互模式与断点续传
- [examples.md](references/examples.md) - 完整工作流程示例
- [templates.md](references/templates.md) - 输出文件模板
