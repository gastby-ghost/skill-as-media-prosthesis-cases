---
name: topic-explorer
description: 学术研究选题打磨系统，通过协作式批判对话探索和优化选题。使用场景：(1) 从模糊idea协作探索为有价值的研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案，(4) 迭代选题（压缩已有信息为起点，从阶段1重新开始），(5) 接收 research-designer 的设计阶段反馈并同步修订 proposal、concept-boundary-ledger、optimization-notes，(6) 接收晚到想法并生成 insight packet，先评估影响等级再决定是否进入 research-iterator 路由。支持所有学科。触发命令：「选题探索 [想法]」「优化选题 [题目]」「继续选题」「迭代选题 [选题路径]」「迁移选题 [选题路径]」「盘查术语债务 [选题路径]」「接收设计反馈 [选题路径]」「评估想法 [选题路径] [想法]」。调用关系：阶段1嵌入探索性圆桌，阶段2调用search-planner，阶段3调用paper-pipeline，阶段4嵌入验证性圆桌+攻核验证，阶段5嵌入方案审查圆桌，输出完整 exploration dossier 供 research-designer 使用，并可接收 design 阶段反写。引用 shared/roundtable-mechanism.md 和 shared/research-quality-gates.md。
---

# 选题探索与优化

## 核心职责

- **协作探索**如何让研究最有价值
- **概念边界清晰化**——贯穿五阶段的语义工作线
- **术语债务追踪**——小众概念不欠解释，欠的记债、该还的还；讨论中微解释（1-3句），关键节点清债务
- **核心理念**：研究初始阶段依赖**好的直觉**，而非论文
- **AI角色**：协作思考者，帮助用户发掘idea的最大价值
- **最终输出**：`exploration/research-proposal.md` + `exploration/concept-boundary-ledger.md` + `exploration/optimization-notes.md` + 阶段圆桌记录，作为 research-designer 的完整上游 dossier

## 触发命令

```bash
选题探索 [想法]        # 完整流程，从阶段1协作探索开始
优化选题 [题目]        # 聚焦阶段4
继续选题 / 选题状态    # 续接现有项目（断点续传，不归档）
迭代选题 [选题路径]    # 压缩现有信息为起点，从阶段1重新开始（统一迁移和迭代）
讨论 [想法]            # 旁注圆桌：任意阶段随时开一个轻量级圆桌讨论想法
盘查术语债务 [选题路径] # 扫描已有选题文件，抽取候选概念分级，建立 terminology-debt.md
接收设计反馈 [选题路径] # 读取 design/ 产物，反写 exploration/ 上游产物
评估想法 [选题路径] [想法] # 晚到想法接收：先做影响分级，再决定是否进入迭代路由
```

## 快速开始

每次进入首先运行状态检测脚本，然后根据输出的阶段信息确定下一步操作：

```bash
uv run python .claude/skills/topic-explorer/scripts/detect_state.py topics/<选题>
```

脚本实现三层检测模型（详见 [03-project-state-detection.md](references/03-project-state-detection.md) 的设计原理）：

| 层 | 职责 | 实现 |
|----|------|------|
| **第零层** | 阻断型前置检查（旧格式、缺 ledger、无 project.json） | 脚本输出 `layer0.blockers`，非空则必须先解决 |
| **第一层** | 阶段判定（从高到低检查 exploration/ 文件证据） | 脚本输出 `layer1.current_stage` + `next_action` |
| **第二层** | 上下文修饰（迭代标记、provisional 待回访、ledger 过期、跨选题信号等） | 脚本输出 `layer2.modifiers`，不影响阶段，仅添加注意事项 |

脚本输出的 `roundtable_triggers` 指示当前应触发的圆桌及其条件。阶段2完成时额外输出 `stage3_entry_check`（论文增量检测 + 选项路由）。

## 五阶段流程

