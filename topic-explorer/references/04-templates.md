# 模板索引

topic-explorer 使用的模板文件位于 `templates/` 目录。模板包含占位符（`{{...}}`），创建对应文件时复制模板并逐节填充。

## exploration/ 主线模板

| 模板文件 | 输出文件 | 用途 | 引用位置 |
|----------|----------|------|----------|
| `idea-log.md.template` | `exploration/idea-log.md` | 初始想法与研究动机；阶段1 协作探索产出 | SKILL.md, references/01 |
| `research-proposal.md.template` | `exploration/research-proposal.md` | 最终研究方案；阶段5 产出，含 research-designer 交接摘要 | SKILL.md |
| `optimization-notes.md.template` | `exploration/optimization-notes.md` | 选题优化讨论记录；阶段4 产出，接收 design 阶段反馈 | references/09 |
| `concept-boundary-ledger.md.template` | `exploration/concept-boundary-ledger.md` | 承重概念边界账本；贯穿 1→5 的语义工作线 | references/09, workflows/stage4a |
| `iteration-brief.md.template` | `exploration/iteration-brief.md` | 迭代选题压缩快照；三层结构（选题核心 / 研究框架 / 经验教训），逐节处理时读内嵌注释 | SKILL.md, references/09 |
| `literature-digest.md.template` | `exploration/literature-digest.md` | 阶段3+ 叙述式主题消化；不含裁决（→ optimization-notes） | SKILL.md |
| `terminology-debt.md.template` | `exploration/terminology-debt.md` | 术语债务追踪；扫描选题文件抽取候选概念分级 | references/05 |

## 选题根目录与归档模板

| 模板文件 | 输出位置 | 用途 | 引用位置 |
|----------|----------|------|----------|
| `project.json.template` | `project.json` | 项目元数据；初始化时创建 | references/05（模式 1 初始化） |
| `concept-learning-note.md.template` | `concepts/<slug>.md` | L3 概念学习笔记；讨论后集中学习，详尽追求学明白 | SKILL.md, references/05 |
| `epoch-template.md.template` | `exploration/archive/epoch-{N}/` | 迭代归档标记；迭代选题流程自动处理 | references/09 |

## 使用方式

模板文件包含占位符，填充后输出到目标位置：

```markdown
# {{title}}

**创建时间**: {{created_at}}
**更新于**: {{updated_at}}

## 研究问题

{{research_question}}

## ...
```
