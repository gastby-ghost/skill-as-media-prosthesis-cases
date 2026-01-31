---
name: topic-explorer
description: "学术研究选题打磨系统，专注于选题的讨论与优化。使用场景：(1) 从模糊idea提炼可操作研究问题，(2) 通过协作式批判对话优化选题，(3) 形成结构化研究方案。支持社会科学/人文学科/跨学科研究。检索方向生成会调用 search-planner skill，文献对话会调用 literature-dialogue skill。使用「选题探索 [想法]」「优化选题 [题目]」「继续选题」触发。"
---

# 选题探索与优化系统

## 核心理念

**好的选题不是拍脑袋想出来的，而是从模糊的 idea 出发，通过系统的讨论、批判、优化，逐步打磨出来的。**

## 设计原则

**单一职责 + 调用协作**

Topic Explorer 专注于**选题讨论与优化**的核心功能，其他环节通过调用专门 skills 完成：

| 阶段 | 负责模块 | 说明 |
|------|----------|------|
| Idea 捕获与提炼 | topic-explorer (阶段1) | **核心功能** - 从零到一的关键 |
| 检索方向生成 | → 调用 **search-planner** | 专门的检索规划 skill |
| 文献整理与对话 | → 调用 **literature-dialogue** | 专门的文献对话 skill |
| 素材库管理 | → 调用 **reference-library** | 专门的素材库 skill |
| 选题优化讨论 | topic-explorer (阶段4) | **核心功能** - 协作式批判 |
| 研究方向形成 | topic-explorer (阶段5) | **核心功能** - 整合输出 |

详见：`skill-integration.md`

---

## 三阶段核心流程

### 阶段 1: Idea 捕获与提炼

**目标**: 从用户模糊的想法出发，提炼出可操作的研究兴趣点。

**输入**: 用户感兴趣的现象、矛盾、问题（可以是任何形式）

**输出**: `idea-log.md` - 结构化的 idea 捕获日志

**执行**: topic-explorer 直接执行

详见：`modules/idea-capture.md`

---

### 阶段 2: 检索方向生成 (调用 search-planner)

**目标**: 为研究主题生成系统化的文献检索策略。

**输入**: `idea-log.md` (研究兴趣点)

**输出**: `search-plan.md` - 检索方向与策略

**执行**: **调用 search-planner skill**

```bash
# 用户触发
用户: 检索方向 [主题]

# topic-explorer 自动调用
topic-explorer: 正在调用 search-planner skill...
search-planner: [生成 search-plan.md]
```

详见：`skill-integration.md#检索方向生成`

---

### 阶段 3: 文献整理与对话 (调用 literature-dialogue)

**目标**: 与已有文献进行批判性对话，发现研究空白，定位学术对话位置。

**输入**:
- `assets/material_cards/` (来自 reference-library)
- `idea-log.md` (研究问题)

**输出**:
- `literature-matrix.md` - 文献整理矩阵
- `research-gap.md` - 研究空白分析
- `conversation-position.md` - 对话位置定位

**执行**: **调用 literature-dialogue skill**

```bash
# 用户触发
用户: 文献对话 [选题]

# topic-explorer 自动调用
topic-explorer: 正在调用 literature-dialogue skill...
literature-dialogue: [生成文献对话输出]
```

详见：`skill-integration.md#文献对话`

---

### 阶段 4: 选题优化讨论

**目标**: 通过协作式批判性对话，优化研究问题。

**输入**:
- `idea-log.md` (原始想法)
- `literature-matrix.md` (文献基础)
- `research-gap.md` (研究空白)

**输出**: `optimization-notes.md` - 选题优化记录

**执行**: topic-explorer 直接执行

**核心**: A/B/C 协作式交互，提供批判性反馈

详见：`modules/topic-optimization.md`

---

### 阶段 5: 研究方向形成

**目标**: 整合所有前期工作，输出结构化研究方案。

**输入**:
- `idea-log.md`
- `search-plan.md` (来自 search-planner)
- `literature-matrix.md`, `research-gap.md`, `conversation-position.md` (来自 literature-dialogue)
- `optimization-notes.md`

**输出**: `research-proposal.md` - 最终研究方案