| 阶段 | 任务 | 输出 | 自由度 | 关键约束 |
|------|------|------|--------|----------|
| 1. Idea **协作探索** | 确定研究对象 + 深度讨论 | `exploration/idea-log.md` + `exploration/concept-boundary-ledger.md` | **高** | **必须确定研究对象 + 建立承重概念边界假设(provisional)** |
| 1+. **探索性圆桌** | 多视角冲击原始想法 | `exploration/roundtable-stage1.md` + 写入 ledger（暂定立场） | 中 | 触发条件：idea-log `最终决定` = 继续探索；收尾含归属决策（🟢立即拍板/🟡文献后回访/🔴待检索）；引用 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) |
| 1++. **全局库投影** | 生成 fingerprint + library-prior | `planning/topic-fingerprint.yaml` + `planning/library-prior.yaml` + `exploration/.1pp-projected` | 低 | ⚠️ 脚本调用，完成写锚点 |
| 2. 检索方向 | → 调用 search-planner | `planning/search-strategy-v{N}.md` + `exploration/.2-search-planned` | 中 | 消费 ledger 检索消歧信息；完成写锚点 |
| 3. 文献对话 | → 调用 paper-pipeline | `literature/` 6文件 + `exploration/.3-dialogue-complete` | 低 | 更新 ledger 至 search-informed；⚠️ 进入前强制阶段3入口检查（脚本 `stage3_entry_check`）；⚠️ 比较 ledger_hash——不一致则提示重跑 stage-b-only |
| 4a. **验证性圆桌** | 多议题自由式圆桌 | `exploration/roundtable-stage4.md` | 中 | ①压力概览 ②逐向量自由式圆桌 ③覆盖检查；详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) |
| 4b. **攻核验证** | 单点深层爆破核心前提 | （结果写入 optimization-notes） | 低 | 4a 完成后自动链式触发，三种结果路由 |
| 4c. 选题优化 | 协作式讨论 | `exploration/optimization-notes.md` | **高** | **检查研究对象一致性 + 概念边界校准(calibrated)** |
| 5. 方案形成 | 协作式讨论 | `exploration/research-proposal.md` | 中 | 定稿概念边界(finalized)；⚠️ 详细度要求见下方 |
| 5+. **方案审查圆桌** | 多议题自由式圆桌 | `exploration/roundtable-stage5.md` | 中 | 触发条件：`research-proposal.md` 存在；详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) |

### 各阶段的目标与原因

| 阶段 | 目标（做什么） | 为什么要做 |
|------|---------------|-----------|
| **1. 协作探索** | 从模糊idea到有价值的研究问题 | 研究者的洞察力比文献更重要；过早检索会限制思维 |
| **1+. 探索性圆桌** | 多视角冲击原始想法，暴露盲区 | 一对一讨论容易"Claude顺着用户想"，圆桌强制不同立场交锋；收尾引入归属决策 |
| **2. 检索方向** | 生成验证直觉的检索策略 | 只在有价值的方向上投入检索成本；圆桌暴露的盲区指导检索方向 |
| **3. 文献对话** | 理解文献、发现空白、定位研究 | 找到创新点；确保研究与现有文献对话 |
| **4a. 验证性圆桌** | 多议题自由式圆桌，所有学者参与交锋 | 确保文献问题不被跳过；每轮自然收敛后进入下一向量 |
| **4b. 攻核验证** | 单点深层爆破核心前提 | 圆桌暴露弱点在哪，攻核测试弱点是否致命 |
| **4c. 选题优化** | 基于圆桌+攻核结果调整选题 | 确保选题经过了真实压力测试而非只是讨论 |
| **5. 方案形成** | 整合成完整研究方案 | 形成可执行的计划；为 research-designer 提供输入 |
| **5+. 方案审查圆桌** | 多议题自由式圆桌，同4a模式 | 方案写完不等于方案可用；需要外部视角检验主轴聚焦等7个维度 |

### ⚠️ 阶段5方案详细度要求

研究方案必须达到 epoch-001/epoch-002 的详细级别。**方案不是骨架——是填了肉的可执行计划。**

**理论框架节**（第四节）是方案核心，不能只罗列理论名称。必须包含：
1. **理论定位**：理论来源（继承还是建构？为什么是这个而非其他？）
2. **领域操作化**（最关键）：每个理论前提在研究对象域中对应什么可观察现象？不是说"在我要分析的案例中找什么"
3. **与文献的理论对话**：继承什么/拒绝什么/补充什么。列出明确不使用的理论及理由。列出已规避的理论陷阱
4. **认识论框架**（如知识声称非标准"假设检验"）：正面说清楚知识声称是什么
5. **理论贡献**：具体的——"将X从Y降尺度到Z"而非"提供了框架"

其他节同样需要详细填充（文献综述含 @citekey 引用、方法含案例选择标准和操作化、局限性命名具体而非模板化）。模板见 `templates/research-proposal.md.template`。

