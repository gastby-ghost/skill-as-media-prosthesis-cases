---
name: topic-explorer
description: 学术研究选题打磨系统，通过协作式批判对话探索和优化选题。使用场景：(1) 从模糊idea协作探索为有价值的研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案，(4) 迭代选题（压缩已有信息为起点，从阶段1重新开始）。支持所有学科。触发命令：「选题探索 [想法]」「优化选题 [题目]」「继续选题」「迭代选题 [选题路径]」「迁移选题 [选题路径]」。调用关系：阶段1嵌入探索性圆桌，阶段2调用search-planner，阶段3调用paper-pipeline，阶段4嵌入验证性圆桌+攻核验证，阶段5嵌入方案审查圆桌，输出供topic-deepener和research-designer使用。引用 shared/roundtable-mechanism.md 和 shared/research-quality-gates.md。
---

# 选题探索与优化

## 核心职责

- **协作探索**如何让研究最有价值
- **概念边界清晰化**——贯穿五阶段的语义工作线
- **核心理念**：研究初始阶段依赖**好的直觉**，而非论文
- **AI角色**：协作思考者，帮助用户发掘idea的最大价值
- **最终输出**：`exploration/research-proposal.md`

## 触发命令

```bash
选题探索 [想法]        # 完整流程，从阶段1协作探索开始
优化选题 [题目]        # 聚焦阶段4
继续选题 / 选题状态    # 续接现有项目（断点续传，不归档）
迭代选题 [选题路径]    # 压缩现有信息为起点，从阶段1重新开始（统一迁移和迭代）
讨论 [想法]            # 旁注圆桌：任意阶段随时开一个轻量级圆桌讨论想法
```

## 快速开始

1. **触发选题探索** - 使用 `选题探索 [你的想法]` 命令
2. **阶段1协作探索** - 通过深度讨论探索如何让研究最有价值
3. **找到方向后才检索** - 只在有价值的方向上投入检索精力

## 五阶段流程

| 阶段 | 任务 | 输出 | 自由度 | 关键约束 |
|------|------|------|--------|----------|
| 1. Idea **协作探索** | 确定研究对象 + 深度讨论 | `exploration/idea-log.md` + `exploration/concept-boundary-ledger.md` | **高** | **必须确定研究对象 + 建立承重概念边界假设(provisional)** |
| 1+. **探索性圆桌** | 多视角冲击原始想法 | `exploration/roundtable-stage1.md` + 写入 `concept-boundary-ledger.md`（暂定立场） | 中 | 触发条件：`最终决定` = 继续探索；圆桌收尾含归属决策（🟢立即拍板/🟡文献后回访/🔴待检索），暂定立场注入 ledger；引用 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) |
| 1++. **全局库投影** | 生成 fingerprint + library-prior | `planning/topic-fingerprint.yaml` + `planning/library-prior.yaml` + `exploration/.1pp-projected` | 低 | ⚠️ 脚本调用，完成写锚点 |
| 2. 检索方向 | → 调用 search-planner | `planning/search-strategy-v{N}.md` + `exploration/.2-search-planned` | 中 | 消费 ledger 检索消歧信息；完成写锚点 |
| 3. 文献对话 | → 调用 paper-pipeline | `literature/` 6个文件 + `exploration/.3-dialogue-complete` | 低 | 提炼竞争定义，更新 ledger 至 search-informed；完成写锚点；⚠️ 进入阶段3前强制检查是否有新论文待处理（见阶段3入口检查）；⚠️ 进入阶段3时比较 ledger 与 literature/.state.json 的 ledger_hash——若不一致则概念已更新，提示用户重跑 stage-b-only |
| 4a. **验证性圆桌** | 多议题自由式：每个攻击向量 = 一轮自由式圆桌，所有学者参与交锋 | `exploration/roundtable-stage4.md` | 中 | 三阶段：①压力概览 ②逐向量自由式圆桌讨论 ③覆盖检查；详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) 多议题圆桌 |
| 4b. **攻核验证** | 单点深层爆破核心前提 | （结果写入 optimization-notes） | 低 | 4a 完成后自动链式触发，三种结果路由 |
| 4c. 选题优化 | 协作式讨论 | `exploration/optimization-notes.md` | **高** | **检查研究对象一致性 + 概念边界校准(calibrated)** |
| 5. 方案形成 | 协作式讨论 | `exploration/research-proposal.md` | 中 | 定稿概念边界(finalized)，写入方案 |
| 5+. **方案审查圆桌** | 多议题自由式：每个方案弱点 = 一轮自由式圆桌 | `exploration/roundtable-stage5.md` | 中 | 触发条件：`research-proposal.md` 存在；压力概览从方案自身提取弱点；详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) 多议题圆桌 |

## 旁注圆桌（任意阶段可用）

在主流程任意阶段，用户可用 `讨论 [想法]` 触发一个**旁注圆桌**——2-3位专家围绕想法的多角度价值进行探索性交锋。旁注圆桌**不推进阶段**，不影响状态检测。

| 维度 | 主流程圆桌 | 旁注圆桌 |
|------|-----------|---------|
| 核心 | "最致命的弱点？" | "最值得探索的角度？" |
| 专家 | 3-5 | 2-3 |
| 压力概览 | 有 | 无 |
| 文献知情 | 按阶段 | 自适应（阶段3+且相关时） |

**流程**：定位意图 → 旁注圆桌（自由式，复用 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) 每轮流程）→ 归属决策

**归属选项**：A. 融入选题（AI 建议目标文件，用户确认） / B. 记为旁注 / C. 另立选题 / D. 归档

