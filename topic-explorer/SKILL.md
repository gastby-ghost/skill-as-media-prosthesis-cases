---
name: topic-explorer
description: 学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea提炼可操作研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持社会科学/人文学科/跨学科研究。检索方向生成会调用 search-planner，文献对话会调用 literature-dialogue。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。
---

# 选题探索与优化

## 核心职责

从模糊 idea 提炼可操作研究问题，最终输出 `exploration/research-proposal.md`。

## 项目状态检测

每次调用首先检测项目状态：

| 状态 | 识别标志 | 处理策略 |
|------|----------|----------|
| 新选题 | 无 project.json | 完整五阶段流程 |
| 结构化项目 | project.json + exploration/ | 增量优化 |
| 半结构化 | 部分文件存在 | 跳过已完成阶段 |

## 五阶段流程

| 阶段 | 执行 | 输出 |
|------|------|------|
| 1. Idea 捕获 | 直接执行 | `idea-log.md` |
| 2. 检索方向 | → search-planner | `search-plan-v{N}.md` |
| 3. 文献对话 | → literature-dialogue | `literature-matrix.md`, `research-gap.md` |
| 4. 选题优化 | 直接执行 | `optimization-notes.md` |
| 5. 方案形成 | 直接执行 | `research-proposal.md` |

## 触发命令

```
选题探索 [想法]        # 完整流程
优化选题 [题目]        # 聚焦阶段4
继续选题 / 选题状态    # 续接现有项目
检索方向 [主题]        # 调用 search-planner
文献对话 [选题]        # 调用 literature-dialogue
```

## 上下文加载（按优先级）

1. `exploration/research-proposal.md` - 现有方案
2. `exploration/idea-log.md` - 想法记录
3. `planning/literature-matrix.md` - 文献矩阵
4. `planning/research-gap.md` - 研究空白
5. `design/research-plan.md` - 研究设计
6. `execution/iteration-history.md` - 迭代历史
7. `.growth/timeline.md` - 时间线
8. `assets/material_cards/*.md` - 素材卡片
9. `project.json` - 项目元数据

## 协作式交互

| 模式 | 说明 |
|------|------|
| A | AI 建议主导 - 快速头脑风暴 |
| B | AI 分析主导 - 基于素材库严谨分析 |
| C | 用户主导 - 用户提出，AI 批判 |

## 项目结构

```
topics/{选题}/
├── project.json              # 项目元数据
├── .growth/timeline.md       # 时间线
├── exploration/              # 选题探索
│   ├── research-proposal.md  # 研究方案 ⭐
│   ├── idea-log.md           # Idea 捕获
│   └── optimization-notes.md # 优化记录
├── planning/                 # 研究规划
├── design/                   # 研究设计
├── execution/                # 研究执行
└── assets/                   # 支持材料
```

## 工作流示例

```
用户: 选题探索 技术对教育的影响

【状态检测】→ 新选题
【阶段1】→ 输出 idea-log.md

用户: A
【阶段2】→ 调用 search-planner → search-plan.md

用户: 导入文献 topics/我的选题/
【素材】→ reference-library 生成 material_cards/

【阶段3】→ 调用 literature-dialogue → literature-matrix.md, research-gap.md

用户: 继续选题
【阶段4】→ 优化选题 → optimization-notes.md
【阶段5】→ 形成方案 → research-proposal.md
```

## 协作 Skills

- **输入**: reference-library → 素材卡片
- **调用**: search-planner (阶段2), literature-dialogue (阶段3)
- **输出**: research-designer → 研究设计

## 适用领域

- 社会科学: 实证研究，可证伪假设
- 人文学科: 阐释研究，有力论点
- 跨学科: 明确学科对话位置

## 参考文档

- 协作交互模式: [interaction-patterns.md](references/interaction-patterns.md)
- 模板索引: [templates.md](references/templates.md)
