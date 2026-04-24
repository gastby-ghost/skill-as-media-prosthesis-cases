# 旧版选题格式修补（Normalizer）

旧版选题（project.json 无 `stages` 字段）在进入迭代流程前，需先完成纯格式修补。Normalizer 只处理机械性的格式和 schema 问题，不涉及内容判断。

格式修补完成后，进入迭代流程（见 [09-iteration.md](09-iteration.md)）。

---

## 识别条件

project.json 缺少 `stages` 字段（有 `phase` 数字、`id`、`fullAssessment`、`coreInsight` 等旧字段）。

---

## 修补规则

### idea-log 格式修补

检查 `exploration/idea-log.md`，增量补充缺失元素（**不重写内容**）：

| 缺失元素 | 操作 |
|---------|------|
| YAML frontmatter | 从 project.json 提取 created_at、discipline_type，添加标准 frontmatter |
| "最终决定" 段落 | 从 idea-log 中的阶段状态推断，添加决定段落 |
| `<!-- APPEND_BELOW -->` 标记 | 在文件末尾追加标记和对话记录段落 |

#### 添加 YAML frontmatter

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

- 有明确方向 → `exploration_status: found_direction`
- 正在探索 → `exploration_status: continuing_exploration`

#### 添加 APPEND 标记

```markdown

<!-- APPEND_BELOW -->

## 对话记录

> 迁移前的对话记录已记录于上方各段落中。
> 自迁移起，新对话记录追加于此。
```

### project.json schema 升级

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

---

## 概念边界账本

如 `exploration/concept-boundary-ledger.md` 缺失，在迭代前先执行概念边界账本迁移子协议（见 [08-concept-ledger-migration.md](08-concept-ledger-migration.md)）。

---

## 修补标注

由 Normalizer 修补的文件，在修补处加注释：

```markdown
> **格式修补**：{修补内容描述}。修补时间：{时间}。
```