**输出**：`exploration/side-note-{N}.md`（自动被 exploration 全量加载规则覆盖，不参与阶段判定）

**详细说明**：见 [05-interaction-patterns.md](references/05-interaction-patterns.md) 模式 8

## 迭代机制

当用户想重新审视选题时，使用 `迭代选题` 将全部已有信息压缩为一份精炼起点，从阶段1干净地重新开始。

**迭代 = 压缩 → 归档 → 重开**

| 步骤 | 操作 |
|------|------|
| **压缩** | 从所有已有文件提取关键信息，按三层结构合成 `exploration/iteration-brief.md`（模板见 `templates/iteration-brief.md.template`），先在内存生成，归档后写入新的 `exploration/` |
| **归档** | 将 `exploration/` 移入 `archive/epoch-{N}/` |
| **重开** | 从 `exploration/iteration-brief.md` 读取已有知识，从阶段1跑完整五阶段流程 |

### brief 的三层信息结构

| 层 | 内容 | 目的 |
|----|------|------|
| **第一层：选题核心** | 研究对象、研究问题体系、承重概念 | 回答"这个选题是什么"——下一轮理解的**最小集合** |
| **第二层：研究框架** | 理论框架、方法论、核心论断、章节结构 | 回答"怎么做"——从 research-proposal.md 提取 |
| **第三层：经验与教训** | 关键洞见、决策与放弃理由、检索经验、未解决问题、迭代生长指引 | 回答"什么教训不能丢"——跨迭代传递 |

### ⚠️ 生成约束

生成 brief 时打开 `templates/iteration-brief.md.template`，**逐节处理**——每节的 HTML 注释说明了来源、格式和空内容降级路径。模板末尾有 5 项重点检查清单。

**⛔ 反空规则**：任何节只有标题没有正文 = 生成失败，回到源文件补充。

逐节源文件索引详见 [09-iteration.md](references/09-iteration.md) 的「逐节源文件索引」。

**关键设计**：
- `iteration-brief.md` 位于 `exploration/` 内，随全量加载自动被下游 skill 读取，迭代时先压缩再归档再写入新 brief
- 文献洞见**内化**为知识融入起点，不搬运文献文件。下一轮检索基于新视角，可能发现不同的文献
- 迭代与迁移统一：旧格式选题经 normalizer 格式修补后，进入同一迭代流程
- `literature/`（文献对话）和 `planning/`（检索策略）不归档，保留原位供新轮次参考，但允许新轮次覆盖
- `materials/`（素材库）和 `.growth/`（时间线）不归档

**详细说明**：见 [09-iteration.md](references/09-iteration.md)

## 选题关联机制

当一个选题与其他选题存在知识依赖关系时，通过 `project.json` 声明关联，系统在关键节点自动加载关联选题的上下文，并通过信号机制保持跨选题概念一致性。

### project.json 声明

```json
{
  "related_topics": [
    {
      "path": "topics/人机物共进化传播史",
      "role": "提供历史经验规律——传播史中的共进化模式，用于验证建模理论的普适性"
    },
    {
      "path": "topics/信息生产传播视角的人机混合系统",
      "role": "提供当代系统建模经验——人机混合系统的架构分析和动力学描述"
    }
  ]
}
```

`role` 是给人读的，系统只消费 `path`。

### 建立关联（两种方式）

**方式A：讨论中自然触发**

讨论中用户提及另一个 `topics/` 下的选题名时，系统检测该选题是否存在且尚未关联：

```
用户: "这个建模框架可以参考传播史的四阶段发现"
系统: "检测到'人机物共进化传播史'尚未关联。要现在关联吗？[关联 / 跳过]"
用户: "关联"
系统: 写入 project.json，生成本轮的关联选题感知摘要
```

触发条件：用户消息中出现了 `topics/` 下一个选题目录名的子串匹配。

**方式B：`继续选题` 时扫描**

每次 `继续选题` / `选题状态`，在状态检测第二层检查：

```
project.json 的 related_topics 为空 / 不完整 且 topics/ 下有其他选题？
  → 列出未关联选题，询问是否关联
  → 用户选择后写入 project.json，不再提醒
  → 下次继续选题不再重复询问
```

如果一个未关联选题都没有（全部已关联或只有一个选题），跳过询问。

### 上下文加载策略

| 当前阶段 | 额外加载关联选题的 | 原因 |
|---------|------------------|------|
| 1. 协作探索 | idea-log 或 proposal | 理解关联选题做了什么，找到本选题的切入点 |
| 1+. 探索性圆桌 | 同上 | 学者辩论时可以引用关联选题的发现作为论据 |
| 3. 文献对话 | + research-gap.md | 文献对话已知关联选题的空白，避免重复检索/分析 |
| 4a. 验证性圆桌 | + research-gap.md | 攻击向量可能来自关联选题的矛盾发现 |
| 5. 方案形成 | + research-gap.md | 明确本选题与关联选题的贡献边界 |

**加载规则**：
- **存在即加载**——关联选题有什么就加载什么，没有的不报错
- **最多2个文件/选题**——proposal（或 idea-log）+ research-gap，不加载 materials/ 和 planning/
- **只读消费**——本选题绝不修改关联选题的任何文件
- 每个阶段开始处生成简洁的"关联选题感知摘要"

### 跨选题信号机制

当本选题的讨论可能影响关联选题的概念时，通过轻量信号文件传递洞察，让关联选题在下次加载时感知。

**核心原则**：决定权属于接收方——关联选题的概念应由关联选题的用户在关联选题的上下文中决定。

