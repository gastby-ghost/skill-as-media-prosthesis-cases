# 旧版选题迁移指南

本文档定义如何将旧版 topic-explorer 选题迁移到新流程。迁移 = 在已有信息基础上按新标准重走流程。

---

## 核心设计

### 迁移 vs 正常模式

| 方面 | 正常模式 | 迁移模式 |
|------|---------|---------|
| 起点 | 空目录 | 已有文件 + 旧 project.json |
| 阶段1 | 从零讨论 | 已有 idea-log → 检查新格式标准 |
| 阶段1+ 圆桌 | 基于探索结果 | **真正运行**（基于已有 idea-log） |
| 阶段1++ 库投影 | 新建 fingerprint | **真正运行** build_library_prior |
| 阶段2 | 调用 search-planner | 已有 search-strategy → 检查覆盖 |
| 阶段3 | 调用 reference-library | 已有 literature → 直接标记 |
| 阶段4a 圆桌 | 文献综述驱动的专家压力测试 | **真正运行**（从未经过） |
| 阶段4b 攻核 | 单点爆破 | **真正运行** |
| 阶段4c 优化 | 协作讨论 | 已有 deepening-results → 转格式+补充 |
| 阶段5 方案 | 从零写 | 已有 article → 反向生成 proposal |

### 三段式处理

对每个阶段执行：
1. **检查**：该阶段是否已有满足新标准的产出？
2. **转化**：已有内容是否可以转化为新格式？
3. **运行**：如果新标准要求了之前没有的环节，就真正运行它

---

## 1. 检测与入口

### 检测标志

**主判断**：project.json 缺少 `stages` 字段。

旧版 project.json 特征：
- 有 `phase`（数字）、`id`、`fullAssessment`、`coreInsight`、`theoreticalFramework` 等字段
- 无 `stages`（对象）、`current_stage`、`completed_stages`、`created_at` 等字段

### 入口流程

```
检测到旧版格式 → 展示迁移概览 → 用户确认 → 进入逐阶段迁移
```

### 迁移概览（展示给用户）

> **⚠️ 执行注意**：下方为模板格式。实际执行时，必须扫描选题目录的文件系统，动态填充"已有"和"缺失"列表。不要照搬示例内容。

```
【迁移模式】

检测到旧版选题格式。将在已有信息基础上按新标准重新走一遍流程。

已有阶段产出（将复用）：
✓ {动态扫描：列出实际存在的阶段文件}

缺失的新环节（将运行）：
△ {动态扫描：列出新标准要求但不存在的文件}

将逐阶段处理，每阶段让你确认后继续。
是否开始迁移？
```

---

## 2. 逐阶段迁移协议

### 阶段1：Idea 协作探索

**检查**：`exploration/idea-log.md` 是否存在且满足新格式标准？
- 新标准：YAML frontmatter、"最终决定"段落、`<!-- APPEND_BELOW -->` 标记

**转化**：旧 idea-log 增量补充缺失元素（不重写内容），见下方"idea-log 格式升级规则"

**运行**：如果 idea-log 核心内容不满足新标准（如缺少研究对象定义、问题不明确），与用户协作补充

### 阶段1+：探索性圆桌

**检查**：`exploration/roundtable-stage1.md` 是否存在？

**转化**：如果 idea-log 或 deepening-results 中已有充分的"多视角审视"记录，让用户选择：
- A. 从已有内容总结为 roundtable 格式（快，但缺交锋张力）
- B. 真正运行圆桌（慢，但暴露更深盲点）

**运行**：如果选择 B，使用 [roundtable-mechanism.md](../../shared/roundtable-mechanism.md) 的 `source=scholar` 模式，以 idea-log 内容为输入

### 阶段1++：全局库投影

**检查**：`planning/topic-fingerprint.yaml` 和 `planning/library-prior.yaml` 是否存在？

**转化**：无法转化，必须生成

