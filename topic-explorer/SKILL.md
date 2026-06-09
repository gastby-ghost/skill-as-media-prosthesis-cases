---
name: topic-explorer
description: 学术研究选题打磨系统，通过协作式批判对话探索和优化选题。使用场景：(1) 从模糊idea协作探索为有价值的研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案，(4) 迭代选题（压缩已有信息为起点，从阶段1重新开始），(5) 接收 research-designer 的设计阶段反馈并同步修订 proposal、concept-boundary-ledger、optimization-notes，(6) 接收用户想法并通过统一的 insight 机制讨论、评估和路由。支持所有学科。触发命令：「选题探索 [想法]」「优化选题 [题目]」「继续选题」「迭代选题 [选题路径]」「迁移选题 [选题路径]」「盘查术语债务 [选题路径]」「接收设计反馈 [选题路径]」「讨论 [想法]」。调用关系：阶段1嵌入探索性圆桌，阶段2调用search-planner，阶段3调用paper-pipeline，阶段4嵌入验证性圆桌+攻核验证，阶段5嵌入方案审查圆桌，输出完整 exploration dossier 供 research-designer 使用，并可接收 design 阶段反写。引用 shared/roundtable-mechanism.md 和 shared/research-quality-gates.md。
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
旁注 [想法]            # 统一修正入口：通过 topic-aligner 的 Step 0 协作讨论 → 自适应深度分叉（轻量路由 / 增量修正 / 重写迭代）
盘查术语债务 [选题路径] # 扫描已有选题文件，抽取候选概念分级，建立 terminology-debt.md
接收设计反馈 [选题路径] # 读取 design/ 产物，反写 exploration/ 上游产物
```

## 快速开始

每次进入首先运行状态检测脚本，然后根据输出的阶段信息确定下一步操作：

```bash
# 以下命令假设 CWD 为项目根目录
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
| 3+. **文献消化** | 叙述式主题消化 | `exploration/literature-digest.md` | **高** | 全量加载 `literature/`，按主题组织知识捕获；叙述式不设固定子结构；`[N] @citekey` 行内引用；不含裁决（→ optimization-notes）；模板见 `templates/literature-digest.md.template` |
| 4a. **验证性圆桌** | 多议题自由式圆桌 | `exploration/roundtable-stage4.md` | 中 | ①压力概览 ②逐向量自由式圆桌 ③覆盖检查；详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) |
| 4b. **攻核验证** | 单点深层爆破核心前提 | （结果写入 optimization-notes） | 低 | 4a 完成后自动链式触发，三种结果路由 |
| 4c. 选题优化 | 协作式讨论 | `exploration/optimization-notes.md` | **高** | **检查研究对象一致性 + 概念边界校准(calibrated)** |
| 5. 方案形成 | 协作式讨论 | `exploration/research-proposal.md` | 中 | ⚠️ 进入前须通过 4c→5 质量门禁；定稿概念边界(finalized)；详细度要求见下方 |
| 5+. **方案审查圆桌** | 多议题自由式圆桌 | `exploration/roundtable-stage5.md` | 中 | 触发条件：`research-proposal.md` 存在；详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md) |

### 阶段4c→5 质量门禁

进入阶段5前，Claude 必须检查：
- **文献消化新鲜度**：`exploration/literature-digest.md` 的 `context_hash` 和 `materials_hash` 必须匹配 `literature/.state.json` 中的当前值。过期 digest 会阻止阶段4/5 完成态，需先重新生成 Stage 3+。
- `optimization-notes.md` 的内容是否充分覆盖了圆桌和攻核中暴露的弱点：

- 4a 验证性圆桌提出的每个议题是否都有对应的优化讨论或明确"不处理"的裁决？
- 4b 攻核验证的结论是否被记录（通过/需修改/致命）？如需修改，对应的调整是否写入？
- 研究对象、RQ、承重概念在优化后是否与 ledger 一致（ledger 状态应为 calibrated）？

如果 optimization-notes 缺少以上内容——例如过短、缺少关键讨论、或攻核结论未体现——应**回退阶段4c 补充优化**，而非静默进入阶段5。这不是脚本能判断的，Claude 必须基于语义检查。