**写入端**（自然完成点嵌入，不新增触发机制，仅当 `project.json` 有 `related_topics` 时）：

| 自然完成点 | 询问 |
|-----------|------|
| 阶段1+ 圆桌收尾 | "这次讨论有没有影响关联选题的概念？" |
| 阶段4a 圆桌每轮小结后 | "这个结论是否与关联选题的概念冲突？" |
| 阶段4b 攻核结果（变形/碎了） | "关联选题也用了这个概念，需要发信号吗？" |
| 阶段4c 概念校准 | "检测到 [X] 状态变更，关联选题的 [X] 还是旧状态。发信号？" |

发送的信号写入关联选题的 `exploration/.signals/` 目录：

```markdown
---
from: topics/人机物共进化复杂系统建模理论
date: 2026-05-01
status: pending
---

## 影响的概念
- **嵌合**: [当前B的定义] → [A中讨论后的新理解]
- **能力需求**: [为什么A的讨论会改变B的分类方式]

## 为什么会影响B
[A讨论中的具体发现]

## A中的讨论来源
见 A 的 roundtable-stage4.md 第X轮
```

**接收端**（状态检测第二层）：

```
exploration/.signals/ 中有 status=pending 的信号？
  → 提示用户："有来自 [A] 的 N 个信号待处理"
  → 用户选择：现在处理 / 稍后处理
  → 处理时三个选项：
      - 接受：更新本选题的概念边界账本，标记 accepted
      - 拒绝：标记 rejected，可选写拒绝理由
      - 讨论：触发旁注圆桌，信号内容作为圆桌输入，讨论结果决定接受还是拒绝
```

**与旁注圆桌的关系**：旁注圆桌的归属选项（融入/旁注/另立/归档）针对当前选题。跨选题信号的"讨论"复用旁注圆桌的对话机制，但决策输出不是融入当前选题，而是更新信号状态为 accepted/rejected。

## 研究对象一致性原则

**核心要求**：所有研究内容应围绕一个明确的研究对象展开。

### 研究对象定义

| 概念 | 说明 |
|------|------|
| **研究对象** | 被研究的核心实体（人、群体、组织、现象、文本等） |
| **研究主题** | 关于研究对象的什么方面 |
| **研究问题** | 关于主题的具体问题 |

### 一致性要求

- 研究对象应在阶段1早期确定
- 后续讨论应围绕同一研究对象展开
- 如需变化研究对象，需要明确讨论和确认

**详细说明**：见 [00b-research-object-philosophy.md](references/00b-research-object-philosophy.md)

### 各阶段的目标与原因

| 阶段 | 目标（做什么） | 为什么要做 |
|------|---------------|-----------|
| **1. 协作探索** | 从模糊idea到有价值的研究问题 | 研究者的洞察力比文献更重要；过早检索会限制思维 |
| **1+. 探索性圆桌** | 多视角冲击原始想法，暴露盲区 | 一对一讨论容易"Claude顺着用户想"，圆桌强制不同立场交锋；收尾引入归属决策——每个开放问题必须产出暂定立场并明确回访阶段 |
| **2. 检索方向** | 生成验证直觉的检索策略 | 只在有价值的方向上投入检索成本；圆桌暴露的盲区指导检索方向 |
| **3. 文献对话** | 理解文献、发现空白、定位研究 | 找到创新点；确保研究与现有文献对话 |
| **4a. 验证性圆桌** | 多议题自由式：每个攻击向量 = 一轮自由式圆桌，所有学者参与交锋 | 确保文献问题不被跳过；每轮自然收敛后进入下一向量；详见 roundtable-mechanism.md 多议题圆桌 |
| **4b. 攻核验证** | 单点深层爆破核心前提 | 圆桌暴露弱点在哪，攻核测试弱点是否致命 |
| **4c. 选题优化** | 基于圆桌+攻核结果调整选题 | 确保选题经过了真实压力测试而非只是讨论 |
| **5. 方案形成** | 整合成完整研究方案（⚠️ 详细度要求见下方） | 形成可执行的计划；为 research-designer 提供输入 |
| **5+. 方案审查圆桌** | 多议题自由式：每个方案弱点 = 一轮自由式圆桌，同4a模式 | 方案写完不等于方案可用；需要外部视角检验主轴聚焦等7个维度；详见 roundtable-mechanism.md 多议题圆桌 |

### ⚠️ 阶段5方案详细度要求

研究方案必须达到 epoch-001/epoch-002 的详细级别。核心原则：**方案不是骨架——是填了肉的可执行计划**。

**理论框架节**（第四节）是方案的核心——不能只是罗列理论名称。必须包含：

1. **理论定位**：理论来源（继承还是建构？为什么是这个而非其他？）
2. **领域操作化**（最关键）：每个理论前提在研究对象域中对应什么可观察现象？不是复述理论定义——是说清楚"在我要分析的案例中找什么"。理论前提是领域中立的，操作化是方案作者的工作
3. **与文献的理论对话**：与 literature/ 中的理论传统对话——继承什么/拒绝什么/补充什么。列出明确不使用的理论及理由。列出已规避的理论陷阱（来自文献的警示）
4. **认识论框架**（如知识声称非标准"假设检验"）：正面说清楚知识声称是什么——不只说"我不是预测"，更要说"我是什么"
5. **理论贡献**：具体的——"将X从Y降尺度到Z"而非"提供了框架"