**运行**：
1. 从 idea-log 的核心概念、关键词、理论框架提取生成 fingerprint
2. 运行 `PYTHONPATH=.claude/skills uv run python -m shared.scripts.build_library_prior topics/<选题>`
3. 展示匹配结果，用户确认导入清单
4. 运行 `PYTHONPATH=.claude/skills uv run python -m shared.scripts.import_from_organized topics/<选题>`

### 阶段2：检索方向

**检查**：`planning/search-strategy-v{N}.md` 是否存在？

**转化**：直接复用，无需转化

**运行**：如果圆桌暴露了新盲点，可能需要补充检索（增量调用 search-planner）

### 阶段3：文献对话

**检查**：`literature/` 五个文件（conversation-position.md、literature-matrix.md、methodology-landscape.md、research-gap.md、theoretical-framework.md）是否都存在？

**转化**：直接复用

**运行**：一般不需要重跑。但如果阶段2追加了新素材，可能需要增量调用 reference-library

### 阶段4a：验证性圆桌

**检查**：`exploration/roundtable-stage4.md` 是否存在？

**转化**：无法转化——这是旧选题从未经历的新环节

**运行**：**真正运行**。使用 [roundtable-mechanism.md](../../shared/roundtable-mechanism.md) 的 `source=scholar` + `pressure_overview=true` + `literature_context=true` 模式，从文献综述提取攻击向量，邀请文献知情专家对研究问题进行压力测试

### 阶段4b：攻核验证

**检查**：`exploration/optimization-notes.md` 中是否有攻核结果？

**转化**：无法转化

**运行**：4a 完成后自动链式触发。必须做出明确判定（扛住/变形/碎了），三种结果路由见 SKILL.md

### 阶段4c：选题优化

**检查**：`exploration/optimization-notes.md` 是否存在且完整？

**转化**：如果已有 `deepening-results-v1.md`，将其内容映射到 optimization-notes 模板格式，然后叠加 4a/4b 的结果。见下方"内容合成规则"

**运行**：与用户协作讨论，根据圆桌+攻核结果调整选题

### 阶段5：方案形成

**检查**：`exploration/research-proposal.md` 是否存在？

**转化**：如果已有文章草稿（article/），从中反向提取研究方案，填入模板格式。见下方"内容合成规则"

**运行**：如果 4c 导致选题调整，需要更新 proposal；否则从文章结构生成即可

---

## 3. project.json 迁移规则

**重要**：project.json 在迁移**结束后**统一更新，不是在每个阶段后零散更新。

### 旧字段映射

```
旧字段                            → 新字段
─────────────────────────────────────────────
topic/id                          → name
createdAt                         → created_at（格式转换 ISO 8601）
fullAssessment                    → assessment（结构转换）
coreInsight                       → core_concept
theoreticalFramework              → research_subject（提炼研究对象）
fullAssessment.score              → assessment.total
fullAssessment.dimensions         → assessment.{problem_quality, originality, feasibility, ...}
```

### 从文件系统推断

```
已有文件                          → stages 字段
─────────────────────────────────────────────
exploration/idea-log.md           → stages.exploration.idea_capture = true
exploration/roundtable-stage1.md  → stages.exploration.exploratory_roundtable = true
planning/topic-fingerprint.yaml   → stages.exploration.library_projection = true
planning/search-strategy-v{N}.md  → stages.planning.literature_search = true
literature/ 五文件                → stages.planning.literature_dialogue = true
exploration/roundtable-stage4.md  → stages.exploration.roundtable_verification = true
exploration/optimization-notes.md → stages.exploration.attack_core + stages.exploration.optimization = true
exploration/research-proposal.md  → stages.exploration.proposal_formation = true
```

### 新字段

```json
{
  "current_stage": "从 completed_stages 推断",
  "completed_stages": ["文件系统推断的列表"],
  "stages": { "各阶段布尔值" },
  "migrated_from": "legacy",
  "migrated_at": "当前时间 ISO 8601"
}
```