**执行**: topic-explorer 直接执行

详见：`modules/final-proposal.md`

---

## 适用领域

- **社会科学**: 实证研究，可证伪假设
- **人文学科**: 阐释研究，有力论点
- **跨学科**: 明确学科对话位置

---

## 触发命令

### 选题探索 (完整流程)

```bash
选题探索 [想法描述]
开始选题 [感兴趣的主题]
```

**执行**: 完整的五阶段流程（自动调用相关 skills）

### 优化选题 (聚焦阶段4)

```bash
优化选题 [题目]
选题评估 [题目]
```

**执行**: 直接进入阶段 4，基于已有文献进行优化讨论

### 检索方向 (调用 search-planner)

```bash
检索方向 [主题]
```

**执行**: 调用 search-planner skill

### 文献对话 (调用 literature-dialogue)

```bash
文献对话 [选题]
文献分析 [主题]
研究空白 [选题]
对话位置 [选题]
```

**执行**: 调用 literature-dialogue skill

### 继续工作

```bash
继续选题
选题状态
```

**执行**: 读取 project.json，从上次中断处继续

---

## 项目结构

```
topics/{选题主题}/
├── project.json              # 选题状态管理
├── idea-log.md               # Idea 捕获日志 (阶段1)
├── search-plan.md            # 检索方向与策略 (阶段2, search-planner)
├── literature-matrix.md      # 文献整理矩阵 (阶段3, literature-dialogue)
├── research-gap.md           # 研究空白分析 (阶段3, literature-dialogue)
├── conversation-position.md  # 对话位置定位 (阶段3, literature-dialogue)
├── optimization-notes.md     # 选题优化记录 (阶段4)
├── research-proposal.md      # 最终研究方案 (阶段5)
├── assets/                   # 支持材料
│   ├── material_cards/       # 素材卡片 (来自 reference-library)
│   ├── materials/            # 符号链接 (来自 reference-library)
│   ├── literature-dialogue/  # 文献对话输出
│   └── search-plans/         # 检索计划
└── versions/                 # 版本历史
```

---

## 协作式交互原则

**核心原则：提供选项，而非单向提问**

每个阶段提供 A/B/C 三选项：

**A. AI 建议主导** - 快速头脑风暴
**B. AI 分析主导** - 基于素材库严谨分析
**C. 用户主导** - 用户提出，AI 批判

详见：`modules/collaborative-interaction.md`

---

## 与其他 Skills 的协作

### 输入来源

- **reference-library** - 提供素材卡片
- **用户手动检索** - 根据检索计划获取文献

### 调用的 Skills

- **search-planner** - 检索方向规划
- **literature-dialogue** - 文献对话与空白定位
- **reference-library** - 素材库管理

### 输出目标

- **research-designer** - 研究设计 (基于 research-proposal.md)
- **paper-writing-sop** - 社会科学论文写作
- **humanities-paper-writing-sop** - 人文学科论文写作

---

## 使用指南

### 初始化时

1. 读取 SKILL.md（本文件）
2. 读取协作交互原则（`modules/collaborative-interaction.md`）
3. 读取 Skill 集成指南（`skill-integration.md`）
4. 创建项目目录结构

### 进入新阶段时

**阶段 1, 4, 5** (topic-explorer 核心功能):
1. 读取对应阶段模块文件
2. 验证前置阶段状态
3. 按模块概览执行任务
4. 更新 project.json

**阶段 2, 3** (调用其他 skills):
1. 检查必需的输入文件
2. 调用对应的 skill
3. 验证输出文件格式
4. 更新 project.json

---

## 模块索引

### 核心模块

| 模块 | 用途 | 阶段 |
|------|------|------|
| `modules/idea-capture.md` | Idea 捕获与提炼 | 阶段 1 |
| `modules/topic-optimization.md` | 选题优化讨论 | 阶段 4 |
| `modules/final-proposal.md` | 研究方向形成 | 阶段 5 |
| `modules/collaborative-interaction.md` | A/B/C 交互原则 | 共用 |
| `skill-integration.md` | Skill 协作指南 | 共用 |

### 模板文件