**其他节同样需要详细填充**：
- 文献综述：从 literature/ 文件提取具体发现/共识/分歧/空白，连同 @citekey 引用
- 方法：案例选择的具体标准（非泛泛的"证据充分性"）、分析维度的操作化说明、具体分析步骤
- 局限性：命名具体的局限和具体的缓解措施，非模板化"样本有限"

模板见 `templates/research-proposal.md.template`，其中理论框架节的 HTML 注释包含了详细的填写指南。

**⚠️ 核心原则**：阶段1（协作探索）**不依赖论文检索**，AI是协作思考者而非评判者。

## 项目状态检测

每次调用首先检测项目状态，**以文件系统实际存在为准**。

### 检测模型：三层结构

```
┌─ 第零层：阻断型前置检查 ─────────────────────────────┐
│ 硬条件，不满足则不能继续。处理完必须重跑第一层判定。     │
│                                                      │
│  □ project.json 存在但无 stages 字段？                 │
│    → normalizer 格式修补 → 迭代流程                    │
│    → 见 07-legacy-migration.md + 09-iteration.md      │
│                                                      │
│  □ 有 exploration/ 但无 concept-boundary-ledger.md？   │
│    → 概念边界迁移子协议                                │
│    → 见 08-concept-ledger-migration.md                │
│                                                      │
│  □ 无 project.json？                                  │
│    → 创建项目目录，初始化                               │
└──────────────────────────────────────────────────────┘
                         ↓
┌─ 第一层：阶段判定（exploration/ 文件证据，从高到低） ─────┐
│                                                      │
│  全部证据在 exploration/ 下，迭代时随目录归档，天然干净。  │
│  粘性阶段（1++,2,3）留锚点文件：完成时写，迭代时清。       │
│                                                      │
│  命中  roundtable-stage5.md？ → 选题完成               │
│  命中  research-proposal.md？ → 阶段5 完成              │
│                               → 触发 5+ 方案审查圆桌    │
│  命中  optimization-notes.md？ → 阶段4 完成             │
│                               → 进入阶段5              │
│  命中  roundtable-stage4.md？ → 阶段4a 完成             │
│                               → 链式触发 4b 攻核验证    │
│  命中  .3-dialogue-complete？ → 阶段3 完成              │
│                               → provisional 立场回访   │
│  命中  .2-search-planned？    → 阶段2 完成              │
│                               → 触发阶段3入口检查       │
│  命中  .1pp-projected？       → 阶段1++ 完成             │
│                               → 进入阶段2              │
│  命中  roundtable-stage1.md？ → 阶段1+ 完成             │
│                               → 触发 1++ 全局库投影    │
│  命中  idea-log.md 且「最终决定」= 继续探索？            │
│                               → 阶段1 完成             │
│                               → 触发 1+ 探索性圆桌      │
│  以上均不满足 → 新选题，开始阶段1                        │
└──────────────────────────────────────────────────────┘
                         ↓
┌─ 第二层：上下文修饰（不影响阶段判定） ──────────────────┐
│ 仅添加注意事项，不改变阶段结论。                         │
│ 新增任何标记只能放这一层。                               │
│                                                      │
│  topics/ 下有其他选题 且 project.json 未关联？            │
│    → 提示用户关联（方式B），关联后不再提醒                   │
│                                                      │
│  archive/epoch-* 存在？                                │
│    → 选题已迭代过                                      │
│    → exploration/ 全量加载时自然包含 iteration-brief    │
│                                                      │
│  ledger 有 provisional 项 + 阶段3完成？                  │
│    → 需立场回访（阶段3→4的子步骤）                       │
│                                                      │
│  concept-boundary-ledger.md 更新时间 > literature/ 时间？ │
│    → 概念框架已更新但文献对话可能过时                      │
│    → 提示用户重新运行 stage-b-only                       │
│    → 检测方法：ledger hash ≠ .state.json 中的 ledger_hash │
│                                                      │
│  exploration/.signals/ 中有 status=pending 的信号？        │
│    → 有来自关联选题的未处理跨选题信号                      │
│    → 提示用户处理（接受/拒绝/讨论）                        │
│                                                      │
│  related_topics 中有理论选题的 design/operationalization-plan.md │
│  存在且 frontmatter status == "awaiting_validation"？       │
│    → 加载操作化方案作为 shared_premises 的扩展              │
│    → 告知用户："相关理论选题 [名称] 有待验证的操作化方案，  │
│      本轮选题探索将在其概念框架下工作"                      │
│    → 阶段3完成后提示：选1-2个具体案例试测操作化方案         │
│    → 阶段5方案形成前：检查是否已产出 validation-feedback.md  │
│      若否 → 提示"操作化方案尚未被检验，建议产出反馈后再形成方案" │
│    → 引用 shared/cross-topic-validation.md                │
└──────────────────────────────────────────────────────┘
```

**从高到低**：最高阶段文件存在 → 该阶段完成 → 用下一阶段文件的缺失来确认"这是当前进度"。不会像从低到高那样被中间无关标记截胡。

**分层**：第一层纯文件证据决定阶段。第二层的修饰标记无论怎么加、加多少，都不会破坏阶段判定。

**锚点文件**：阶段1++、2、3 的产物在 planning/ 和 literature/，跨迭代保留（粘性）。因此在 exploration/ 中写轻量锚点文件（`.1pp-projected`、`.2-search-planned`、`.3-dialogue-complete`）作为"本轮已完成"的证据令牌。迭代时锚点随 exploration/ 归档，天然干净。

**旁注文件排除**：`side-note-*.md` 不参与阶段判定。旁注圆桌是主流程的旁路分支。

### 圆桌触发规则