### ⚠️ 阶段5方案详细度要求

研究方案必须达到 epoch-001/epoch-002 的详细级别。**方案不是骨架——是填了肉的可执行计划。**

#### 进入阶段5前 —— 前置检查

在开始写方案之前，AI 必须自问以下问题。任一答案为"否"则不得进入阶段5：

- [ ] 所有承重概念在 concept-boundary-ledger 中状态为 `calibrated` 或 `finalized`？
- [ ] optimization-notes 充分覆盖了 4a 圆桌和 4b 攻核的所有议题？
- [ ] 如果跳过了任何阶段（Stage 3 文献对话、Stage 5+ 方案审查圆桌等）——是否在对应的锚点文件中写了跳过理由？**⛔ 禁止无声跳过。**
- [ ] epoch ≥ 2 时：是否已打开 `archive/epoch-{N-1}/research-proposal.md` 作为详细度基线？**⛔ 禁止凭记忆写方案。**

#### 方案内容 checklist —— 写前逐项确认

在生成方案正文前，逐项确认以下内容将出现在方案中。**这是 AI 写给自己的 checklist——不是可选参考。**

| # | 必须包含的内容 | 检查 |
|---|-------------|:---:|
| 1 | **核心概念边界**：每个承重概念的 adopted definition + 为何采用此定义 + not-X + 操作标记 + 适用条件 + 局限性 | ☐ |
| 2 | **文献引用**：理论对话中每个锚定文献**必须**带 `@citekey` 引用（如 `@kaya1977persona`、`@silverstoner199`）。不得只写作者姓名和年份——那是草稿，不是方案 | ☐ |
| 3 | **文献引用**（续）：当 epoch ≥ 2 且上轮方案已有 @citekey 引用时——**必须复用相同 citekey**。打开上轮方案的 `depends_on` 中列出的 literature/ 文件确认 citekey | ☐ |
| 4 | **理论框架**：理论定位 + 领域操作化 + 理论对话 + 认识论框架 + 理论贡献五个要素完整 | ☐ |
| 5 | **文献综述与理论对话**：文献脉络分节展开——每个脉络包含主要发现、共识、分歧、本研究定位 | ☐ |
| 6 | **方法**：案例选择标准 + 操作化步骤 + 方法论边界 | ☐ |
| 7 | **核心论点**：完整的论证展开——不是标题列表，是每层的理论对话、逻辑推导和概念区分 | ☐ |
| 8 | **研究意义**：理论意义（含文献链论证）+ 实践意义 | ☐ |
| 9 | **边界与风险**：命名具体的适用条件和局限性——不是"本文有局限性"的模板句 | ☐ |
| 10 | **epoch ≥ 2 时**：新内容有机融入各节，而非单独成节。方案是独立自足的文档——不含"参见 epoch-1"、"继承不变"、"epoch-2 新增"等差分标记 | ☐ |
| 11 | **新颖性定位**：明确说明相对于最接近 prior work，本研究是 extends（延伸）还是 fills gap（填补空白），给出具体差异点 | ☐ |

#### 方案完成后 —— 自验证

方案写完后，AI 必须执行以下验证。任一失败 → 修正后重新验证：

- [ ] **@citekey grep**：`grep -c '@[a-z]' exploration/research-proposal.md` 返回 ≥ 10？如果不是——方案缺少文献锚定，回补
- [ ] **epoch ≥ 2 对比**：打开上轮方案。本轮的 @citekey 数量 ≥ 上轮的 80%？如果不是——说明引用退化，逐条检查丢失项
- [ ] **epoch ≥ 2 对比**：本轮的方案行数 ≥ 上轮的 70%？如果不是——可能写成了差分而非独立文档，重读反空规则
- [ ] **审查摘要**：`<!-- REVIEW_SUMMARY -->` 标记存在且包含 5 个关键决策项？

完整要求和各节详细规范见 `templates/research-proposal.md.template`。跨 skill 质量红线见 [research-quality-gates.md](../shared/research-quality-gates.md) 的 topic-explorer 节。

### ⚠️ 阶段5审查摘要

