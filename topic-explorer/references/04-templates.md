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
| `timeline.md.template` | `exploration/iteration-brief.md` | 迭代知识锚点（项目时间线不再单独维护） |

## 历史记录模板

| 模板文件 | 输出位置 | 用途 |
|----------|----------|------|
| `epoch-template.md.template` | `archive/epoch-{N}/` | 迭代轮次归档（由迭代流程自动处理） |
| `mutation-template.md.template` | 已废弃 | 变更记录已整合到 optimization-notes.md |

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