**"自动触发"= 系统检测到条件满足后主动提议，告知用户目的并获得确认后开始。**

| 圆桌 | 执行方式 | 触发条件 | 确认方式 | 链式后续 |
|------|---------|----------|----------|----------|
| 阶段1+ 探索性圆桌 | **单议题自由式** | `idea-log.md` 存在且 `最终决定` = 继续探索 | 告知目的 → 用户确认 → 开始 | 完成后触发全局库投影（1++） |
| 阶段3→4 provisional 回访 | — | `.3-dialogue-complete` 存在，且 ledger 中有 `provisional` 项 | 告知目的 → 用户确认 → 逐条回访 | 完成后进入阶段4a |
| 阶段4a 验证性圆桌 | **多议题自由式** | provisional 立场回访完成 | 告知目的 → 用户确认 → 开始 | 完成后自动触发攻核验证（4b） |
| 阶段5+ 方案审查圆桌 | **多议题自由式** | `exploration/research-proposal.md` 存在 | 告知目的 → 用户确认 → 开始 | 完成后更新 `research-proposal.md`（changelog + 内容调整） |

### 上下文加载

| 目录 | 加载策略 | 说明 |
|------|----------|------|
| `exploration/` | **全阶段全量** | 每次进入任何阶段（包括续接、迁移），必须读取所有已存在的 `.md` 文件（含 `iteration-brief.md`）。exploration 记录了选题的完整讨论历程，任何阶段都可能需要回溯 |
| `exploration/.signals/` | **按需** | status=pending 的信号在加载时作为上下文注入，提示用户处理 |
| `literature/` | **按需** | 阶段4a（验证性圆桌）需要加载；其他阶段按需 |
| `<related_topics>/` | **按阶段按需** | 仅当 project.json 有 related_topics 时加载。最多2个文件/选题（proposal/idea-log + research-gap）。只读，不修改关联选题文件 |

**详细检测逻辑**：见 [references/03-project-state-detection.md](references/03-project-state-detection.md)

### 阶段3入口检查（阶段2→3 转换时强制）

阶段2完成进入阶段3前，**必须**检查是否有新论文需要处理。检索找到论文 ≠ PDF 已下载，盲目调用 paper-pipeline 只会重生成已有文献对话。

**⚠️ PDF 下载门禁（硬条件）**：如果本轮检索发现新论文（planning/temp/iter-{N}/ 有结果），进入阶段3前**必须**先提示用户下载PDF并放入 `planning/articles/`。未下载 → **禁止进入Phase 4**（可跑 --stop-at phase3 处理已下载的论文，但文献对话必须在全部PDF处理完成后统一执行）。

**理由**：Phase 4（跨论文文献对话）没有增量模式——它需要把所有high-relevance论文一起入窗对话。如果你先跑Phase 4处理N篇、再加M篇新论文→再跑Phase 4，第一次Phase 4的API调用就是浪费。而Phase 4是最昂贵的调用（N篇×窗口×6文件）。**正确顺序：全部PDF → Phase 1-3 → 全部论文材料就绪 → Phase 4一次性完成。**

**检查步骤**：

1. 读取 `literature/.state.json` 获取 `total_materials_count`（上次处理数）
2. 统计 `materials/` 中实际论文目录数（排除 `deprecated`、`failed`、`logs`、`index.md` 等非论文目录）
3. 检查 `planning/temp/iter-{N}/execution_summary.json` 中的 `articles.total`（本轮检索结果数）
4. 检查 `planning/articles/` 是否有 PDF 文件
5. 读取 `.2-search-planned` 中的 PDF 下载状态

**判定**：

```
本阶段2检索有新结果（iter-{N} articles.total > 0）？
  ├─ 是 → PDF 已下载进 planning/articles/？
  │         ├─ 是 → 运行 paper-pipeline（全Phase，一次性）
  │         └─ 否 → ⛔ 提示用户："检索到 N 篇论文但 PDF 未下载。
  │                      请下载 PDF 到 planning/articles/ 后再继续。
  │                      无法在 PDF 缺失时进入阶段3——缺失 PDF 的文献对话是不完整的，
  │                      后续补 PDF 会导致 Phase 4 全量重跑，浪费 API 成本。"
  └─ 否 → materials 论文数 > .state.json 已处理数？
            ├─ 是 → 有新论文（来自库导入等）。进入阶段3
            └─ 否 → 无新内容可处理。展示选项：
                      B. 跳过阶段3，使用现有文献文件直接进入阶段4
                      C. 强制重跑 stage-b-only
                      D. 其他
```

**与迭代的关系**：迭代后 literature/ 保留但 `.3-dialogue-complete` 已归档。此时 `.state.json` 可能已过期（记录的是旧迭代的处理数），检查以 materials/ 实际论文数为准。

## 学科范围与评估标准

支持所有学科类型，应用相应的选题原则框架：

| 学科类型 | 框架 | 核心特征 | PASS标准 |
|----------|------|----------|----------|
| 自然科学 | SCIENTIFIC | 假设驱动、可证伪、实验可重复 | 总分≥75，各维度≥70 |
| 工程技术 | PRACTICAL | 问题导向、技术可行、应用价值 | 总分≥75，各维度≥70 |
| 社会科学 | SCHOLAR（实证） | 理论对话、实证可检验 | 总分≥75，各维度≥70 |
| 人文学科 | SCHOLAR（阐释） | 文本对话、阐释深度 | 总分≥70，各维度≥70 |
| 跨学科 | 混合框架 | 主学科框架 + 辅助学科框架 | 视主学科 |

