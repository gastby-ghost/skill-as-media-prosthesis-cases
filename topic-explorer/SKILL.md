---
name: topic-explorer
description: 学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea提炼可操作研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持所有学科：自然科学、工程技术、社会科学、人文学科及其跨学科研究。检索方向生成会调用 search-planner，文献对话会调用 reference-library。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。
---

# 选题探索与优化

## 核心职责

从模糊 idea 提炼可操作研究问题，最终输出 `exploration/research-proposal.md`。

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
| 阶段1完成 | 有 `idea-log.md`，无 `literature/` 输出 | 进入阶段2（检索方向）或阶段3（文献对话） |
| 阶段2完成 | 有 `planning/search-plan-v{N}.md` | 进入阶段3（文献对话） |
| **阶段3完成** | **有 `literature/` 三个输出文件** | **进入阶段4（选题优化）** |
| 阶段4完成 | 有 `optimization-notes.md` | 进入阶段5（方案形成） |
| 阶段5完成 | 有 `research-proposal.md` | 选题完成，可进入 research-designer |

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
| 1. Idea 捕获 | 协作式讨论 | `idea-log.md` | Quick Check（快速评估） |
| 2. 检索方向 | → search-planner | `search-plan-v{N}.md` | 基于初步问题 |
| 3. 文献对话 | → reference-library | `literature-matrix.md`, `research-gap.md`, `conversation-position.md` | 验证理论价值/创新性 |
| 4. 选题优化 | **协作式讨论** | `optimization-notes.md` | Full Assessment（完整框架评估） |
| 5. 方案形成 | 协作式讨论 | `research-proposal.md` | Final Validation（最终验证） |

**⚠️ 重要依赖关系**：
- **阶段5依赖阶段4**：必须先完成选题优化（`optimization-notes.md`），才能生成方案（`research-proposal.md`）
- **检测逻辑**：见 [references/project-state-detection.md](references/project-state-detection.md)

**防止跳过选题优化**：
- 如果检测到有 `literature/` 输出但无 `optimization-notes.md`，提示：*"检测到文献对话已完成，建议先进行选题优化（阶段4），再生成方案（阶段5）"*
- 不允许直接从阶段3跳到阶段5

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

**输出**：`optimization-notes.md`
- 优化过程记录
- 最终确定的研究方向、假设、方案框架

**详细交互模式**：见 [references/interaction-patterns.md](references/interaction-patterns.md)

---

### 阶段5：方案形成（协作式讨论）

**基于选题优化结果，生成最终研究方案**

**交互模式**：A/B/C 三选项
- **A. AI 生成主导**：基于 optimization-notes.md 自动生成方案框架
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

## 协作 Skills

- **输入**: reference-library → 文献对话分析
- **调用**: search-planner (阶段2)、reference-library (阶段3)
- **输出**: research-designer → 研究设计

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
| 评估标准 | [references/principles.md](references/principles.md) ⭐ |
| **项目状态检测** | **[references/project-state-detection.md](references/project-state-detection.md) ⭐** |
| 五阶段流程 | [references/examples.md](references/examples.md) |
| 断点续传机制 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 协作式交互 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 输出模板 | [references/templates.md](references/templates.md) |

## 参考文档

- [project-state-detection.md](references/project-state-detection.md) - 项目状态检测逻辑 ⭐
- [principles.md](references/principles.md) - 选题原则框架详细说明
- [interaction-patterns.md](references/interaction-patterns.md) - 交互模式与断点续传
- [examples.md](references/examples.md) - 完整工作流程示例
- [templates.md](references/templates.md) - 输出文件模板
