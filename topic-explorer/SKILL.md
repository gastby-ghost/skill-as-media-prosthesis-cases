---
name: topic-explorer
description: 学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea提炼可操作研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持所有学科：自然科学、工程技术、社会科学、人文学科及其跨学科研究。检索方向生成会调用 search-planner，文献对话会调用 reference-library。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。
---

# 选题探索与优化

## 核心职责

从模糊 idea 提炼可操作研究问题，最终输出 `exploration/research-proposal.md`。

## 学科范围与原则框架

本系统支持**所有学科类型**，根据学科特点应用不同的选题原则框架：

| 学科类型 | 原则框架 | 核心特征 |
|----------|----------|----------|
| **自然科学** | SCIENTIFIC | 假设驱动、可证伪、实验可重复 |
| **工程技术** | PRACTICAL | 问题导向、技术可行、应用价值 |
| **社会科学** | SCHOLAR（实证） | 理论对话、实证可检验 |
| **人文学科** | SCHOLAR（阐释） | 文本对话、阐释深度 |
| **跨学科** | 混合框架 | 根据主学科选择主框架 |

---

## 原则框架

### 自然科学研究：SCIENTIFIC 框架

适用于：物理、化学、生物、地球科学等

#### S - Systematic（系统性）

**原则**：研究必须遵循系统的科学方法

**验证标准**：
- ✅ 有明确的研究范式（实验/观察/理论）
- ✅ 遵循科学研究的标准流程
- ✅ 变量控制严谨

**失败案例**：
- ❌ 缺乏对照实验
- ❌ 观察方法不规范

#### C - Clear（清晰明确）

**原则**：科学问题必须精确、无歧义

**验证标准**：
- ✅ 研究问题可量化
- ✅ 变量有操作化定义
- ✅ 测量单位明确

**失败案例**：
- ❌ "温度对植物的影响"（太宽泛，什么温度？什么植物？）

#### I - Innovative（创新性）

**原则**：研究必须有科学创新价值

**验证标准**：
- ✅ 发现新现象/新规律
- ✅ 提出新理论/新模型
- ✅ 开发新方法/新技术

**失败案例**：
- ❌ 重复已有实验且无新意

#### E - Experimentally Testable（实验可测试）

**原则**：研究问题必须可以通过实验验证

**验证标准**：
- ✅ 可设计实验方案
- ✅ 可观测和测量
- ✅ 可证伪（Falsifiability）

**失败案例**：
- ❌ 无法设计验证实验的理论

#### N - Novel（新颖性）

**原则**：研究必须提供新的科学知识

**验证标准**：
- ✅ 填补知识空白
- ✅ 修正现有理论
- ✅ 扩展现有理论到新领域

#### T - Theoretical Grounding（理论基础）

**原则**：研究必须有坚实的理论基础

**验证标准**：
- ✅ 基于现有理论框架
- ✅ 或提出新理论的合理依据
- ✅ 与科学文献充分对话

#### I - Important（重要性）

**原则**：研究必须有科学意义

**验证标准**：
- ✅ 推动学科发展
- ✅ 解决重要科学问题
- ✅ 有潜在应用价值

#### F - Feasible（可行）

**原则**：在现有条件下可以完成

**验证标准**：
- ✅ 实验设备可及
- ✅ 样本可获得
- ✅ 时间和资源充足

---

### 工程技术研究：PRACTICAL 框架

适用于：计算机、电子、机械、土木、化工等

#### P - Problem-oriented（问题导向）

**原则**：研究必须解决明确的实际问题

**验证标准**：
- ✅ 问题来源清晰（产业需求/技术瓶颈）
- ✅ 问题定义具体
- ✅ 解决方案有针对性

**失败案例**：
- ❌ "改进人工智能"（什么问题？如何改进？）

#### R - Reproducible（可重复）

**原则**：研究结果必须可重复验证

**验证标准**：
- ✅ 实验环境可复现
- ✅ 算法/设计可复现
- ✅ 结果可验证

#### A - Actionable（可实施）

**原则**：方案必须可以在实际中应用

**验证标准**：
- ✅ 技术路线清晰
- ✅ 实施步骤明确
- ✅ 资源需求合理

**失败案例**：
- ❌ 理论完美但无法实现

#### C - Cost-effective（成本效益）

**原则**：方案必须有成本效益优势

**验证标准**：
- ✅ 性能提升明显
- ✅ 成本在可接受范围
- ✅ 性价比优于现有方案

#### T - Technically Feasible（技术可行）

**原则**：技术方案必须在现有技术条件下可行

**验证标准**：
- ✅ 技术成熟度足够
- ✅ 关键技术可突破
- ✅ 风险可控

#### I - Innovative（创新性）

**原则**：研究必须有技术创新

**验证标准**：
- ✅ 新算法/新架构
- ✅ 新材料/新工艺
- ✅ 新应用场景

#### C - Comparable（可比较）

**原则**：必须有明确的比较基准

**验证标准**：
- ✅ 与现有方案对比
- ✅ 评估指标合理
- ✅ 对比公平客观

#### A - Applicable（可应用）

**原则**：研究结果必须有应用前景

**验证标准**：
- ✅ 应用场景明确
- ✅ 推广可能性
- ✅ 产业化潜力

#### L - Logical（逻辑严谨）

**原则**：技术方案必须逻辑严密

**验证标准**：
- ✅ 设计论证充分
- ✅ 推理链条完整
- ✅ 无逻辑漏洞

---

### 社会科学/人文学科研究：SCHOLAR 框架

适用于：社会学、教育学、心理学、历史学、文学、哲学等

#### S - Systematic（系统性）

