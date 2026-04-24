# 概念边界账本迁移协议（子模块）

> 本文档是迁移流程的子模块，由 [07-legacy-migration.md](07-legacy-migration.md) 在验证式重走的适当时点调用。
> 不作为独立入口使用。

本文档定义如何为已有选题补全概念边界账本（`concept-boundary-ledger.md`）。

---

## 核心原则

**迁移 = 利用选题文件夹中的全部已有数据，重走概念边界清晰化的完整流程。**

1. **全量数据汇聚**：读取 `exploration/`、`literature/`、`planning/` 中所有已有文件，不按阶段切割
2. **重走而非搬运**：已有文件全部降级为证据输入，不视为结论。迁移产出的是经过重新审议的边界，不是旧定义的格式转换
3. **后见之明**：每个阶段都受益于全量信息。例如做"provisional边界"时，应利用后续圆桌、文献、proposal中的全部洞察
4. **迁移本身有价值**：过程中会产出新洞察——概念滑动风险、竞争定义对照、若换定义则研究失效的断点

### 与"正常流程"的关系

| 方面 | 正常流程 | 迁移流程 |
|------|---------|---------|
| 起点 | 零概念数据 | 全量已有数据 |
| 每阶段的信息源 | 仅该阶段已产出的数据 | **全部已有数据** |
| 四问回答 | 基于当前已知信息 | 基于全部已知信息（含后见之明） |
| 产出质量 | 渐进逼近 | 一次性到达（但有赖于已有数据质量） |

---

## 触发条件

- 选题已有 `exploration/` 目录
- 但缺少 `exploration/concept-boundary-ledger.md`
- **不区分新旧版本**，不依赖 `project.json`

---

## 迁移流程

### 第一步：全量扫描

读取选题目录中所有已有文件，构建概念全景。

**扫描范围**：

| 目录 | 文件 | 提取什么 |
|------|------|---------|
| `exploration/` | `idea-log.md` | 概念体系、定义、关键词、研究对象 |
| `exploration/` | `roundtable-stage1.md` | 多视角讨论中的概念澄清/争议 |
| `exploration/` | `roundtable-stage4.md` | 攻击向量、概念弱点、竞争定义 |
| `exploration/` | `roundtable-stage5.md` | 方案审查中的概念同构问题 |
| `exploration/` | `optimization-notes.md` | 概念调整记录、校准决策 |
| `exploration/` | `research-proposal.md` | 最终采用的定义、操作化、not-X |
| `literature/` | `literature-matrix.md` | 文献中的概念用法、同义词 |
| `literature/` | `conversation-position.md` | 研究对话位置、概念争议 |
| `literature/` | `methodology-landscape.md` | 操作化分歧、测量方法 |
| `literature/` | `research-gap.md` | 概念空白、未被研究的方面 |
| `literature/` | `theoretical-framework.md` | 理论定位、概念层级 |
| `planning/` | `search-strategy-vN.md` | 同义词、排除词、检索用概念 |

**⚠️ 注意**：跳过 `*.bak`、`*.pdf`、`windows/`、`side-note-*.md`、`figures/`、`bak/`。

### 第二步：概念全景构建

从全量数据中，为每个概念构建全景档案：

```
概念：[名称]
  ├── 所有出现过的定义（按文件来源）
  ├── 所有同义词/近义词
  ├── 所有排除项/否定表述
  ├── 所有争议/分歧点
  ├── 所有操作化方式
  ├── 相关的圆桌攻击/攻核发现
  └── 相关的文献出处
```

### 第三步：识别承重概念

从概念全景中，应用承重概念测试：

- "如果删掉这个概念，研究问题还成立吗？"
- 不成立 → 承重概念，纳入 ledger
- 仍然成立 → 非承重概念，跳过
- **上限 2-4 个**

### 第四步：四问重答（基于全景）

**用全部已有信息回答四问**，不局限于任何特定阶段的数据。

| 四问 | 怎么做 | 信息源（全部） |
|------|--------|---------------|
| **是什么** | 综合所有定义，选出最准确的表述；如果后续有更精确的定义，用那个 | idea-log + roundtable + literature + proposal |
| **不是什么** | 从排除词、proposal 的 not-X、圆桌反例、攻核攻击中提炼 | search-strategy + proposal + roundtable-stage4 + optimization-notes |
| **近邻区分** | 显式列出上位/近义/竞争概念，说明为什么本研究不用它们 | literature-matrix + conversation-position + research-gap + roundtable |
| **灰区** | 保留所有未解决的边界案例、测量争议、语境冲突；不强行清空 | methodology-landscape + roundtable + optimization-notes |

### 第五步：写入 ledger

根据选题已到达的阶段，决定写入哪些阶段块：

| 选题阶段 | 写入的阶段块 | 说明 |
|---------|------------|------|
| 阶段1 | 仅 provisional | 没有文献，只有直觉和讨论 |
| 阶段2-3 | provisional + search-informed | 有检索和文献，但未经过圆桌校准 |
| 阶段4 | provisional + search-informed + calibrated | 经过圆桌+攻核+优化 |
| 阶段5 | 全部四个阶段块 | 方案已定稿 |

