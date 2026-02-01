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

## 在三层架构中的定位

**Topic Explorer 属于研究层（Research Layer）**

根据 `structure.md` 定义的三层分离架构：

```
┌─────────────────────────────────────────────────────────────────┐
│                    素材层 (Material Layer)                       │
│            通用知识库，跨项目复用                                 │
├─────────────────────────────────────────────────────────────────┤
│                 素材中介层 (Material Mediator)                   │
│      从素材层智能筛选，为研究层和输出层提供素材支持               │
│      - reference-library: 通用素材筛选与组织                     │
├─────────────────────────────────────────────────────────────────┤
│                    研究层 (Research Layer)                       │
│            选题特定的探索、验证、迭代                             │
│            - topic-explorer: 选题探索 ⭐                          │
│            - search-planner: 检索方向规划                         │
│            - literature-dialogue: 文献对话                        │
│            - research-designer: 研究设计                          │
│            - research-iterator: 研究迭代                          │
│            - arguments-generator: 生成 arguments.yaml           │
├─────────────────────────────────────────────────────────────────┤
│                    输出层 (Output Layer)                         │
│            读取整个研究项目目录进行学术表达                       │
└─────────────────────────────────────────────────────────────────┘
```

**核心职责**：从模糊 idea 提炼可操作研究问题

**最终输出**：`exploration/research-proposal.md`

**与其他研究层 skills 的关系**：
- 调用 **search-planner**：生成检索方向（阶段 2）
- 调用 **literature-dialogue**：文献对话与空白定位（阶段 3）
- 输出到 **research-designer**：基于 research-proposal.md 进行研究设计
- 输出到 **arguments-generator**：基于所有研究阶段产物生成 arguments.yaml

详见：`../../../structure.md`

---

## 上下文加载规则（核心机制）

Topic Explorer 采用**完整项目上下文感知**的设计，每次调用都自动按优先级加载项目文件。

### 9种文件优先级加载规则

| 优先级 | 文件 | 用途 | 必需性 |
|--------|------|------|--------|
| 1 | `exploration/research-proposal.md` | 现有研究方案 | 如存在则优先 |
| 2 | `exploration/idea-log.md` | 原始想法和演化过程 | 核心输入 |
| 3 | `planning/literature-matrix.md` | 了解已有文献基础 | 如存在则加载 |
| 4 | `planning/research-gap.md` | 定位研究价值 | 如存在则加载 |
| 5 | `design/research-plan.md` | 了解研究方法设计 | 如存在则加载 |
| 6 | `execution/iteration-history.md` | 理解研究演化路径 | 如存在则加载 |
| 7 | `.growth/timeline.md` | 了解项目演化历史 | 自动初始化 |
| 8 | `assets/material_cards/*.md` | 基于具体文献进行讨论 | 可选 |
| 9 | `project.json` | 了解项目状态和配置 | 核心 |

### 阶段感知加载策略

根据项目所处阶段，动态调整上下文加载重点：

**Exploration 阶段**（选题探索）：
- 重点加载：`research-proposal.md`、`idea-log.md`、`timeline.md`
- 优化方向：选题聚焦、问题提炼

**Planning 阶段**（研究规划）：
- 重点加载：`literature-matrix.md`、`research-gap.md`、`material_cards/`
- 优化方向：基于文献对话优化选题

**Design 阶段**（研究设计）：
- 重点加载：`research-plan.md`、`literature-matrix.md`
- 优化方向：研究设计可行性

**Execution 阶段**（研究执行）：
- 重点加载：`iteration-history.md`、`analysis/*`
- 优化方向：基于初步结果调整选题

**Output 阶段**（论证生成）：
- 重点加载：所有阶段产物 + `arguments.yaml`
- 优化方向：整合研究成果

### 增量优化机制

**关键特性**：每次调用都能基于现有项目状态进行优化，而非从零开始

**检测逻辑**：
```python
def detect_project_state(topic_path: str) -> dict:
    """
    自动检测项目状态

    Returns:
        dict: {
            'is_new': bool,           # 是否为新选题
            'current_stage': str,     # 当前所处阶段
            'existing_files': list,   # 已存在的文件
            'missing_files': list,    # 缺失的文件
            'optimization_focus': str # 建议的优化重点
        }
    """
```

**场景示例**：

**场景 A - 新选题**：
- 检测结果：`is_new = True`
- 加载策略：只加载 `project.json`（初始化）
- 执行模式：完整的五阶段流程

**场景 B - 已有选题，处于 exploration 阶段**：
- 检测结果：`current_stage = 'exploration'`
- 加载策略：重点加载 `idea-log.md`、`research-proposal.md`
- 执行模式：优化选题聚焦度

**场景 C - 已有选题，处于 planning 阶段**：
- 检测结果：`current_stage = 'planning'`
- 加载策略：重点加载 `literature-matrix.md`、`research-gap.md`
- 执行模式：基于文献对话优化选题

详见：`modules/context-loader.md`

---

## `.growth/` 历史维护机制

Topic Explorer 负责初始化并维护 `.growth/` 文件夹结构，实现**三层历史维护**。

### 三层历史结构

```
.growth/
├── timeline.md          # 时间线记录（每次调用自动更新）
├── epochs/              # 时代划分（阶段完成时创建）
│   ├── epoch-001-exploration.md
│   ├── epoch-002-planning.md
│   └── ...
└── mutations/           # 变更记录（重要变更时创建）
    ├── mutation-001.md
    └── ...
```

### timeline.md：时间线记录

