# 选题迁移指南

迁移 = 验证式重走 + 薄 normalizer。已有产出降级为证据输入，不视为结论。

---

## 核心原则

迁移是正常流程的**模式变体**，不是独立协议。阶段定义和阶段行为的权威来源是 SKILL.md 和各阶段参考文档——迁移不重复这些定义，当它们更新时迁移自动生效。

| 方面 | 正常模式（继续选题） | 迁移模式（迁移选题） |
|------|-------------------|-------------------|
| 已有产出 | 信任（文件存在 = 阶段完成） | **不信任**（降级为证据输入） |
| 每阶段行为 | 检测断点 → 从断点继续 | 逐阶段验证 → 达标跳过 / 不达标重做 |
| 格式/schema 问题 | 不处理 | Normalizer 先行修补 |
| 触发条件 | `继续选题` | `迁移选题` / 检测到旧版 project.json |

---

## 流程

### 第一步：全量扫描

加载所有已有文件，复用 [SKILL.md 上下文加载规则](../SKILL.md)：
- `exploration/` — 全量
- `literature/` — 按需
- `planning/` — 按需

展示迁移概览（动态扫描选题目录，不照搬模板）：

```
【迁移模式 · 验证式重走】

已有文件：
✓ exploration/idea-log.md
✓ exploration/roundtable-stage1.md
✓ planning/search-strategy-v1.md
...

将逐阶段验证，达标即跳过，不达标则以已有内容为证据重做。
是否开始？
```

### 第二步：Normalizer（纯机械操作）

Normalizer 处理纯格式和纯 schema 问题。确定性操作，不走正常流程讨论。

#### 2.1 idea-log 格式修补

检查 `exploration/idea-log.md`，增量补充缺失元素（**不重写内容**）：

| 缺失元素 | 操作 |
|---------|------|
| YAML frontmatter | 从 project.json 提取 created_at、discipline_type，添加标准 frontmatter |
| "最终决定" 段落 | 从 idea-log 中的阶段状态推断，添加决定段落 |
| `<!-- APPEND_BELOW -->` 标记 | 在文件末尾追加标记和对话记录段落 |

#### 2.2 project.json schema 升级

将旧版 project.json 升级到当前 schema。

**旧版标志**：project.json 缺少 `stages` 字段（有 `phase` 数字、`id`、`fullAssessment`、`coreInsight` 等旧字段）。

**字段映射**：

```
旧字段                            → 新字段
─────────────────────────────────────────────
topic/id                          → name
createdAt                         → created_at（ISO 8601）
fullAssessment                    → assessment
coreInsight                       → core_concept
theoreticalFramework              → research_subject
fullAssessment.score              → assessment.total
fullAssessment.dimensions         → assessment.{problem_quality, originality, ...}
```

**新增字段**：`current_stage`、`completed_stages`、`stages`、`migrated_from`、`migrated_at`。

**从文件系统推断 stages**：与正常状态检测逻辑一致，见 [03-project-state-detection.md](03-project-state-detection.md)。

> **时机**：project.json 在迁移结束后统一更新，不在每个阶段后零散更新。

### 第三步：验证式重走

从阶段1开始，对 SKILL.md "五阶段流程"表中定义的每个阶段执行验证。

**每阶段的验证流程**：

1. **读取**该阶段的已有产出（如果存在）
2. **比对**当前模板（[04-templates.md](04-templates.md)）和阶段参考文档中的标准
3. **判断**：
   - **达标**（内容完整 + 格式正确）→ 展示摘要 → 用户确认 → **跳过**
   - **不达标**（内容缺失 / 格式不对 / 新增了之前没有的环节）→ 以已有内容为证据，**正常执行该阶段**
4. 继续下一阶段

**关键**：验证式重走复用正常流程的参考文档。迁移不定义阶段行为，只改变进入阶段的条件。重做某阶段时，AI 读取所有已有文件作为上下文（包括旧格式文件如 `deepening-results-v1.md`），利用其中包含的信息创建当前标准的产出。

### 第四步：概念边界账本

如 `exploration/concept-boundary-ledger.md` 缺失，在适当时点触发概念边界迁移子协议（见 [08-concept-ledger-migration.md](08-concept-ledger-migration.md)）。

**触发时点**：验证式重走经过阶段1完成、阶段3完成、阶段4-5完成时，各检查一次。

---

## Normalizer 详细规则

### idea-log 格式修补

#### 添加 YAML frontmatter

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

#### 添加"最终决定"段落

从 idea-log 中的"阶段1状态"和"下一步"部分推断决定：
- 有明确方向 → `exploration_status: found_direction`，添加"找到有价值的方向"
- 正在探索 → `exploration_status: continuing_exploration`，添加"继续探索"

#### 添加 APPEND 标记

在文件末尾追加：

```markdown

<!-- APPEND_BELOW -->

## 对话记录

> 迁移前的对话记录已记录于上方各段落中。
> 自迁移起，新对话记录追加于此。
```

---

## 概念边界账本迁移（子协议）

当选题已有 `exploration/` 目录但缺少 `concept-boundary-ledger.md` 时触发。

详细协议见 [08-concept-ledger-migration.md](08-concept-ledger-migration.md)。

核心原则：迁移 = 利用选题文件夹中的全部已有数据，重走概念边界清晰化的完整流程。已有文件全部降级为证据输入，不视为结论。

---

## 迁移标注

### project.json

迁移完成的选题标记：

```json
{
  "migrated_from": "legacy",
  "migrated_at": "当前时间 ISO 8601"
}
```

### 修补文件

由 Normalizer 修补的文件，在修补处加注释：

```markdown
> **迁移修补**：{修补内容描述}。迁移时间：{时间}。
```