**关键**：每个阶段块的内容都受益于全量信息。例如，即使只写 provisional，"是什么"的回答也应利用后续阶段的所有洞察。

### 第六步：用户确认

展示迁移结果，用户确认：

```
【概念边界迁移完成】

基于以下全部文件审议：
  ✓ exploration/idea-log.md
  ✓ exploration/roundtable-stage1.md
  ✓ literature/literature-matrix.md
  ✓ ...（列出所有使用的文件）

识别出 3 个承重概念：

1. [概念1] — [状态]
   是什么：[综合所有数据后的回答]
   不是什么：[...]
   近邻区分：[...]
   灰区：[...]

2. [概念2] — [状态]
   ...

迁移过程中发现的新洞察：
  - [洞察1]
  - [洞察2]

请确认或修正。
```

---

## 写入规则

### provisional 块

即使是后期选题，provisional 块也应写入——它记录的是"如果当初就知道现在知道的一切，最初的边界假设应该是什么"。

- **是什么**：综合所有数据中最准确的定义
- **不是什么**：综合所有排除项
- **近邻区分**：基于全量数据中所有近义/竞争概念
- **灰区**：保留所有未解决的问题

### search-informed 块（阶段2+）

- **检索用同义词**：从 search-strategy 和 literature-matrix 提取
- **竞争定义发现**：从文献中发现的竞争性定义
- **排除词确认**：从 search-strategy 和 proposal 提取
- **调整**：说明全量数据揭示了哪些 provisional 假设需要修正

### calibrated 块（阶段4+）

- **文献中的竞争定义**：列出所有发现的竞争定义
- **本研究采用**：选择的定义 + 为何不采用其他定义
- **排除确认**：哪些排除项被确认
- **灰区解决**：哪些灰区被解决，哪些仍挂起
- **对 RQ/方法的影响**：边界校准的影响

### finalized 块（阶段5）

- **adopted definition**：最终定义，含文献出处
- **not-X**：排除项清单
- **操作标记**：如何测量/识别
- **适用条件**：适用语境
- **局限性**：承认边界的不完全性

---

## 迁移标注

每个迁移生成的 ledger 在 frontmatter 之后加：

```markdown
> **迁移生成**：本文件由概念边界迁移协议从选题全部已有数据中审议生成。
> - 审议时间：{时间}
> - 使用文件：{列出所有使用的文件}
> - 封顶状态：{provisional/search-informed/calibrated/finalized}
> - 审议中发现的新洞察：{列出}
> - 说明：每个阶段块都基于全量已有数据填写，受益于后见之明。
```

---

## 已有选题状态表

| 选题 | 可用数据 | 封顶状态 |
|------|---------|---------|
| 意见空间聚类重新审视 | idea-log | provisional |
| 能力边界匹配驱动的人机物共进化建模 | idea-log + progress-notes | provisional |
| 普鲁斯特的记忆时刻 | idea-log + search-strategy | search-informed |
| 人机物共进化复杂系统建模理论 | idea-log(概念体系v2.0) + roundtable-stage1 + literature(5文件) | search-informed |
| 社交媒体信息传播演化耦合机制 | idea-log + literature(5文件) | search-informed |
| 话题演化与传播耦合机制 | idea-log + literature(5文件) | search-informed |
| LLM赋能新闻价值引导透明化 | idea-log + optimization-notes + literature(3文件) + research-proposal | search-informed |
| 信息生产传播视角的人机混合系统 | idea-log + research-methodology + literature(5文件) + research-proposal | search-informed |
| 信息茧房的算法-用户协同演化机制 | 全阶段（roundtable1/4 + optimization-notes + literature + research-proposal） | calibrated |
| 人机物共进化传播史 | 全阶段（roundtable1/4/5 + optimization-notes + literature(5文件) + research-proposal） | finalized |

**封顶状态** = 根据文件系统证据可写入的最完整阶段块。封顶状态以下的阶段块全部写入，且每个阶段块都基于全量数据。

---

## 与质量门禁的兼容性

迁移生成的 ledger 通过正确的封顶状态自动兼容质量门禁，**不需要加例外条款**：

| 质量红线 | 迁移兼容方式 |
|---------|------------|
| 阶段1后：承重概念必须有 provisional 边界 | 所有迁移都写入 provisional 块（基于全量数据） |
| 阶段4后：概念必须推进到 calibrated | 阶段4+选题写入 calibrated 块 |
| 阶段5：not-X 必须明确 | 阶段5选题写入 finalized 块含 not-X |

---

## 详细说明

- 概念边界清晰化的设计理念：见 [00c-concept-boundary-philosophy.md](00c-concept-boundary-philosophy.md)
- 项目状态检测：见 [03-project-state-detection.md](03-project-state-detection.md)
- 旧版选题迁移：见 [07-legacy-migration.md](07-legacy-migration.md)
- 质量红线：见 [../../shared/research-quality-gates.md](../../shared/research-quality-gates.md)