**格式**：
```markdown
# Timeline: 项目时间线

| 时间戳 | 事件 | 阶段 | 详细说明 | 关联文件 |
|--------|------|------|----------|----------|
| 2026-01-31T10:00:00Z | 选题创建 | exploration | 从模糊idea出发 | exploration/idea-log.md |
| 2026-02-05T15:30:00Z | 检索方向生成 | planning | 调用search-planner | planning/search-plan-v1.md |
| 2026-02-10T09:00:00Z | 文献对话完成 | planning | 发现研究空白 | planning/research-gap.md |
```

**更新时机**：每次 skill 调用完成时

### epochs/：时代划分

**用途**：记录每个研究阶段的完整历史

**创建时机**：阶段完成时

**格式**：
```markdown
# Epoch 001: Exploration（选题探索）

**时间范围**：2026-01-31 ~ 2026-02-05
**前置条件**：无
**触发事件**：用户输入"技术媒介与认知能力"

## 阶段目标
提炼可操作的研究问题

## 主要产出
- idea-log.md
- research-proposal.md (v1.0)

## 关键决策
1. 2026-02-01: 从模糊idea聚焦到"数字媒介对深度阅读的影响"
2. 2026-02-03: 确定采用人文学科研究路径

## 下一步
进入 planning 阶段，生成检索方向
```

### mutations/：变更记录

**用途**：记录每次重要修改

**创建时机**：重要变更时（研究问题调整、研究转向等）

**格式**：
```markdown
# Mutation 001: 修订研究问题

**时间**：2026-02-10T10:00:00Z
**触发者**：research-iterator
**类型**：研究问题调整

## 修改内容
- 旧问题："技术媒介对认知能力的影响"
- 新问题："数字媒介使用类型对深度阅读能力的差异化影响"

## 修改理由
初步数据显示：使用时长与深度阅读能力呈正相关，与假设相反

## 影响分析
- 影响文件：research-proposal.md, research-plan.md
- 影响阶段：design/, execution/
- 需要重新：收集数据、检验假设

## 关联 Mutation
- Parent: mutation-000 (初始版本)
- Children: mutation-002 (研究设计调整)
```

### 初始化与维护

**初始化**：首次调用时自动创建 `.growth/` 文件夹结构

**维护规则**：
- `timeline.md`：每次调用自动追加
- `epochs/`：阶段完成时创建新的 epoch
- `mutations/`：重要变更时创建新的 mutation

详见：`modules/history-manager.md`

---

## 五阶段工作流程（增量优化模式）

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

## 项目结构（嵌套目录）

根据 `structure.md` 定义的"带生长年轮的研究树"结构：

```
topics/{选题}/
├── project.json               # 项目元数据
├── README.md                  # 项目概览
├── .growth/                   # ⭐ 三层历史维护机制
│   ├── timeline.md            # 时间线
│   ├── epochs/                # 时代划分
│   │   ├── epoch-001-exploration.md
│   │   ├── epoch-002-planning.md
│   │   └── ...
│   └── mutations/             # 变更记录
│       ├── mutation-001.md
│       └── ...
│
├── exploration/               # 【根】选题探索
│   ├── research-proposal.md   # 研究方案
│   ├── idea-log.md            # Idea 捕获
│   └── optimization-notes.md  # 优化记录
│
├── planning/                  # 【基于 exploration】研究规划
│   ├── search-plan-v{N}.md    # 检索方向（支持多次迭代）
│   ├── literature-matrix.md   # 文献矩阵
│   ├── research-gap.md        # 研究空白
│   └── conversation-position.md # 对话位置
│
├── design/                    # 【基于 planning】研究设计
│   ├── research-plan.md       # 研究计划
│   └── methodology.md         # 方法说明
│
├── execution/                 # 【基于 design】研究执行
│   ├── experiments/           # 实验记录
│   ├── fieldwork/             # 田野调查
│   └── analysis/              # 分析综合
│
├── output/                    # 【基于所有阶段】最终论证
│   ├── arguments.yaml         # ⭐ 结构化论证
│   └── arguments/             # 详细论证说明
│
└── assets/                    # 支持材料
    ├── material_cards/        # 素材卡片
    ├── materials/             # 符号链接 → material/
    └── api_analyses/          # API 分析
```

**状态转换**: exploration → planning → design → execution → output

**目录特点**：
- **嵌套依赖**: 每个阶段目录基于前一阶段的产物
- **历史维护**: `.growth/` 文件夹记录完整演化历史
- **生长痕迹**: epochs/ 记录每个阶段的完整历史
- **迭代支持**: mutations/ 记录每次重要修改

详见：`../../../structure.md`（第六章：项目文件夹总览）

---

## 协作式交互原则

**核心原则：提供选项，而非单向提问**

每个阶段提供 A/B/C 三选项：

**A. AI 建议主导** - 快速头脑风暴
**B. AI 分析主导** - 基于素材库严谨分析
**C. 用户主导** - 用户提出，AI 批判

详见：`references/interaction-patterns.md`（包含 A/B/C 模式、上下文感知、阶段感知等完整交互说明）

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
2. 读取交互模式说明（`references/interaction-patterns.md`）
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
| `modules/context-loader.md` | 项目上下文加载（9优先级） | 全阶段 |
| `modules/history-manager.md` | .growth/ 历史维护 | 全阶段 |
| `modules/idea-capture.md` | Idea 捕获与提炼 | 阶段 1 |
| `modules/topic-optimization.md` | 选题优化讨论 | 阶段 4 |
| `modules/final-proposal.md` | 研究方向形成 | 阶段 5 |
| `modules/templates.md` | 模板使用说明 | 全阶段 |
| `skill-integration.md` | Skill 协作指南 | 全阶段 |

### 参考文档

| 文档 | 用途 |
|------|------|
| `references/interaction-patterns.md` | 交互模式详细说明（A/B/C、上下文感知、阶段感知） |
| `references/examples.md` | 完整工作流程示例 |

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