| 模板 | 用途 | 阶段 |
|------|------|------|
| `templates/idea-log.md.template` | Idea 捕获 | 阶段 1 |
| `templates/optimization-notes.md.template` | 优化记录 | 阶段 4 |
| `templates/research-proposal.md.template` | 研究方案 | 阶段 5 |
| `templates/project.json.template` | 状态管理 | 初始化 |

**注意**: `search-plan.md`, `literature-matrix.md`, `research-gap.md`, `conversation-position.md` 的模板由各自的 skill 提供。

---

## 注意事项

### 对话流程
- ✅ 始终提供 A/B/C 选项
- ✅ AI 建议包含自我批判
- ✅ 鼓励迭代和回退

### 学术规范
- **社会科学**：可证伪性、数据可获得性
- **人文学科**：解释力、史料批判
- **跨学科**：明确学科对话位置

### 文件管理
- 只在 `topics/` 目录下工作
- 保持 project.json 同步
- 从模板创建，保留元数据区

### Skill 调用
- 阶段 2 必须调用 search-planner，不自行实现
- 阶段 3 必须调用 literature-dialogue，不自行实现
- 调用前验证输入文件存在
- 调用后验证输出文件格式

---

## 相关技能

### 研究层 Skills

- **search-planner** - 检索方向规划 (阶段 2 调用)
- **literature-dialogue** - 文献对话与空白定位 (阶段 3 调用)
- **research-designer** - 研究设计 (输出目标)
- **research-iterator** - 研究迭代优化

### 素材层 Skills

- **reference-library** - 素材库管理 (输入来源)

### 输出层 Skills

- **paper-writing-sop** - 社会科学论文写作 (输出目标)
- **humanities-paper-writing-sop** - 人文学科论文写作 (输出目标)

---

## 完整工作流程示例

```
用户: 选题探索 技术对教育的影响

【阶段 1: Idea 捕获】
topic-explorer:
  [执行 idea-capture]
  ✓ 输出: idea-log.md

  下一步建议:
  A. 生成检索方向 (推荐)
  B. 先导入已有文献

用户: A

【阶段 2: 检索方向 (调用 search-planner)】
topic-explorer: 正在调用 search-planner skill...
search-planner:
  [基于 idea-log.md 生成检索计划]
  ✓ 输出: search-plan.md

  建议的检索方向:
  - 理论维度: 媒介环境学、技术哲学
  - 方法维度: 问卷调查、文本分析
  - 实证维度: 近5年实证研究

用户: [根据 search-plan.md 手动检索文献]

【阶段 3: 文献整理 (调用 reference-library)】
用户: 导入文献 /path/to/papers
reference-library:
  [扫描、分析、生成卡片]
  ✓ 输出: material_cards/

【阶段 3: 文献对话 (调用 literature-dialogue)】
topic-explorer: 正在调用 literature-dialogue skill...
literature-dialogue:
  [读取素材卡片，生成文献对话]
  ✓ 输出: literature-matrix.md
  ✓ 输出: research-gap.md
  ✓ 输出: conversation-position.md

  发现的研究空白:
  1. 缺乏教育情境下的实证研究
  2. "批判性思维"概念未被历史化

用户: 继续选题

【阶段 4: 选题优化 (topic-explorer 核心)】
topic-explorer:
  [执行 topic-optimization]
  基于文献对话，让我们优化选题...

  A. AI 建议优化方向
  B. 基于研究空白优化
  C. 我有明确想法

  ✓ 输出: optimization-notes.md

【阶段 5: 研究方向形成 (topic-explorer 核心)】
topic-explorer:
  [执行 final-proposal]
  ✓ 输出: research-proposal.md

  交付物完成:
  ✓ idea-log.md
  ✓ search-plan.md (search-planner)
  ✓ literature-matrix.md (literature-dialogue)
  ✓ research-gap.md (literature-dialogue)
  ✓ conversation-position.md (literature-dialogue)
  ✓ optimization-notes.md
  ✓ research-proposal.md

  下一步建议:
  - 研究设计 [选题] (调用 research-designer)
```

---

## 更新历史

- **v2.0** (2026-01-31): 重构为轻量级选题协调器，调用专门 skills 处理检索和文献对话
- **v1.0** (2026-01-27): 初始版本，包含完整的五阶段流程