## research-designer 交接与回流

### 交接原则

阶段5结束时，`exploration/` 必须足以让 research-designer 不重新发明选题：

- `research-proposal.md` 是当前方案权威，必须包含最终研究对象、RQ、论点/假设、理论定位、研究思路、可行性与局限。
- `concept-boundary-ledger.md` 是承重概念定义权威，proposal 只放最终摘要。
- `optimization-notes.md` 解释“为什么变成现在这样”，尤其是研究对象、RQ、理论框架和方法的关键调整。
- `roundtable-stage4.md` / `roundtable-stage5.md` 保存已裁决弱点；后续设计阶段默认继承这些裁决。
- `project.json.related_topics` 声明可供设计阶段操作化验证或应用端试测的关联选题。

### 设计反馈回流

当 research-designer 在方法选择、文献校准、设计审查或操作化包中发现上游方案需要修订时，topic-explorer 必须接收并归档，不得只让 `design/` 漂移：

| 反馈类型 | topic-explorer 更新 |
|---------|---------------------|
| 研究对象/RQ/核心论点变化 | 更新 `research-proposal.md` 对应节 + changelog |
| 承重概念定义、not-X、适用条件变化 | 更新 `concept-boundary-ledger.md`；proposal “核心概念边界”同步摘要 |
| 方法框架被设计阶段推翻或细化 | 更新 proposal 第5节“研究思路” |
| 发现选题优化遗漏的致命弱点 | `optimization-notes.md` 追加“设计阶段反馈”；重大时回到阶段4c/5 |
| 操作化包形成稳定接口 | ledger 记录设计端定义，proposal 指向 `design/operationalization/` |

反馈写入格式：

```markdown
## 设计阶段反馈（research-designer, YYYY-MM-DD）

- **来源文件**：[design/research-plan.md / roundtable-design-review.md / operationalization/spec.md]
- **反馈类型**：[RQ / 概念边界 / 方法 / 理论定位 / 可行性]
- **需要修订的上游结论**：[...]
- **修订内容**：[...]
- **是否需要重开阶段**：[否 / 回阶段4c / 回阶段5 / 另开迭代]
```

若反馈会改变研究对象或主 RQ，必须让用户确认后再反写。

## 旁注圆桌（任意阶段可用）

用户可用 `讨论 [想法]` 触发旁注圆桌——2-3位专家围绕想法的多角度价值进行探索性交锋。**不推进阶段**，不影响状态检测。

| 维度 | 主流程圆桌 | 旁注圆桌 |
|------|-----------|---------|
| 核心 | "最致命的弱点？" | "最值得探索的角度？" |
| 专家 | 3-5 | 2-3 |
| 压力概览 | 有 | 无 |
| 文献知情 | 按阶段 | 自适应（阶段3+且相关时） |

**流程**：定位意图 → 自由式圆桌（复用 [roundtable-mechanism.md](../shared/roundtable-mechanism.md)）→ 归属决策

**归属选项**：A. 融入选题（AI 建议目标文件，用户确认） / B. 记为旁注 / C. 另立选题 / D. 归档

**输出**：`exploration/side-note-{N}.md`（不参与阶段判定）。详见 [05-interaction-patterns.md](references/05-interaction-patterns.md) 模式 8。

## 晚到想法接收（Insight Intake）

当用户在选题已进入文献对话、设计、论证或写作阶段后提出新想法，且该想法可能影响主线时，不得直接改 `research-proposal.md`、`research-plan.md` 或 `arguments.yaml`。先生成 `exploration/insights/insight-{YYYYMMDD}-{N}.md`，完成影响分级和路由建议。

**定位**：Insight Intake 介于旁注圆桌和 research-iterator 之间。旁注圆桌适合“讨论一个角度”；insight packet 适合“这个想法可能进入主线，需要判断影响面”；iteration-packet 适合“已经确认要改某一层”。

**状态枚举**：

| status | 含义 |
|--------|------|
| `captured` | 已记录原始想法，尚未评估 |
| `assessed` | 已完成影响分级，等待用户确认 |
| `routed` | 已交给 research-iterator 或目标 skill |
| `applied` | 已被吸收到主线文件 |
| `archived` | 保留但不进入主线 |
| `forked` | 另立选题或子项目 |

**影响分级**：