**原则**：研究必须有系统的理论框架或方法

**验证标准**：
- ✅ 有明确的研究范式（实证/阐释）
- ✅ 方法论成熟可靠
- ✅ 研究设计严谨

**失败案例**：
- ❌ 缺乏方法论的随意讨论

#### C - Clear（清晰明确）

**原则**：研究问题必须清晰、具体

**验证标准**：
- ✅ 问题表述明确
- ✅ 核心概念有定义
- ✅ 研究范围清晰

**失败案例**：
- ❌ "技术对教育的影响"（太宽泛）

#### H - Hypothesis/Thesis-driven（假设/论点驱动）

**原则**：研究必须有明确的假设或论点

**验证标准**：
- ✅ 社会科学：有可检验的假设
- ✅ 人文学科：有明确的论点
- ✅ 假设/论点有理论依据

**失败案例**：
- ❌ 纯描述性研究，无假设或论点

#### O - Original（原创性）

**原则**：研究必须有原创贡献

**验证标准**：
- ✅ 填补研究空白
- ✅ 修正前人研究
- ✅ 提供新视角或新方法
- ✅ 新材料或新解读

#### L - Literature-grounded（基于文献）

**原则**：研究必须建立在充分的文献基础上

**验证标准**：
- ✅ 与核心文献对话
- ✅ 了解研究现状
- ✅ 定位研究空白

**失败案例**：
- ❌ 忽略重要文献

#### A - Actionable（可操作）

**原则**：研究问题可转化为具体操作

**验证标准**：
- ✅ 能分解子问题
- ✅ 能设计研究步骤
- ✅ 能定义预期结果

**失败案例**：
- ❌ "让教育变得更好"（无法操作化）

#### R - Researchable（可研究）

**原则**：问题必须能用学术方法研究

**验证标准**：
- ✅ 数据/史料可获得
- ✅ 方法可执行
- ✅ 可证伪（实证）或可论证（阐释）

**失败案例**：
- ❌ 超出研究能力的问题

---

### 跨学科研究：混合框架

适用于：学科交叉领域（如计算社会学、数字人文、教育技术等）

**应用原则**：
1. **识别主学科**：确定研究的主要学科归属
2. **主框架优先**：主要应用主学科的原则框架
3. **辅助框架补充**：次要学科的原则作为补充验证
4. **方法论整合**：确保不同学科方法的兼容性

**示例**：
- "计算社会科学研究" → 主学科：社会科学（SCHOLAR）+ 辅助：计算机科学（PRACTICAL）
- "数字人文研究" → 主学科：人文学科（SCHOLAR）+ 辅助：信息技术（PRACTICAL）

**详细说明**：完整的选题原则、验证标准、失败案例和改进方向，见 [references/principles.md](references/principles.md)

---

## 快速评估

| 学科类型 | 核心检查点 | 快速PASS判断 |
|----------|-----------|-------------|
| **自然科学** | 假设可证伪？实验可行？有创新？ | 三项全✅ |
| **工程技术** | 问题明确？技术可行？有应用？ | 三项全✅ |
| **社科/人文** | 问题清晰？有假设/论点？有理论对话？ | 三项全✅ |

**详细评估标准**：见 [references/principles.md#评估标准](references/principles.md#评估标准)

---

## 原则应用时机

选题原则在五阶段流程中持续应用：

| 阶段 | 应用方式 | 检查内容 |
|------|----------|----------|
| **1. Idea捕获** | Quick Check | 问题是否清晰？可研究？大致可行？ |
| **4. 选题优化** | Full Assessment | 完整的框架评估，见 principles.md |
| **5. 方案形成** | Final Validation | 所有原则满足，评估达标 |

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
| 1. Idea 捕获 | 直接执行 | `idea-log.md` | **Quick Check**（3项快速判断） |
| 2. 检索方向 | → search-planner | `search-plan-v{N}.md` | 基于初步问题 |
| 3. 文献对话 | → reference-library | `literature-matrix.md`, `research-gap.md`, `conversation-position.md` | 验证理论价值/创新性 |
| 4. 选题优化 | 直接执行 | `optimization-notes.md` | **Full Assessment**（完整框架评估） |
| 5. 方案形成 | 直接执行 | `research-proposal.md` | **Final Validation**（最终验证） |

**原则遵循**：根据学科类型应用对应的原则框架（SCIENTIFIC/PRACTICAL/SCHOLAR），确保选题质量

**详细原则**：见 [references/principles.md](references/principles.md)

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

| 内容 | 参考文档 |
|------|----------|
| 选题原则框架 | [references/principles.md](references/principles.md) ⭐ |
| 评估标准 | [references/principles.md#评估标准](references/principles.md#评估标准) |
| 项目状态检测 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 五阶段流程 | [references/examples.md](references/examples.md) |
| 断点续传机制 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 协作式交互 | [references/interaction-patterns.md](references/interaction-patterns.md) |
| 输出模板 | [references/templates.md](references/templates.md) |

## 学科范围

本系统支持所有学科类型，并应用相应的原则框架：

- **自然科学**（物理、化学、生物等）：SCIENTIFIC 框架
- **工程技术**（计算机、电子、机械等）：PRACTICAL 框架
- **社会科学**（社会学、教育学等）：SCHOLAR 框架（实证）
- **人文学科**（历史学、文学等）：SCHOLAR 框架（阐释）
- **跨学科**（计算社会学、数字人文等）：混合框架

**详细说明**：见 [references/principles.md](references/principles.md)

## 参考文档

- 协作交互模式: [interaction-patterns.md](references/interaction-patterns.md)
- 模板索引: [templates.md](references/templates.md)