方案形成后，AI 必须在 `research-proposal.md` 开头（frontmatter 之后、正文之前）生成审查摘要，放在 `<!-- REVIEW_SUMMARY -->` 和 `<!-- /REVIEW_SUMMARY -->` 标记之间。摘要列出需要用户确认的关键决策，每项附带方案中的选择、备选方案和已知风险：

1. **研究对象**：当前选择 + 考虑过但未选的备选 + 已知风险
2. **研究问题（RQ）**：主 RQ + 考虑过的替代表述 + 已知风险
3. **核心论点/假设**：当前表述 + 考虑过的替代 + 已知风险
4. **理论定位**：采用的理论框架 + 考虑过但未用的传统 + 已知风险
5. **方法路线**：当前方法 + 考虑过的替代方法 + 已知风险

摘要不是替代正文——是帮用户在通读全文前先定位需要裁决的关键节点。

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

## 用户想法讨论

产物形成后对已有研究提出修正想法，统一走 **topic-aligner 的 `旁注 [想法]`** 入口。协议定义在 [topic-aligner SKILL.md](../topic-aligner/SKILL.md) 和 [alignment-workflow.md](../topic-aligner/references/alignment-workflow.md)。

旧 insight 机制（`讨论 [想法]`）已被 topic-aligner 统一入口替代，见 [shared/insight-mechanism.md](../shared/insight-mechanism.md)（deprecated）。

**流程**：`旁注 [想法]` → topic-aligner Step 0 协作讨论 → 自适应深度评估（轻量/中量/重量）→ 对应路径处理。

**与 topic-aligner 的关系**：topic-explorer 不再处理产物修正想法。已归档的 insight 文件（`insights/insight-*.md`）仍可被 topic-aligner 的 Step 2 旁注聚合消费。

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

**跨选题信号**：当讨论可能影响关联选题的概念时，写入 `exploration/.signals/` 传递洞察。写入端在自然完成点询问（阶段1+圆桌收尾/4a每轮小结/4b攻核结果/4c概念校准），接收端在状态检测 Layer 2 提示处理（接受/拒绝/讨论），信号不改变阶段判定，但在圆桌阶段（1+、4a、5+）作为额外议题引入。决定权属于接收方。完整协议见 [12-cross-topic-signals.md](references/12-cross-topic-signals.md)。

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
| 阶段5+ 选题对齐提议 | **强提醒** | `选题完成` 阶段 + `.align-proposed` 不存在 | 提醒后写入 `.align-proposed` |

### 选题对齐主动提议

阶段5 完成后（`选题完成` 阶段），detect_state 的 `roundtable_triggers` 中会包含 `type: topic_aligner` 触发条目。此时在完成页面上显示强提醒：

> **建议运行选题对齐** — 方案已形成，建议运行「选题对齐 [选题路径]」检查视角一致性。

用户确认提醒后，写入 `topics/{topic}/.align-proposed` 标记文件（防止重复提醒）。topic-aligner 完成对齐后清除该标记，下次阶段5完成时重新提醒。

## 上下文加载策略

| 目录 | 加载策略 | 说明 |
|------|----------|------|
| `exploration/` | **全阶段全量** | 每次进入任何阶段读取所有 .md 文件（含 iteration-brief.md、literature-digest.md） |
| `exploration/literature-digest.md` | **Stage 3+ 产物** | topic-explorer 拥有，paper-pipeline 不消费（已排除）；Stage 4a/4c/5 默认文献上下文 |
| `concepts/` | **按需** | 概念学习笔记；默认不加载，仅在需要深入理解某概念时读取对应 `<slug>.md` |
| `exploration/.signals/` | **按需** | status=pending 的信号在加载时注入上下文 |
| `literature/` | **按需回查** | Stage 3+ 全量加载用于消化；之后阶段仅按需定向验证（不再默认全量加载） |
| `<related_topics>/` | **按阶段按需** | 仅当 project.json 有 related_topics，最多2文件/选题，只读 |

### 术语债务追踪

小众概念进入讨论时，**讨论中不打断，讨论后不遗忘，学习后持久化**。三层机制详见 [05-interaction-patterns.md](references/05-interaction-patterns.md) 模式 9。