| level | 影响面 | 推荐处理 |
|-------|--------|----------|
| `L0` | 写作表达、例子、后续素材 | 保留为 insight，写作时吸收 |
| `L1` | 分论点、反驳、案例解释 | `revise_arguments` |
| `L2` | 方法设计、操作化维度、案例选择 | `revise_design` |
| `L3` | 研究对象、主 RQ、核心概念、主轴命题 | `revise_topic`，必须用户确认 |
| `L4` | 已不是补充，而是新选题 | `split_project`，必须用户确认 |

**模板**：优先使用 `templates/insight.md.template`。

参考结构：

```markdown
---
id: insight-YYYYMMDD-N
status: captured
created: YYYY-MM-DD
source: user_insight
impact_level: unknown
recommended_route: unknown
---

# Insight

## 1. Raw Idea

> 用户原始想法

## 2. Affected Surface

- [ ] writing_expression
- [ ] case_or_example
- [ ] argument_structure
- [ ] core_claim
- [ ] concept_definition
- [ ] research_object
- [ ] research_question
- [ ] method_design
- [ ] evidence_base

## 3. Impact Assessment

| 维度 | 判断 |
|------|------|
| 是否改变研究对象 | no / possible / yes |
| 是否改变主 RQ | no / possible / yes |
| 是否改变核心命题 | no / possible / yes |
| 是否改变方法设计 | no / possible / yes |
| 是否需要补文献 | no / possible / yes |
| 是否适合另立选题 | no / possible / yes |

## 4. Route Decision

- recommended_route: keep_as_note | revise_arguments | revise_design | revise_topic | refresh_literature | split_project
- rationale:

## 5. User Decision

用户确认：

## 6. Application Log

最终影响文件：
```

**执行规则**：

1. `L0` 不启动 research-iterator；保持 `status: archived` 或在写作时标记 `applied`。
2. `L1/L2` 可在用户确认后生成 `output/iteration-packet.md`，`trigger.source = user_insight`，并在 trigger 中引用 insight 文件。
3. `L3/L4` 必须先向用户说明将改变选题身份或主线结构，确认后才能路由。
4. 若 insight 改动 exploration/ 上游文件，必须触发重新测量：`arguments-generator` 重新生成 `argument-error-signal.yaml`，再由 `research-iterator` 判断是否继续修复。
5. `exploration/insights/` 不参与阶段判定，但随 exploration/ 上下文加载时应扫描摘要，防止已确认的新想法被遗忘。

## 迭代机制

`迭代选题` = **压缩 → 归档 → 重开**。三层 brief 结构（选题核心 / 研究框架 / 经验教训），生成时打开 `templates/iteration-brief.md.template` 逐节处理。**⛔ 反空规则**：任何节只有标题没有正文 = 生成失败。

关键设计：brief 位于 exploration/ 内随全量加载；文献洞见**内化**为知识，不搬运文献文件；literature/ 和 planning/ 保留原位但允许新轮次覆盖。详见 [09-iteration.md](references/09-iteration.md)。

## 选题关联机制

通过 `project.json` 的 `related_topics` 声明知识依赖：

```json
{
  "related_topics": [
    {"path": "topics/人机物共进化传播史", "role": "提供历史经验规律"}
  ]
}
```

`role` 是给人读的，系统只消费 `path`。

**建立关联（两种方式）**：
- **方式A**：讨论中用户提及另一个选题名 → 子串匹配检测 → 询问是否关联
- **方式B**：`继续选题` 时扫描未关联选题，询问用户（全部已关联则跳过）

**上下文加载**：关键节点自动加载关联选题（最多2个文件/选题：proposal/idea-log + research-gap，只读）。每个阶段开始处生成"关联选题感知摘要"。各阶段加载策略见「上下文加载策略」节。

**跨选题信号**：当讨论可能影响关联选题的概念时，写入 `exploration/.signals/` 传递洞察。写入端在自然完成点询问（阶段1+圆桌收尾/4a每轮小结/4b攻核结果/4c概念校准），接收端在状态检测 Layer 2 提示处理（接受/拒绝/讨论）。决定权属于接收方。完整协议见 [12-cross-topic-signals.md](references/12-cross-topic-signals.md)。

### 研究对象一致性原则

**核心要求**：所有研究内容应围绕一个明确的研究对象展开。

| 概念 | 说明 |
|------|------|
| **研究对象** | 被研究的核心实体（人、群体、组织、现象、文本等） |
| **研究主题** | 关于研究对象的什么方面 |
| **研究问题** | 关于主题的具体问题 |

