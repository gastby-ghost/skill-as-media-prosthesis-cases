# 模板索引

topic-explorer 使用的模板文件位于 `templates/` 目录。

## 核心模板

| 模板文件 | 输出文件 | 用途 |
|----------|----------|------|
| `idea-log.md.template` | `exploration/idea-log.md` | 记录初始想法和研究动机 |
| `research-proposal.md.template` | `exploration/research-proposal.md` | 最终研究方案；含 research-designer 交接摘要 |
| `optimization-notes.md.template` | `exploration/optimization-notes.md` | 选题优化讨论记录；接收 design 阶段反馈 |
| `concept-boundary-ledger.md.template` | `exploration/concept-boundary-ledger.md` | 承重概念边界账本；接收操作化/设计审查反馈 |
| `project.json.template` | `project.json` | 项目元数据 |
| `timeline.md.template` | `.growth/timeline.md` | 项目时间线 |

## 历史记录模板

| 模板文件 | 输出位置 | 用途 |
|----------|----------|------|
| `epoch-template.md.template` | `.growth/epochs/` | 时代划分记录 |
| `mutation-template.md.template` | `.growth/mutations/` | 变更记录 |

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