- **L1 现场微解释**：概念首次出现时嵌入 2-3 句微解释（直觉 + 相关性 + 最短例子），不打断讨论
- **L2 术语债务清单**：关键节点追加到 `exploration/terminology-debt.md`（等级 A=不懂无法判断选题方向 / B=影响讨论但非主轴），一行表格只记债不展开
- **L3 概念学习笔记**：讨论后集中学习，写入 `concepts/<slug>.md`（模板 `templates/concept-learning-note.md.template`），详尽追求学明白
- **详细度梯度**：L1 直觉层面（1 个例子，允许不精确）→ 用户追问时补充学术定位（标注”待文献确认”）→ L3 达到完整学术理解（2+ 例子，不确定处必须标注）
- **学习时间**：每次 L2 记债后主动提议（A. 现在学 / B. 积累后学 / C. 暂不学），选 A 时按 A→B 顺序逐概念处理
- **与 ledger 的分工**：Ledger = 研究工具（怎么界定概念），Debt = 学习追踪（哪些还没理解），Note = 教学工具（怎样学懂）

**已有选题迁移**：`盘查术语债务 [选题路径]` 命令，或 `继续选题` 时自动触发。扫描 exploration/ 抽取 → 分级 → 建表。

### 阶段3入口检查（阶段2→3 时强制）

阶段2完成进入阶段3前，脚本 `stage3_entry_check` 输出论文增量检测结果。关键规则：

- **PDF 下载门禁**：本轮检索有新结果但 PDF 未下载 → ⛔ 禁止进入 Phase 4。正确顺序：全部 PDF → Phase 1-3 → 全部论文就绪 → Phase 4 一次性完成
- **无新内容时的选项**：B. 跳过阶段3，直接进入阶段4 / C. 强制重跑 Phase 4（概念框架已更新但论文未变时使用） / D. 自定义（有新论文时默认为 A. 进入阶段3）
- **迭代关系**：迭代后 literature/ 保留但锚点已归档，检查以 materials/ 实际论文数为准
- **阶段1++ 未执行的 fallback**：如无 fingerprint，search-planner 自动退化为基于 RQ 和核心概念的标准检索——阶段2 正常进行，无需 topic-explorer 特殊处理。

### 阶段1断点续传上下文恢复

用户断点回来继续阶段1时，AI 应先输出三段式轻量摘要，而非让用户从 idea-log 中自行找回上下文：

1. **上次讨论到了哪**：当前的研究对象、RQ 草案、核心概念 provisional 边界
2. **当前未解决的问题**：待裁决的选项、待讨论的方向
3. **下一步建议**：推荐的讨论方向（可多个，用户选择）

三段均需有实质内容，不得只有标题。**详细原则**（含学科特定 PASS 标准）：见 [references/02-principles.md](references/02-principles.md)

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
| `insights/insight-{date}-{N}.md` | 任意阶段 | 用户想法讨论与评估记录（见 [shared/insight-mechanism.md](../shared/insight-mechanism.md)） |

## 全局素材库投影（阶段1++ / 阶段4可选）

阶段1+ 圆桌完成后自动触发：Claude 生成 fingerprint → `build_library_prior` 匹配全局库 → 用户确认导入清单 → `stage_one_plus_plus` 执行投影 → 写锚点 `.1pp-projected`。阶段4 可选题变化后重写 fingerprint 重建投影。完整流程、脚本参数和新鲜度检查详见 [10-global-library-projection.md](references/10-global-library-projection.md)。

### 锚点文件写入规范（阶段1++/2/3 强制）：

| 阶段 | 锚点文件 | 写入时机 | 内容 |
|------|---------|---------|------|
| 1++ | `.1pp-projected` | 全局库投影六步完成 | 完成时间、fingerprint 路径、导入论文数 |
| 2 | `.2-search-planned` | search-planner 输出后 | 完成时间、strategy 路径、检索摘要、**PDF 下载状态** |
| 3 | `.3-dialogue-complete` | paper-pipeline 产出 6 文件后 | 完成时间、literature/ 文件清单、对话摘要 |