- 研究对象应在阶段1早期确定
- 后续讨论应围绕同一研究对象展开
- 如需变化研究对象，需要明确讨论和确认

详见 [00b-research-object-philosophy.md](references/00b-research-object-philosophy.md)。

## 圆桌触发规则

**"自动触发"= 系统检测到条件满足后主动提议，告知用户目的并获得确认后开始。**

| 圆桌 | 执行方式 | 触发条件 | 链式后续 |
|------|---------|----------|----------|
| 阶段1+ 探索性圆桌 | **单议题自由式** | idea-log `最终决定` = 继续探索 | 完成后触发 1++ |
| 阶段3→4 provisional 回访 | — | `.3-dialogue-complete` 存在 + ledger 有 provisional 项 | 完成后进入 4a |
| 阶段4a 验证性圆桌 | **多议题自由式** | provisional 立场回访完成 | 完成后自动触发 4b |
| 阶段5+ 方案审查圆桌 | **多议题自由式** | research-proposal.md 存在 | 完成后更新 proposal |

## 上下文加载策略

| 目录 | 加载策略 | 说明 |
|------|----------|------|
| `exploration/` | **全阶段全量** | 每次进入任何阶段读取所有 .md 文件（含 iteration-brief.md） |
| `concepts/` | **按需** | 概念学习笔记；默认不加载，仅在需要深入理解某概念时读取对应 `<slug>.md` |
| `exploration/.signals/` | **按需** | status=pending 的信号在加载时注入上下文 |
| `literature/` | **按需** | 阶段4a 需要；其他阶段按需 |
| `<related_topics>/` | **按阶段按需** | 仅当 project.json 有 related_topics，最多2文件/选题，只读 |

### 术语债务追踪

小众概念进入讨论时，**讨论中不打断，讨论后不遗忘，学习后持久化**。三层机制各司其职：

| 层 | 场景 | 产出 | 详细度 |
|---|---|---|---|
| **L1 现场微解释** | 概念首次出现，嵌入对话 | 2-3 句：直觉 + 相关性 + 最短例子 | 够用即可，不求精确 |
| **L2 术语债务清单** | 关键节点追加到 `exploration/terminology-debt.md` | 一行表格：概念名、等级(A/B)、原因 | 只记债，不展开 |
| **L3 概念学习笔记** | 讨论后集中学习，写入 `concepts/<slug>.md` | 长文：完整章节 | 详尽，追求学明白 |

**三层之间的详细度梯度**（AI 必须自觉遵守）：

| 层级 | 解释深度 | 例子数量 | 允许不精确？ |
|------|---------|---------|------------|
| L1 | 直觉层面 | 1 个最短例子 | ✅ 允许 |
| 用户追问时 | 直觉 + 简要学术定位 | 1 个具体例子 | ⚠️ 标注”待文献确认” |
| L3 笔记 | 直觉 → 例子 → 学术定义 → 误解 → 近邻区别 → 选题影响 | 2+ 个（日常 + 贴近选题） | ❌ 不确定处必须标注 |

**L1 格式**（嵌入对话，不打断）：
```
【概念微释】”二阶观察”：不是看对象本身，而是看”别人怎么看对象”。
例：研究”算法偏见”时，不直接分析算法，而是分析公众如何谈论算法偏见。
和我们相关：研究可能从”技术是什么”转向”人们如何理解技术”。先记为待展开。
```

**L2 债务清单**（`exploration/terminology-debt.md`）：
- 等级 A = 不懂无法判断选题方向 / B = 影响讨论但非主轴 / C = 背景术语（不入清单）
- 所有入清单的概念（A+B），讨论后默认写入 L3 笔记
- 末尾含”下次讨论提醒”

**L3 学习笔记**（`concepts/<slug>.md`，模板 `templates/concept-learning-note.md.template`）：
- 定位：”我们在这次选题中怎样遇到并理解了它”，不是百科
- 章节：遇到背景 → 直觉理解 → 例子（2+个）→ 学术定义 → 常见误解 → 近邻区别 → 选题影响 → 使用边界 → 参考
- 详细度：必须比对话中的任何解释都更完整；对话中没展开的在此补全