**详细原则**：见 [references/02-principles.md](references/02-principles.md)

## 输出文件

| 文件 | 阶段 | 职责 |
|------|------|------|
| `exploration/idea-log.md` | 1 | 记录初始想法、诊断、探索过程 |
| `exploration/concept-boundary-ledger.md` | 1→5 | 核心概念边界账本（跨阶段追踪承重概念的边界演化） |
| `exploration/roundtable-stage1.md` | 1+ | 探索性圆桌记录（多视角冲击） |
| `exploration/.1pp-projected` | 1++ | 锚点：全局库投影完成（指向 fingerprint + 导入摘要） |
| `planning/topic-fingerprint.yaml` | 1++ | 选题检索意图指纹（full 档） |
| `planning/library-prior.yaml` | 1++ | 全局素材库投影（匹配+导入候选） |
| `planning/import-log.jsonl` | 1++ | 从 organized 导入论文的记录 |
| `planning/merged-papers.yaml` | 1++ | 检索基线（materials 论文同步 + 检索合并） |
| `planning/materials-index.json` | 1++ | 素材索引（供 search-planner 去重感知） |
| `planning/search-strategy-v{N}.md` | 2 | 检索策略（search-planner输出） |
| `exploration/.2-search-planned` | 2 | 锚点：检索方向完成（指向 search-strategy + 检索摘要） |
| `literature/literature-matrix.md` | 3 | 文献矩阵（paper-pipeline输出） |
| `literature/research-gap.md` | 3 | 研究空白（paper-pipeline输出） |
| `literature/conversation-position.md` | 3 | 对话定位（paper-pipeline输出） |
| `literature/reading-guide.md` | 3 | 阅读导航（paper-pipeline输出） |
| `exploration/.3-dialogue-complete` | 3 | 锚点：文献对话完成（指向 literature/ + 对话摘要） |
| `exploration/roundtable-stage4.md` | 4a | 验证性圆桌记录（含压力概览 + 专家圆桌记录） |
| `exploration/optimization-notes.md` | 4c | 选题优化讨论记录（含攻核结果） |
| `exploration/research-proposal.md` | 5 | 最终研究方案 |
| `exploration/roundtable-stage5.md` | 5+ | 方案审查圆桌记录（含方案审查概览 + 方法论专家圆桌记录） |
| `exploration/side-note-{N}.md` | 旁注 | 旁注圆桌记录（任意阶段可触发，不推进阶段） |

### 为什么要输出这些文件？

| 文件 | 为什么需要 |
|------|-----------|
| `idea-log.md` | 记录探索历程，方便回溯和续接；防止重复讨论 |
| `concept-boundary-ledger.md` | 单一事实来源，跨阶段追踪概念边界演化；防止"对象稳定但概念未稳"的假稳定 |
| `search-strategy.md` | 指导检索执行，避免盲目检索；支持迭代优化 |
| `literature-matrix.md` | 系统整理文献，发现研究空白和对话位置 |
| `research-gap.md` | 明确创新点，确保研究有价值 |
| `conversation-position.md` | 定位研究与文献的关系，确保理论对话 |
| `optimization-notes.md` | 记录优化决策和理由，防止选题与文献脱节 |
| `research-proposal.md` | 形成完整方案，为后续 research-designer 提供输入 |
| `roundtable-stage1.md` | 圆桌洞见供 search-planner（指导检索方向）和 paper-pipeline（指导文献对话）消费 |
| `roundtable-stage4.md` | 验证性圆桌洞见供 search-planner 和 paper-pipeline 消费 |
| `reading-guide.md` | 帮助用户确定阅读优先级，验证 AI 分析 |
| `roundtable-stage5.md` | 方案审查圆桌记录，供 research-designer 消费；记录了方案的结构弱点和修复决策 |
| `.1pp-projected` / `.2-search-planned` / `.3-dialogue-complete` | 锚点文件：粘性阶段完成证据。迭代时随 exploration/ 归档，保证检测不使用跨轮次陈旧证据 |

## 阶段详细文档（表格导航）⭐

| 阶段 | 任务 | 参考文档 | 自由度 |
|------|------|----------|--------|
| 设计理念 | 为什么这样做 | [00-design-philosophy.md](references/00-design-philosophy.md) ⭐ | - |
| 概念边界 | 为什么+怎么做 | [00c-concept-boundary-philosophy.md](references/00c-concept-boundary-philosophy.md) | - |
| **阶段1** | Idea 协作探索 | [01-phase1-collaborative-exploration.md](references/01-phase1-collaborative-exploration.md) | **高** |
| 状态检测 | 项目状态检测 | [03-project-state-detection.md](references/03-project-state-detection.md) | 低 |
| 阶段2 | 检索方向 | 调用 search-planner | 中 |
| 阶段3 | 文献对话 | 调用 paper-pipeline | 低 |
| 阶段4 | 选题优化 | 见阶段1文档（协作模式） | **高** |
| 阶段5 | 方案形成 | [04-templates.md](references/04-templates.md) | 中 |
| 原则框架 | 选题原则 | [02-principles.md](references/02-principles.md) | - |
| 交互模式 | A/B/C 选项 | [05-interaction-patterns.md](references/05-interaction-patterns.md) | - |
| 完整示例 | 工作流程 | [06-examples.md](references/06-examples.md) | - |
| 迁移模式 | Normalizer（纯格式修补） | [07-legacy-migration.md](references/07-legacy-migration.md) | 中 |
| 迭代机制 | 压缩→归档→从阶段1重开 | [09-iteration.md](references/09-iteration.md) | 中 |
| 概念边界迁移 | 全量数据→重走四问（子模块） | [08-concept-ledger-migration.md](references/08-concept-ledger-migration.md) | - |