**⛔ 禁止无声跳过**：如果跳过任何必须阶段，锚点文件中**必须**写入跳过理由。例如：跳过 Stage 3 时，`.3-dialogue-complete` 的内容必须为 `skipped: <理由> — <日期>`，而非 `completed: ...`。AI 在进入阶段5前的前置检查中必须确认所有锚点文件均存在且内容合法。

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
| 交互模式 | 上下文感知+阶段感知 | [05-interaction-patterns.md](references/05-interaction-patterns.md) | - |
| 完整示例 | 工作流程 | [06-examples.md](references/06-examples.md) | - |
| 迁移模式 | Normalizer | [07-legacy-migration.md](references/07-legacy-migration.md) | 中 |
| 迭代机制 | 压缩→归档→重开 | [09-iteration.md](references/09-iteration.md) | 中 |
| 概念边界迁移 | 全量数据→重走四问 | [08-concept-ledger-migration.md](references/08-concept-ledger-migration.md) | - |
| 跨选题信号 | 信号写入与接收协议 | [12-cross-topic-signals.md](references/12-cross-topic-signals.md) | - |
| 全局库投影 | 脚本调用与参数详解 | [10-global-library-projection.md](references/10-global-library-projection.md) | 低 |
| 多 LLM 协作 | 角色配置与执行器 | [11-collab-execution.md](references/11-collab-execution.md) | 中 |

## 协作 Skills

- **调用**: search-planner (阶段2)、paper-pipeline (阶段3)
- **引用**: [roundtable-mechanism.md](../shared/roundtable-mechanism.md)、[research-quality-gates.md](../shared/research-quality-gates.md)
- **引用格式**: 文献引用格式遵循 [citation-standards.md](../shared/citation-standards.md)
- **输出**: → research-designer（消费 exploration dossier）

## 圆桌执行模式

所有圆桌（阶段1+、4a、5+、旁注）**统一使用自由式**——Claude Code 一人分饰多角，学者围绕引导问题自由发言交锋，用户全程参与。

### ⛔ 圆桌交互强制规则

**圆桌是对话过程，文件是对话结束后的记录。** 每轮必须：主持提问 → 学者逐一轮流发言 → 用户回应 → 交锋 → 收敛 → 用户确认 → 追加写入。禁止预先模拟全部发言、跳过用户参与、把圆桌当作写作任务。完整规则见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md)。

### 多议题圆桌文件写入策略

1. 压力概览 + 选人：一次性写入开场部分
2. 每攻击向量：对话中交互讨论，收敛后**追加**写入
3. 开放轮 + 覆盖检查：同上，交互后追加
4. 知识网络 + 暂定立场：最后追加

详见 [roundtable-mechanism.md](../shared/roundtable-mechanism.md)。

### 可选模式：多 LLM 协作（collab）

当用户明确要求"调用多个模型"时，可使用多 LLM 协作模式，调用外部 LLM（GPT-4o/Gemini/DeepSeek 等）扮演不同角色。角色 prompt 配置见 `prompts/roles/`。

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

圆桌（4a）完成后自动触发。

### 预承诺（攻核前）

攻击开始前先写 `attack_expectation`，不读任何正文，仅基于 4a 圆桌的结论：
- 这个前提最可能在哪被击穿？
- 如果被击穿，选题框架可能需要怎么调整？
- 写出后再执行攻核。

### 攻核执行

对着研究问题的核心前提，问一个让前提自爆的问题。

**三种结果路由**：
- **A. 扛住了** → 置信度+1，进入阶段4c
- **B. 变形了** → 问题重新表述，回到4a再验证
- **C. 碎了** → 碎片指向更值得研究的问题，回到阶段1或3重新定位

**红线**：攻核结果必须明确判定（扛住/变形/碎了），不允许含糊跳过。

攻核验证完成后增加一步 **对称性检查**：本研究对 prior work 提出的批评标准（如"缺乏操作化""没有处理非透明性"），是否也会击中自己的提案？若会，记录为 known_limitation 或调整批评措辞。不作为门禁阻断，但必须记录。详见 [research-quality-gates.md](../shared/research-quality-gates.md)。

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