**学习时间——每次 L2 记债后主动提议**（详见 [05-interaction-patterns.md](references/05-interaction-patterns.md) 模式 9）：
```
本轮新增 X 个术语债务（A 级 Y 个，B 级 Z 个）。
A. 进入学习时间——逐个写笔记
B. 先继续，积累后一起学
C. 暂不学，债务保留（下次继续选题时 pending 项会自动提醒）
```
选 A 时按 A→B 顺序逐概念处理：对话中详解 → 确认理解 → 写入文件 → debt 状态更新为 `note-written`。

**与 concept-boundary-ledger 的分工**：
- Ledger → “本研究怎么界定和使用该概念”（研究工具）
- Debt → “哪些概念用户还没理解”（学习追踪）
- Note → “这个概念本身怎样学懂”（教学工具）

**已有选题迁移**：`盘查术语债务 [选题路径]` 命令，或 `继续选题` 时自动触发。扫描 exploration/ 抽取 → 分级 → 建表。

### 阶段3入口检查（阶段2→3 时强制）

阶段2完成进入阶段3前，脚本 `stage3_entry_check` 输出论文增量检测结果。关键规则：

- **PDF 下载门禁**：本轮检索有新结果但 PDF 未下载 → ⛔ 禁止进入 Phase 4。正确顺序：全部 PDF → Phase 1-3 → 全部论文就绪 → Phase 4 一次性完成
- **无新内容时的选项**：B.跳过阶段3 / C.强制重跑 stage-b-only / D.其他
- **迭代关系**：迭代后 literature/ 保留但锚点已归档，检查以 materials/ 实际论文数为准

## 学科范围与评估标准

| 学科类型 | 框架 | PASS标准 |
|----------|------|----------|
| 自然科学 | SCIENTIFIC | 总分≥75，各维度≥70 |
| 工程技术 | PRACTICAL | 总分≥75，各维度≥70 |
| 社会科学 | SCHOLAR（实证） | 总分≥75，各维度≥70 |
| 人文学科 | SCHOLAR（阐释） | 总分≥70，各维度≥70 |
| 跨学科 | 混合框架 | 视主学科 |

**详细原则**：见 [references/02-principles.md](references/02-principles.md)

## 输出文件

| 文件 | 阶段 | 职责 |
|------|------|------|
| `exploration/idea-log.md` | 1 | 记录初始想法、诊断、探索过程 |
| `exploration/concept-boundary-ledger.md` | 1→5 | 核心概念边界账本（跨阶段追踪） |
| `exploration/terminology-debt.md` | 全阶段 | 术语债务清单（随 exploration/ 全量加载，追踪待解释概念及其等级） |
| `concepts/<slug>.md` | 全阶段 | 概念学习笔记（按需读取，仅当债务等级A/用户要求/第三次出现时创建） |
| `exploration/roundtable-stage1.md` | 1+ | 探索性圆桌记录 |
| `exploration/.1pp-projected` | 1++ | 锚点：全局库投影完成 |
| `planning/topic-fingerprint.yaml` | 1++ | 选题检索意图指纹（full 档） |
| `planning/library-prior.yaml` | 1++ | 全局素材库投影 |
| `planning/search-strategy-v{N}.md` | 2 | 检索策略 |
| `exploration/.2-search-planned` | 2 | 锚点：检索方向完成 |
| `literature/` (6文件) | 3 | 文献对话（paper-pipeline 输出） |
| `exploration/.3-dialogue-complete` | 3 | 锚点：文献对话完成 |
| `exploration/roundtable-stage4.md` | 4a | 验证性圆桌记录 |
| `exploration/optimization-notes.md` | 4c | 选题优化讨论（含攻核结果） |
| `exploration/research-proposal.md` | 5 | 最终研究方案 |
| `exploration/roundtable-stage5.md` | 5+ | 方案审查圆桌记录 |
| `exploration/side-note-{N}.md` | 旁注 | 旁注圆桌记录（不推进阶段） |
| `exploration/insights/insight-{YYYYMMDD}-{N}.md` | 晚到想法 | 新想法影响分级与路由记录（不推进阶段） |

### 为什么要输出这些文件