---

## 4. idea-log 格式升级规则

对旧 idea-log 的增量修改（**不删除任何现有内容**）：

### 4.1 添加 YAML frontmatter

在文件最开头（从 project.json 提取）：

```yaml
---
created_at: "{旧 project.json 的 createdAt}"
version: 1.0
stage: idea_collaborative_exploration
status: completed
exploration_status: found_direction
discipline_type: {从学科类型推断}
---
```

### 4.2 添加"最终决定"段落

在适当位置插入：
- 从 idea-log 中的"阶段1状态"和"下一步"部分推断决定
- 如果已有明确方向 → `exploration_status: found_direction`，添加"找到有价值的方向"
- 如果正在探索 → `exploration_status: continuing_exploration`，添加"继续探索"（触发圆桌）

### 4.3 添加 APPEND 标记

在文件末尾追加：

```markdown

<!-- APPEND_BELOW -->

## 对话记录

> 迁移前的对话记录已记录于上方各段落中。
> 自迁移起，新对话记录追加于此。
```

---

## 5. 内容合成规则

当需要从已有信息生成新阶段文件时，使用以下映射。

### optimization-notes.md（从 deepening-results + idea-log 合成）

```
内容来源                                → optimization-notes 模板字段
──────────────────────────────────────────────────────────
idea-log "原始 Idea" + "研究设计确认"    → 原始选题
idea-log 三元定义                        → 研究对象一致性评估
deepening-results "问题诊断"表           → 四维度评估
deepening-results "决策选择"表           → 优化方案 A/B/C
idea-log "更新后的理论框架"              → 最终决策
idea-log "概念调整"                      → 调整说明表
```

### research-proposal.md（从 article 结构反向生成）

```
内容来源                                → research-proposal 模板字段
──────────────────────────────────────────────────────────
article/draft-structure.md 的章节        → 研究问题、论点、方法
idea-log "研究设计确认"                  → 研究对象、范围
literature/research-gap.md 的摘要        → 文献综述
literature/conversation-position.md      → 理论对话位置
```

### 合成文件标注

每个合成文件顶部加迁移说明：

```markdown
> **迁移生成**：本文件内容由旧版阶段产出合成而来。
> - 来源：{具体文件列表}
> - 合成时间：{迁移时间}
> - 说明：内容经过格式映射，核心信息保留。
```

---

## 6. 概念边界账本迁移（跨版本）

> 当选题已有 `exploration/` 目录但缺少 `concept-boundary-ledger.md` 时触发。
> 不区分新旧版本，不依赖 project.json。
> 详细协议见 [08-concept-ledger-migration.md](08-concept-ledger-migration.md)。

### 核心原则

迁移 = 利用选题文件夹中的全部已有数据，重走概念边界清晰化的完整流程。已有文件全部降级为证据输入，不视为结论。

### 与逐阶段迁移的关系

概念边界账本迁移是**跨阶段横切关注点**，在逐阶段迁移中按需触发：

- **阶段1迁移完成后**：如 ledger 仍缺失，触发 [08](08-concept-ledger-migration.md) 全量扫描→四问重答→写入 provisional
- **阶段3迁移完成后**：如 ledger 仍缺失，触发 [08](08-concept-ledger-migration.md) 写入 provisional + search-informed
- **阶段4-5迁移完成后**：如 ledger 仍缺失，触发 [08](08-concept-ledger-migration.md) 写入至 calibrated/finalized

### 何时触发

| 检测点 | 触发条件 |
|--------|---------|
| 逐阶段迁移入口 | 任何阶段迁移开始前检查 ledger 是否存在 |
| 续接选题 | `继续选题` 命令触发状态检测时，如发现 ledger 缺失 |
| 迁移选题 | `迁移选题` 命令执行时，自动包含账本迁移 |
