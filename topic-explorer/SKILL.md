---
name: topic-explorer
description: "学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea提炼可操作研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持自由格式历史草稿的状态识别与续接。支持社会科学/人文学科/跨学科研究。检索方向生成会调用 search-planner skill，文献对话会调用 literature-dialogue skill。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。"
---

# 选题探索与优化

## 核心职责

从模糊 idea 提炼可操作研究问题，最终输出 `exploration/research-proposal.md`。

## 项目状态检测（首要步骤）

每次调用首先检测项目状态，决定处理策略：

| 状态 | 识别标志 | 处理策略 |
|------|----------|----------|
| **新选题** | 无 project.json 或 topics/ | 完整五阶段流程 |
| **结构化项目** | project.json + exploration/ | 增量优化 |
| **自由格式草稿** | 已开始的 .tex/.md 文件（论文草稿，非结构化项目） | 识别→转换→续接 |
| **半结构化** | 部分文件存在 | 跳过已完成阶段 |

### 自由格式草稿识别

检测以下标志（满足任一即判定）:
- 是 .tex 或 .md 文件
- 包含章节结构（\chapter, \section, 或 # 标题）
- 无 project.json 元数据
- 无 .growth/ 历史记录

### 草稿续接流程

```
1. 解析草稿内容 → 提取核心观点
2. 生成 project.json → 建立元数据
3. 创建 .growth/ → 初始化时间线
4. 对齐阶段 → 跳至未完成阶段
```

详见: [legacy-draft-continuation.md](references/legacy-draft-continuation.md)

## 五阶段流程

| 阶段 | 执行 | 输出 |
|------|------|------|
| 1. Idea 捕获 | 直接执行 | `idea-log.md` |
| 2. 检索方向 | → 调用 search-planner | `search-plan-v{N}.md` |
| 3. 文献对话 | → 调用 literature-dialogue | `literature-matrix.md`, `research-gap.md` |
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

每阶段提供 A/B/C 选项：

- **A**: AI 建议主导 - 快速头脑风暴
- **B**: AI 分析主导 - 基于素材库严谨分析
- **C**: 用户主导 - 用户提出，AI 批判

详见: [interaction-patterns.md](references/interaction-patterns.md)

## 项目结构

```
topics/{选题}/
├── project.json              # 项目元数据
├── README.md                 # 项目概览
├── .growth/                  # 三层历史
│   ├── timeline.md           # 时间线
│   ├── epochs/               # 时代划分
│   └── mutations/            # 变更记录
├── exploration/              # 选题探索
│   ├── research-proposal.md  # 研究方案 ⭐
│   ├── idea-log.md           # Idea 捕获
│   └── optimization-notes.md # 优化记录
├── planning/                 # 研究规划
├── design/                   # 研究设计
├── execution/                # 研究执行
└── assets/                   # 支持材料
```

## 与其他 Skills 协作

- **输入**: reference-library → 素材卡片
- **调用**: search-planner (阶段2), literature-dialogue (阶段3)
- **输出**: research-designer → 研究设计

## 适用领域

- 社会科学: 实证研究，可证伪假设
- 人文学科: 阐释研究，有力论点
- 跨学科: 明确学科对话位置

## 完整工作流示例

```
用户: 选题探索 技术对教育的影响

【状态检测】→ 新选题
【阶段1】→ 输出 idea-log.md
  下一步: A. 生成检索方向 / B. 导入已有文献

用户: A
【阶段2】→ 调用 search-planner → 输出 search-plan.md

用户: [手动检索文献]
用户: 导入文献 topics/我的选题/
【素材】→ reference-library 生成 material_cards/

【阶段3】→ 调用 literature-dialogue → 输出 literature-matrix.md, research-gap.md

用户: 继续选题
【状态检测】→ 已有结构化项目
【阶段4】→ 优化选题 → 输出 optimization-notes.md
【阶段5】→ 形成方案 → 输出 research-proposal.md
```

## 模板索引

| 模板 | 输出 |
|------|------|
| `templates/idea-log.md.template` | idea-log.md |
| `templates/research-proposal.md.template` | research-proposal.md |
| `templates/timeline.md.template` | .growth/timeline.md |

详见: [templates.md](references/templates.md)