| 文件 | 为什么需要 |
|------|-----------|
| `idea-log.md` | 记录探索历程，方便回溯和续接；防止重复讨论 |
| `concept-boundary-ledger.md` | 单一事实来源，跨阶段追踪概念边界演化；防止"对象稳定但概念未稳"的假稳定 |
| `terminology-debt.md` | 追踪"哪些概念用户还没理解"，防止 AI 在模糊地基上推进讨论 |
| `concepts/` | 保存概念学习笔记（仅当债务需要偿还时），是讨论的学习痕迹而非百科 |
| `search-strategy.md` | 指导检索执行，避免盲目检索；支持迭代优化 |
| `literature-matrix.md` | 系统整理文献，发现研究空白和对话位置 |
| `research-gap.md` | 明确创新点，确保研究有价值 |
| `conversation-position.md` | 定位研究与文献的关系，确保理论对话 |
| `optimization-notes.md` | 记录优化决策和理由，防止选题与文献脱节 |
| `research-proposal.md` | 形成完整方案，为后续 research-designer 提供输入 |
| `insights/` | 保存晚到想法的影响评估，避免直接污染主线文件，也避免有价值想法被旁注化后遗忘 |
| `roundtable-stage1.md` | 圆桌洞见供 search-planner 和 paper-pipeline 消费 |
| `roundtable-stage4.md` | 验证性圆桌洞见供 search-planner 和 paper-pipeline 消费 |
| `reading-guide.md` | 帮助用户确定阅读优先级，验证 AI 分析 |
| `roundtable-stage5.md` | 方案审查圆桌记录，供 research-designer 消费 |
| `.1pp-projected` / `.2-search-planned` / `.3-dialogue-complete` | 锚点文件：粘性阶段完成证据。迭代时随 exploration/ 归档，保证检测不使用跨轮次陈旧证据 |

## 全局素材库投影（阶段1++ / 阶段4可选）

阶段1+ 圆桌完成后自动触发：

1. **Claude 生成 `topic-fingerprint.yaml`**（full 档，按 `shared/schemas/topic-fingerprint-schema.yaml`，novelty 区分 original/established）
2. **运行 build_library_prior**：`PYTHONPATH=.claude/skills uv run python -m shared.scripts.build_library_prior topics/<选题>`
3. **展示匹配结果** → 用户确认导入清单
4. **运行 stage_one_plus_plus**：`PYTHONPATH=.claude/skills uv run python -m shared.scripts.stage_one_plus_plus topics/<选题>`（迭代场景加 `--skip-if-no-new`）
5. **写锚点文件** `exploration/.1pp-projected`

### 阶段4可选：重写 fingerprint

如果文献对话后研究问题明显变化，可重写 fingerprint（tier 保持 full），重新 build_library_prior。

### 检查新鲜度

```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.check_prior_freshness topics/<选题>
```

### 锚点文件写入规范（阶段1++/2/3 强制）：

| 阶段 | 锚点文件 | 写入时机 | 内容 |
|------|---------|---------|------|
| 1++ | `.1pp-projected` | 全局库投影六步完成 | 完成时间、fingerprint 路径、导入论文数 |
| 2 | `.2-search-planned` | search-planner 输出后 | 完成时间、strategy 路径、检索摘要、**PDF 下载状态** |
| 3 | `.3-dialogue-complete` | paper-pipeline 产出 6 文件后 | 完成时间、literature/ 文件清单、对话摘要 |

## 阶段详细文档导航 ⭐

| 阶段 | 任务 | 参考文档 | 自由度 |
|------|------|----------|--------|
| 设计理念 | 为什么这样做 | [00-design-philosophy.md](references/00-design-philosophy.md) ⭐ | - |
| 概念边界 | 为什么+怎么做 | [00c-concept-boundary-philosophy.md](references/00c-concept-boundary-philosophy.md) | - |
| **阶段1** | Idea 协作探索 | [01-phase1-collaborative-exploration.md](references/01-phase1-collaborative-exploration.md) | **高** |
| 状态检测 | 脚本调用 | [03-project-state-detection.md](references/03-project-state-detection.md) | 低（脚本确定性） |
| 阶段2 | 检索方向 | 调用 search-planner | 中 |
| 阶段3 | 文献对话 | 调用 paper-pipeline | 低 |
| 阶段4 | 选题优化 | 见阶段1文档（协作模式） | **高** |
| 阶段5 | 方案形成 | [04-templates.md](references/04-templates.md) | 中 |
| 原则框架 | 选题原则 | [02-principles.md](references/02-principles.md) | - |
| 交互模式 | A/B/C 选项 | [05-interaction-patterns.md](references/05-interaction-patterns.md) | - |
| 完整示例 | 工作流程 | [06-examples.md](references/06-examples.md) | - |
| 迁移模式 | Normalizer | [07-legacy-migration.md](references/07-legacy-migration.md) | 中 |
| 迭代机制 | 压缩→归档→重开 | [09-iteration.md](references/09-iteration.md) | 中 |
| 概念边界迁移 | 全量数据→重走四问 | [08-concept-ledger-migration.md](references/08-concept-ledger-migration.md) | - |
| 跨选题信号 | 信号写入与接收协议 | [12-cross-topic-signals.md](references/12-cross-topic-signals.md) | - |