## 全局素材库投影（阶段1++ / 阶段4可选）

阶段1+ 探索性圆桌完成后，自动触发全局库投影流程，让新选题感知 organized/ 中的已有论文。

### 阶段1++：投影流程

1. **Claude 生成 `topic-fingerprint.yaml`**（full 档）
   - 填写: core_concepts（含 `novelty: original|established`）, synonyms, research_object, method_tendency, exclusions
   - Schema: `shared/schemas/topic-fingerprint-schema.yaml`
   - ⚠️ 低自由度：严格按 schema 格式
   - ⚠️ **novelty 区分**：`original` 为选题原创概念（预期无直接文献，gap=expected_gap），`established` 为已有学术概念（gap=actionable_gap）；兼容旧格式纯字符串（默认 established）

2. **运行 build_library_prior**
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.build_library_prior topics/<选题>
   ```
   - 基于 fingerprint **内容 hash** 判断新鲜度（替代旧 tier 保护）
   - 自动读取 `materials-index.json` 去重已导入论文
   - Gap 分类：`expected_gap`（原创概念，正常）vs `actionable_gap`（需检索关注）

3. **展示匹配结果** → 向用户展示 library-prior.yaml 的 matched_themes、import_candidates、coverage_assessment

4. **用户确认导入清单** → 用户可删减 import_candidates
   - 如 build_library_prior 跳过（hash 未变），此步骤可跳过

5. **运行 stage_one_plus_plus**（统一 import + sync + index）
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.stage_one_plus_plus topics/<选题>
   ```
   ```bash
   # 迭代场景：无新论文时自动跳过
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.stage_one_plus_plus topics/<选题> --skip-if-no-new
   ```

6. **写锚点文件** `exploration/.1pp-projected`：
   ```markdown
   # 阶段1++ 全局库投影完成
   - 完成时间：<ISO 8601>
   - 指纹文件：planning/topic-fingerprint.yaml
   - 导入论文数：N 篇
   ```

### 锚点文件写入规范（阶段1++/2/3 强制）

粘性阶段（产物在 planning/ 和 literature/，跨迭代保留）完成后，必须在 exploration/ 写入轻量锚点文件作为"本轮已完成"的证据令牌。迭代时锚点随 exploration/ 归档，天然干净。

| 阶段 | 锚点文件 | 写入时机 | 内容 |
|------|---------|---------|------|
| 1++ | `exploration/.1pp-projected` | 全局库投影六步完成 | 完成时间、指纹文件路径、导入论文数 |
| 2 | `exploration/.2-search-planned` | search-planner 输出 search-strategy 后 | 完成时间、strategy 文件路径、检索方向摘要、**PDF 下载状态（已下载数 / 检索保留数）** |
| 3 | `exploration/.3-dialogue-complete` | paper-pipeline 产出 literature/ 6文件后 | 完成时间、literature/ 文件清单、对话摘要 |

锚点文件最小示例：
```markdown
# 阶段X [名称] 完成
- 完成时间：2026-04-27T10:30:00
- 产物：[指向 planning/ 或 literature/ 中文件的路径]
- 摘要：[一句话说明结果]
```

- 论文已导入 `materials/`
- `merged-papers.yaml` 已同步（含 bibkey、authors、year、journal、bibtex）
- `materials-index.json` 已刷新
- `exploration/.1pp-projected` 已写入

### 阶段4可选：重写 fingerprint

如果文献对话后研究问题明显变化，可重写 fingerprint（tier 保持 full），重新 build_library_prior。

### 检查新鲜度

```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.check_prior_freshness topics/<选题>
```

## 协作 Skills

- **调用**: search-planner (阶段2)、paper-pipeline (阶段3)
- **引用**: [roundtable-mechanism.md](../shared/roundtable-mechanism.md)（阶段1+、4a和5+圆桌）、[research-quality-gates.md](../shared/research-quality-gates.md)（红线）
- **输出**: topic-deepener → 选题深化 → research-designer

## 圆桌执行模式

所有圆桌（阶段1+、4a、5+、旁注）**统一使用自由式**——Claude Code 一人分饰多角，学者围绕引导问题自由发言交锋，用户全程参与。

### ⛔ 圆桌交互强制规则

**圆桌讨论必须在对话中逐轮交互，用户参与每一轮后再推进。**

每轮执行顺序：
1. 主持人提出本轮引导问题
2. 学者在对话中**逐一轮流发言**（每人一段，互相回应），用户实时看到
3. **用户回应**：反驳、赞同、指出最有价值的批评、或追问
4. 基于用户回应，学者再交锋（可能 1-3 轮来回）
5. 讨论自然收敛后，主持人总结本轮
6. **用户确认收敛**后，将本轮讨论追加写入文件

**⛔ 禁止**：
- 预先模拟全部学者的全部发言并一次性写入文件
- 跳过用户参与步骤直接"产出"完整圆桌记录
- 把圆桌当作写作练习——圆桌是**对话**，文件是对话结束后的**记录**

**违反此规则的后果**：用户被排除在讨论之外，圆桌沦为 AI 自说自话的形式主义——这是圆桌机制最根本的设计失败。

### 多议题圆桌文件写入策略

多议题圆桌（阶段4a/5+）的文件写入方式：

