---
name: topic-explorer
description: 学术研究选题打磨系统。专注于选题的讨论与优化，支持从模糊idea提炼可操作研究问题，通过协作式批判对话优化选题，形成结构化研究方案。
---

# 学术研究选题打磨系统

## 核心理念

**好的选题不是拍脑袋想出来的，而是从模糊的 idea 出发，通过系统的讨论、批判、优化，逐步打磨出来的。**

## 五阶段工作流程

| 阶段 | 命令 | 产出 |
|------|------|------|
| 1. 选题捕捉 | `选题探索 [想法]` | exploration/idea-log.md |
| 2. 检索规划 | 自动调用 search-planner | planning/search-plan-v{N}.md |
| 3. 文献对话 | 自动调用 literature-dialogue | literature-matrix.md, research-gap.md |
| 4. 选题优化 | `优化选题 [题目]` | exploration/optimization-notes.md |
| 5. 提案形成 | `继续选题` | exploration/research-proposal.md |

## 触发命令

- `选题探索 [想法]` - 从模糊想法开始完整流程
- `优化选题 [题目]` - 聚焦阶段4优化讨论
- `继续选题` - 从上次中断处继续
- `检索方向 [主题]` - 调用 search-planner
- `文献对话 [选题]` - 调用 literature-dialogue

## 适用领域

- **社会科学**: 实证研究，可证伪假设
- **人文学科**: 阐释研究，有力论点
- **跨学科**: 明确学科对话位置

## 文件结构

```
topics/{topic}/
├── project.json                 # 项目状态
├── .growth/                     # 成长历史
│   ├── timeline.md              # 时间线
│   ├── epochs/                  # 时代划分
│   └── mutations/               # 变更记录
├── exploration/
│   ├── research-proposal.md     # 研究方案
│   ├── idea-log.md              # Idea 捕获
│   └── optimization-notes.md    # 优化记录
├── planning/
│   ├── search-plan-v{N}.md      # 检索方向
│   ├── literature-matrix.md     # 文献矩阵
│   ├── research-gap.md          # 研究空白
│   └── conversation-position.md # 对话位置
├── design/
│   └── research-plan.md         # 研究计划
└── assets/
    └── material_cards/          # 素材卡片
```

## 相关 Skills

| Skill | 用途 | 调用时机 |
|-------|------|----------|
| [search-planner](../search-planner/) | 检索方向规划 | 阶段2 |
| [literature-dialogue](../literature-dialogue/) | 文献对话 | 阶段3 |
| [reference-library](../reference-library/) | 素材库管理 | 阶段3输入 |
| [research-designer](../research-designer/) | 研究设计 | 输出目标 |

## 详细文档

| 文档 | 内容 |
|------|------|
| [references/idea-capture.md](references/idea-capture.md) | 选题捕捉工作流 |
| [references/topic-optimization.md](references/topic-optimization.md) | 四维批判优化 |
| [references/final-proposal.md](references/final-proposal.md) | 提案生成规范 |
| [references/interaction-patterns.md](references/interaction-patterns.md) | 协作式交互A/B/C模式 |
| [references/context-loader.md](references/context-loader.md) | 上下文加载规则 |
| [references/history-manager.md](references/history-manager.md) | .growth/历史管理 |
| [references/examples.md](references/examples.md) | 完整工作流示例 |