## 协作 Skills

- **调用**: search-planner (阶段2)、paper-pipeline (阶段3)
- **引用**: [roundtable-mechanism.md](../shared/roundtable-mechanism.md)、[research-quality-gates.md](../shared/research-quality-gates.md)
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

1. 压力概览 + 选人：一次性写入开场部分
2. 每攻击向量：对话中交互讨论，收敛后**追加**写入
3. 开放轮 + 覆盖检查：同上，交互后追加
4. 知识网络 + 暂定立场：最后追加

详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md)。

### 可选模式：多 LLM 协作（collab）

当用户明确要求"调用多个模型"时，可使用多 LLM 协作模式，调用外部 LLM（GPT-4o/Gemini/DeepSeek 等）扮演不同角色。

**启用条件**：仅在用户明确要求时使用，不作为默认模式。

**局限性**：
- 角色为通用标签（domain_critic/methodology_auditor/outsider），不如手动选具体学者精准
- 并行调用缺乏交互——各模型独立发言，无法形成真正的交锋
- 用户无法在轮次间参与，讨论深度受限

**调用方式**（用户要求时）：
```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.collaboration_executor \
  --workflow .claude/skills/topic-explorer/workflows/stage4a-roundtable.yaml \
  --topic topics/<选题> \
  --prompt "..."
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
- **A. 扛住了** → 置信度+1，进入阶段4c
- **B. 变形了** → 问题重新表述，回到4a再验证
- **C. 碎了** → 碎片指向更值得研究的问题，回到阶段1或3重新定位

**红线**：攻核结果必须明确判定（扛住/变形/碎了），不允许含糊跳过。详见 [research-quality-gates.md](../shared/research-quality-gates.md)。

## 关键设计原则

### 概念边界清晰化

**承重概念**（load-bearing concept）= 直接出现在 RQ/假设/核心论点中的概念，只处理 2-4 个。递进状态：`provisional` → `search-informed` → `calibrated` → `finalized`。详见 [00c-concept-boundary-philosophy.md](references/00c-concept-boundary-philosophy.md)。

### Full Assessment 的正确使用

作为诊断工具而非评判标准：✅ 识别潜力和短板 / ❌ 不必追求完美分数 / ❌ 不用作否定idea的理由。

### 关于放弃（最后手段）

放弃前检查清单：探索了 ≥3 个聚焦方向、尝试了 ≥2 种研究类型、用户理解了为何难以转化。

### 鲁棒性

- 状态检测由脚本 `detect_state.py` 确定性执行，消除人工判断任意性
- 锚点文件提供跨迭代干净的状态证据，迭代时随 exploration/ 归档

### 可拓展性

- 新增阶段检查只需在 `_STAGE_CHECKS` 列表追加条目
- 新增上下文修饰只需在 `_layer2_modifiers` 添加检查函数
- 检测模型三层分离，层间互不污染

### 可观测性

- 脚本输出结构化 JSON（`layer0` / `layer1` / `layer2` / `roundtable_triggers` / `stage3_entry_check`）
- 每个检测结果包含证据文件路径和判定理由
- 所有 Layer 2 修饰标记有明确的 type 字段供程序化消费

---

## 设计理念（简要）

| 理念 | 为什么 |
|------|--------|
| **阶段1不依赖论文检索** | 研究初始阶段依赖好的直觉，论文是验证工具不是判断依据 |
| **AI是协作思考者** | 研究者的洞察力比现有文献更重要 |
| **Full Assessment是诊断工具** | 分数帮助聚焦讨论，不是评判idea价值的标准 |
| **防止跳过阶段4** | 文献对话后需要基于发现调整选题 |
| **idea-log 实时写入** | 对话中每轮 AI 回复立即追加，不事后重写 |

**详细设计理念**：见 [00-design-philosophy.md](references/00-design-philosophy.md) ⭐