1. **压力概览 + 选人**：一次性写入 roundtable-stage4.md 的开场部分（让文件有结构）
2. **每攻击向量**：在对话中交互讨论，收敛后**追加**写入该攻击向量的讨论记录
3. **开放轮 + 覆盖检查**：同上，交互后追加
4. **知识网络 + 暂定立场**：最后追加写入

这确保：(a) 用户全程参与每轮讨论 (b) 文件随讨论推进逐步增长 (c) 不会出现"AI 写完整个文件然后展示给用户"的情况。

### 单议题圆桌（阶段1+ 探索性圆桌、旁注圆桌）

一个引导问题，一轮或多轮自由讨论。

1. **选人**：选择 3-5 位学者（具体人名），形成张力网络
2. **第一轮发言**：主持人提出引导问题，各位学者依次发表初始立场
3. **用户参与**：用户回应、反驳、或指出哪位学者的批评最有价值
4. **后续轮次**：基于用户回应，学者之间产生交锋，深入裂缝
5. **收敛与记录**：识别共识/分歧 + 未解决问题归属决策

详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) 自由式每轮流程。

### 多议题圆桌（阶段4a 验证性圆桌、阶段5+ 方案审查圆桌）

多个攻击向量需要系统覆盖 = **自由式圆桌 × N轮**，每轮换一个引导问题。每轮的内部执行与单议题圆桌完全一致——所有学者参与、自由交锋、主持总结。

完整流程：压力概览（一次性展示全部攻击向量）→ 对每个攻击向量执行一轮自由式圆桌 → 开放轮（交叉洞见）→ 覆盖检查。详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) 多议题圆桌。

### 可选模式：多 LLM 协作（collab）

当用户明确要求"调用多个模型"时，可使用多 LLM 协作模式，调用外部 LLM（GPT-4o/Gemini/DeepSeek 等）扮演不同角色。

**启用条件**：仅在用户明确要求时使用，不作为默认模式。

**局限性**：
- 角色为通用标签（domain_critic/methodology_auditor/outsider），不如手动选具体学者精准
- 并行调用缺乏交互——各模型独立发言，无法形成真正的交锋
- 用户无法在轮次间参与，讨论深度受限

**调用方式**（用户要求时）：

```bash
# 完整圆桌（所有角色并行）
PYTHONPATH=.claude/skills uv run python -m shared.scripts.collaboration_executor \
  --workflow .claude/skills/topic-explorer/workflows/stage4a-roundtable.yaml \
  --topic topics/<选题> \
  --prompt "基于文献综述的发现，你的研究方案最致命的弱点在哪里？"
```

**职责边界**：

| 职责 | 执行者 | 原因 |
|------|--------|------|
| 选专家、构造讨论问题 | Claude Code | 需理解讨论走向 |
| 并行调用多模型 API | executor (Python) | LLMClient 并发控制 |
| 综合发言、找裂缝、追问 | Claude Code | 需理解内容、动态决策 |
| 写文件、更新状态 | Claude Code | 原生能力 |

## 攻核验证机制（阶段4b）

圆桌（4a）完成后自动触发。对着研究问题的核心前提，问一个让前提自爆的问题。

**三种结果路由**：
- **A. 扛住了** → 置信度+1，进入阶段4c选题优化
- **B. 变形了** → 问题重新表述，回到4a圆桌再验证
- **C. 碎了** → 不是失败：碎片指向一个没看到过的更值得研究的问题，回到阶段1或阶段3重新定位

**红线**：攻核结果必须明确判定（扛住/变形/碎了），不允许含糊跳过。详见 [research-quality-gates.md](../shared/research-quality-gates.md)

## 关键设计原则

### 概念边界清晰化原则

选题 = 确定研究对象的价值 + 确定研究对象的概念边界。

**承重概念**（load-bearing concept）= 直接出现在 RQ/假设/核心论点中的概念。只处理 2-4 个，不处理所有名词。

**递进状态**：
- `provisional`（阶段1）：直觉性工作假设，允许家族相似式定义，允许灰区
- `search-informed`（阶段2）：检索消歧后的调整
- `calibrated`（阶段3-4）：文献校准后的研究边界
- `finalized`（阶段5）：定稿，写入研究方案

**详细说明**：见 [00c-concept-boundary-philosophy.md](references/00c-concept-boundary-philosophy.md)

### ⚠️ Full Assessment 的正确使用

**作为诊断工具，而非评判标准**：
- ✅ 识别idea的潜力和短板
- ✅ 指出哪些方面可以改进
- ❌ 不必追求完美分数
- ❌ 不用作否定idea的理由

### ⚠️ 关于放弃（最后手段）

只在充分探索多个角度后仍无价值时，才建议放弃。

**放弃前检查清单**：
- [ ] 探索了至少3个不同的聚焦方向
- [ ] 尝试了至少2种不同的研究类型
- [ ] 用户理解了为什么难以转化为有价值的研究

---

## 设计理念（简要）

### 核心理念

| 理念 | 为什么 |
|------|--------|
| **阶段1不依赖论文检索** | 研究初始阶段依赖好的直觉，论文是验证工具不是判断依据 |
| **AI是协作思考者** | 研究者的洞察力比现有文献更重要，AI帮助发掘价值而非否定 |
| **Full Assessment是诊断工具** | 分数帮助聚焦讨论，不是评判idea价值的标准 |
| **防止跳过阶段4** | 文献对话后需要基于发现调整选题，否则选题与文献脱节 |
| **idea-log 实时写入** | 对话中每轮 AI 回复和用户回答都立即追加到 idea-log，不事后重写 |

**详细设计理念**：见 [00-design-philosophy.md](references/00-design-philosophy.md) ⭐
