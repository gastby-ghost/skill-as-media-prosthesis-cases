# 迭代机制

迭代 = 压缩 + 归档 + 重开。将选题当前的全部信息压缩为一份精炼的起点，从阶段1干净地重新开始。

---

## 核心原则

| 原则 | 说明 |
|------|------|
| **已有信息是起点，不是结论** | 压缩后的信息作为阶段1的"用户已知"，重新审议而非照搬 |
| **brief 是选题的知识锚点** | `exploration/iteration-brief.md` 是选题的知识快照，位于 `exploration/` 内，随 `exploration/` 全量加载自动被下游 skill 读取 |
| **文献洞见内化** | 文献的核心发现融入起点知识，但不搬运文献文件。下一轮可带着新视角重新检索 |
| **干净重开** | 归档旧文件，`exploration/` 清空。完整跑五阶段流程 |
| **迁移即迭代** | 旧格式选题经 normalizer 格式修补后，进入同一迭代流程 |

### 与"继续选题"的区别

| 维度 | 继续选题 | 迭代选题 |
|------|---------|---------|
| 操作 | 断点续传，从中断阶段继续 | 压缩→归档→从阶段1重开 |
| 已有产出 | 信任，视为阶段完成 | 降级为证据输入 |
| `exploration/` | 保留原位，追加写入 | 移入 `archive/epoch-{N}/` |
| `literature/` | 保留原位，追加写入 | 保留原位，允许覆盖 |
| `planning/` | 保留原位，追加写入 | 保留原位，允许覆盖 |
| 适用场景 | 中途离开后恢复 | 主动想重新审视选题 |

---

## 流程

### 第一步：压缩

读取选题目录所有已有文件，提取关键信息，合成为一份迭代快照（模板见 `templates/iteration-brief.md.template`），写入 `exploration/iteration-brief.md`（覆盖写）。

**注意**：压缩步骤必须在归档之前执行——先读取所有文件（含 `exploration/iteration-brief.md`）生成新 brief 内容，再归档 `exploration/`，最后将新 brief 写入新的 `exploration/`。

**提取规则**：

| 来源 | 提取什么 | 压入快照的章节 |
|------|---------|--------------|
| `exploration/idea-log.md` | 研究对象、核心概念体系、探索结论 | 研究对象、已确立的承重概念 |
| `exploration/concept-boundary-ledger.md` | 承重概念的边界演化（provisional→calibrated） | 已确立的承重概念 |
| `exploration/roundtable-stage1.md` | 多视角讨论的核心结论 | 已知的关键洞见 → 来自探索讨论 |
| `exploration/roundtable-stage4.md` | 文献驱动的攻击向量和专家洞见 | 已知的关键洞见 → 来自文献 |
| `exploration/optimization-notes.md` | 攻核结论、优化决策、调整方向 | 已知的关键洞见 → 来自攻核验证 |
| `exploration/research-proposal.md` | 研究问题、假设、方法论 | 研究对象、已确立的承重概念 |
| `exploration/roundtable-stage5.md` | 方案审查发现的弱点和修复 | 已知的关键洞见 → 来自探索讨论 |
| `literature/literature-matrix.md` | 文献中的概念用法、同义词 | 已知的关键洞见 → 来自文献 |
| `literature/research-gap.md` | 研究空白 | 已知的关键洞见 → 来自文献 |
| `literature/conversation-position.md` | 对话定位、概念争议 | 已知的关键洞见 → 来自文献 |
| `literature/methodology-landscape.md` | 操作化分歧 | 已知的关键洞见 → 来自文献 |
| `literature/theoretical-framework.md` | 理论定位 | 已知的关键洞见 → 来自文献 |
| `literature/reading-guide.md` | 阅读优先级 | 已知的关键洞见 → 来自文献 |
| `planning/search-strategy-v{N}.md` | 检索方向、同义词、排除词 | 检索经验 |
| `planning/topic-fingerprint.yaml` | 概念指纹 | 检索经验 |

> **注**：`literature/` 和 `planning/` 文件保留在原位不归档。压缩时仍从这些文件提取关键信息写入 brief，但新轮次可直接读取原始文件获取完整细节。压缩提取遵循"分层详略"原则（见下方）。

**文献内化原则**：

- 不搬运文献列表、不保留 bibkey、不引用具体论文
- 只提取核心洞见：关键发现、概念争议、研究空白、方法论启示
- 这些洞见成为"用户已知的知识"，阶段1讨论时自然融入

### 当前状态明确化原则

压缩快照的核心目的是**明确化当前已确立的理解**，而非记录演变过程。聚焦"现在是什么"，而非"怎么变成这样的"。

**详细解释**（适用于：研究对象、承重概念、核心研究问题）：
- 用充分的解释说明当前理解的**具体含义**
- 包括：定义是什么、覆盖什么、不覆盖什么、与近邻概念的区别
- 附带限定条件和适用边界
- 不记录演变历史（"最初理解为X，后来调整为Y"），只呈现最终状态
- 示例格式：
  ```
  概念X：[当前定义]。
  含义：[详细解释这个定义具体指什么，用自然语言展开]。
  不覆盖：[明确排除的边界案例]。
  与[Y]的区别：[近邻概念区分，为什么本研究不用Y而用X]。
  限定条件：[此定义适用的语境和前提]。
  ```

