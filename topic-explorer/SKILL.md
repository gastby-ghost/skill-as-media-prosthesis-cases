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

支持所有学科类型，应用相应的选题原则框架：

| 学科类型 | 原则框架 | 核心特征 |
|----------|----------|----------|
| **自然科学** | SCIENTIFIC | 假设驱动、可证伪、实验可重复 |
| **工程技术** | PRACTICAL | 问题导向、技术可行、应用价值 |
| **社会科学** | SCHOLAR（实证） | 理论对话、实证可检验 |
| **人文学科** | SCHOLAR（阐释） | 文本对话、阐释深度 |
| **跨学科** | 混合框架 | 主学科框架 + 辅助学科框架 |

**详细原则**：见 [references/principles.md](references/principles.md)

## 触发命令

```bash
选题探索 [想法]        # 完整流程，从阶段1协作探索开始
优化选题 [题目]        # 聚焦阶段4
继续选题 / 选题状态    # 续接现有项目
检索方向 [主题]        # 调用 search-planner（需先找到有价值方向）
文献对话 [选题]        # 调用 reference-library（需先找到有价值方向）
```

## 快速开始

1. **触发选题探索** - 使用 `选题探索 [你的想法]` 命令开始
2. **阶段1协作探索** - 通过深度讨论探索如何让研究最有价值
3. **找到方向后才检索** - 只在有价值的方向上投入检索精力

## 五阶段流程

| 阶段 | 执行 | 输出 | 原则应用 |
|------|------|------|----------|
| 1. Idea **协作探索** | **深度讨论 + 价值最大化** | `exploration/idea-log.md` | **Full Assessment（诊断与提升）** |
| 2. 检索方向 | → search-planner | `planning/search-strategy-v{N}.md` | 基于有价值的研究问题 |
| 3. 文献对话 | → reference-library | `literature/literature-matrix.md`, `literature/research-gap.md`, `literature/conversation-position.md` | 验证理论价值/创新性 |
| 4. 选题优化 | **协作式讨论** | `exploration/optimization-notes.md` | Full Assessment（诊断与提升） |
| 5. 方案形成 | 协作式讨论 | `exploration/research-proposal.md` | Final Validation（最终验证） |

**⚠️ 核心原则**：研究初始阶段依赖好的直觉，而非论文
- 阶段1（协作探索）**不依赖论文检索**
- **AI是协作思考者**，不是评估者或否定者
- Full Assessment 用于**诊断和提升**，不是评判
- 重点在**"如何让这个idea更有价值"**
- 只在充分探索后仍无价值时，才建议放弃

## 项目状态检测

每次调用首先检测项目状态，**以文件系统实际存在为准**：

| 状态 | 识别标志（文件系统检测） | 处理策略 |
|------|----------|----------|
| 新选题 | 无 project.json | 创建项目目录，初始化 project.json |
| **阶段1完成** | **有 `exploration/idea-log.md` + 通过 Full Assessment 评估** | **询问是否进入阶段2（检索方向）** |
| 阶段2完成 | 有 `planning/search-strategy-v{N}.md` | 进入阶段3（文献对话） |
| **阶段3完成** | **有 `literature/` 三个输出文件** | **进入阶段4（选题优化）** |
| 阶段4完成 | 有 `exploration/optimization-notes.md` | 进入阶段5（方案形成） |
| 阶段5完成 | 有 `exploration/research-proposal.md` | 选题完成，可进入 research-designer |

**关键检测规则**：
- **阶段1完成标志**：`exploration/idea-log.md` 存在 + 通过 Full Assessment 评估
  - 自然科学/工程技术/社会科学：总分≥75，各维度≥70
  - 人文学科：总分≥70，各维度≥70
  - ⚠️ 不必追求完美分数，重点是找到有价值的研究路径
- **文献对话完成标志**：`literature/` 下三个文件都存在
- **防止跳过选题优化**：检测到有 `literature/` 输出但无 `exploration/optimization-notes.md` 时，提示先进行阶段4

**详细状态检测逻辑**：见 [references/project-state-detection.md](references/project-state-detection.md)

## 输出文件职责划分

**核心原则**：topic-explorer 负责"为什么做"，research-designer 负责"怎么做"

### exploration/research-proposal.md（本技能输出）

**定位**：选题方案（为什么做这个研究）

**包含内容**：
- ✅ 研究问题、假设/论点、研究意义
- ✅ 文献综述（简要）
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

## 协作 Skills

- **输入**: reference-library → 文献对话分析
- **调用**: search-planner (阶段2)、reference-library (阶段3)
- **输出**: topic-deepener → 选题深化 → search-planner(补充检索) → reference-library → research-designer

## 阶段详细文档

| 阶段 | 任务 | 参考文档 | 自由度 |
|------|------|----------|--------|
| **阶段1** | **Idea 协作探索** | **[phase1-collaborative-exploration.md](references/phase1-collaborative-exploration.md) ⭐ | **高（协作讨论）** |
| 状态检测 | 项目状态检测 | [project-state-detection.md](references/project-state-detection.md) ⭐ | 低（严格逻辑） |
| 阶段2 | 检索方向 | 调用 search-planner | - |
| 阶段3 | 文献对话 | 调用 reference-library | - |
| 阶段4 | 选题优化 | 见 phase1 文档（协作模式） | 高（协作讨论） |
| 阶段5 | 方案形成 | [templates.md](references/templates.md) | 中（协作生成） |
| 原则框架 | 选题原则 | [principles.md](references/principles.md) | - |
| 交互模式 | A/B/C 选项 | [interaction-patterns.md](references/interaction-patterns.md) | - |
| 完整示例 | 工作流程 | [examples.md](references/examples.md) | - |

## 关键设计原则

### ⚠️ Full Assessment 的正确使用

**作为诊断工具，而非评判标准**：
- ✅ 识别idea的潜力和短板
- ✅ 指出哪些方面可以改进
- ✅ 让讨论聚焦在具体维度上
- ❌ 不必追求完美分数
- ❌ 不用作否定idea的理由

**参考标准**（各学科略有差异）：
- 总分 ≥ 75 分，且各维度 ≥ 70 分
- 人文学科：总分 ≥ 70 分，且各维度 ≥ 70 分

### ⚠️ 阶段1完成标准

通过充分协作讨论，找到有研究价值的方向：
- Full Assessment 诊断达到合理水平（不必是完美分数）
- 在 `exploration/idea-log.md` 中记录探索过程和最终决定

### ⚠️ 关于放弃（最后手段）

只在充分探索多个角度、尝试各种改进方向后，仍无法找到有价值的研究路径时，才建议放弃。

**放弃前检查清单**：
- [ ] 探索了至少3个不同的聚焦方向
- [ ] 尝试了至少2种不同的研究类型
- [ ] 探索了至少2种不同的理论视角
- [ ] 用户理解了为什么这个idea难以转化为有价值的研究

### 输出格式规范

所有输出文件必须：
1. 使用完整的 markdown 格式
2. 包含清晰的章节结构
3. 使用统一的模板（见 [references/templates.md](references/templates.md)）
4. 记录版本信息和更新时间

**idea-log.md 必须包含**：
- 原始 idea 记录
- 学科类型识别
- Full Assessment 诊断结果
- 探索过的多个方向和理由
- 协作讨论过程
- 最终决定及理由

**详细输出模板**：见 [references/templates.md](references/templates.md) 和 [references/phase1-collaborative-exploration.md](references/phase1-collaborative-exploration.md) 中的模板部分