**带解释的要点**（适用于：探索洞见、文献洞见、攻核发现、检索经验）：
- 每个要点附带解释说明（这个洞见具体意味着什么、对选题有什么影响）
- 标注来源文件名，便于回溯
- 不记录得出过程，只呈现结论及其含义
- 示例格式：
  ```
  - [洞见内容]。含义：[这个发现具体意味着什么，为什么重要]。来源：[文件名]。
  ```

### 第二步：归档

将当前工作目录的 `exploration/` 移入 `archive/epoch-{N}/`：

```
topics/<选题>/
├── archive/
│   ├── epoch-1/              # 第一轮
│   │   └── exploration/
│   └── epoch-2/              # 第二轮
│       └── exploration/
├── exploration/
│   ├── iteration-brief.md    # 选题的知识快照（随 exploration 全量加载）
│   ├── idea-log.md           # 新轮次的探索记录
│   └── ...
├── literature/                   # 保留原位，新轮次可覆盖
│   ├── literature-matrix.md
│   └── ...
├── planning/                     # 保留原位，新轮次可覆盖
│   └── ...
└── ...
```

**epoch 编号**：扫描 `archive/` 目录中已有的 `epoch-*` 子目录，新 epoch = 最大编号 + 1。

**保留的文件**（不归档）：
- `project.json` — 更新 epoch 字段
- `literature/` — 文献对话产物保留，新轮次作为参考但允许覆盖
- `planning/` — 检索策略保留，新轮次作为参考但允许覆盖
- `materials/` — 素材库保留（论文 PDF 不会因迭代丢失）
- `.growth/` — 时间线保留

> **注意**：`iteration-brief.md` 位于 `exploration/` 内，会随 `exploration/` 一起被归档。但归档前已完成压缩（第一步），新 brief 在归档后写入新的 `exploration/`，因此不存在信息丢失。

**锚点文件自动清理**：粘性阶段（1++/2/3）的锚点文件（`.1pp-projected`、`.2-search-planned`、`.3-dialogue-complete`）在 `exploration/` 内。迭代归档时随 exploration/ 一起移入 `archive/epoch-{N}/`，新 iteration 的 exploration/ 中无旧锚点，阶段检测不会出现跨轮次假阳性。

### 第三步：重开

从 `exploration/iteration-brief.md` 读取已有知识，从阶段1开始跑完整的五阶段流程。

**阶段1的特殊处理**：

- 用户的"想法"不是一句话，而是 `iteration-brief.md` 中明确化的全部信息
- AI 读取快照，理解用户已经知道什么、已经想过什么、已经排除了什么
- 然后正常进入阶段1的协作探索——但起点远高于第一次

**⚠️ 强制：将搜索经验注入新 concept-boundary-ledger 的 provisional 条目**

如果 `iteration-brief.md` 包含"检索经验"部分（来自上一轮的 ledger 回写），在阶段1写新 ledger 时必须：

对于每个承重概念，在写入 `concept-boundary-ledger.md` 的 provisional 条目时：
- 将 brief 中记录的**有效术语映射**注入 `synonyms` 字段（即使概念状态为 provisional，检索术语已就位）
- 将 brief 中记录的**无效方向**注入 `search_notes` 字段（标注为"上一轮已验证无效"）
- 将 brief 中记录的**覆盖状态**注入 `search_notes` 字段（标注哪些 TOMT 维度已充分覆盖、哪些不足）

概念状态仍为 `provisional`（因为新迭代可能重新定义概念），但术语映射和搜索经验已同步到账本。这样 Stage 2 的 search-planner 读取 ledger 时，即使概念是 provisional，也有可用的检索术语，不需要从零推导。

**为什么这一步是强制的**：如果不做这个注入，新 ledger 的 provisional 概念只有直觉性定义，丢失了上一轮辛苦积累的检索术语映射。后续 search-planner 即使消费了 ledger，因为 ledger 是贫瘠的——消费了也白消费。

**文献阶段的重对话**：

- 迭代后的检索基于新的选题视角（可能研究问题已调整）
- search-planner 会生成新的检索策略
- paper-pipeline 会产出新的文献对话文件
- 可能发现之前没找到的文献，也可能确认之前的结论
- 上一轮的 literature/ 保留在原位，新轮次可选择增量更新或完全覆盖

---

## 与旧版迁移的关系

旧版选题（project.json 无 `stages` 字段）的处理流程：

1. **Normalizer**（见 [07-legacy-migration.md](07-legacy-migration.md)）：纯格式修补
   - idea-log 格式修补（添加 frontmatter、APPEND 标记等）
   - project.json schema 升级
2. **迭代**：格式修补完成后，进入本迭代流程
   - 压缩 → 归档 → 重开

旧版迁移 = normalizer + 迭代。新选题的迭代不需要 normalizer。

---

## 缺少概念账本的选题

如果选题有 `exploration/` 但缺少 `concept-boundary-ledger.md`：

- 先执行概念边界账本迁移子协议（见 [08-concept-ledger-migration.md](08-concept-ledger-migration.md)）
- 账本补建完成后，再进入迭代流程

概念账本补建可以从归档的文件中提取信息，也可以在重开后的阶段1中重新建立。
