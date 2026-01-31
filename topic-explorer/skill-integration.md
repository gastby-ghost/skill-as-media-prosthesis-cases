# Skill 协作指南

## 概述

Topic Explorer 采用**调用协作**的设计模式，专注于选题讨论与优化的核心功能，将检索规划和文献对话等功能委托给专门 skills。

---

## 协作架构

```
┌─────────────────────────────────────────────────────────────┐
│                     Topic Explorer                          │
│                   (选题协调器)                              │
└─────────────────────────────────────────────────────────────┘
         │                                    │
         │ 调用                               │ 调用
         ↓                                    ↓
┌──────────────────┐              ┌─────────────────────┐
│  search-planner  │              │ literature-dialogue │
│  (检索规划)       │              │ (文献对话)           │
└──────────────────┘              └─────────────────────┘
         │                                    │
         │                                    │ 调用
         ↓                                    ↓
┌──────────────────┐              ┌─────────────────────┐
│ 用户手动检索      │              │ reference-library   │
│                  │              │ (素材库)             │
└──────────────────┘              └─────────────────────┘
```

---

## 阶段 2: 检索方向生成

### 何时调用

- 用户触发: `检索方向 [主题]`
- 阶段 1 完成后，用户选择"生成检索方向"

### 调用方式

**步骤 1: 验证输入**

```python
# 检查必需的输入文件
if not exists("idea-log.md"):
    return "❌ 未找到 idea-log.md，请先完成 Idea 捕获 (阶段 1)"
```

**步骤 2: 调用 search-planner**

```bash
# topic-explorer 自动切换到 search-planner skill
"正在调用 search-planner skill..."
```

**步骤 3: 验证输出**

```python
# 验证 search-plan.md 是否生成
if not exists("search-plan.md"):
    return "❌ search-planner 未能生成 search-plan.md"

# 验证格式
if not validate_yaml_frontmatter("search-plan.md"):
    return "❌ search-plan.md 格式错误"
```

**步骤 4: 更新 project.json**

```json
{
  "stage": 2,
  "status": "completed",
  "output_files": ["search-plan.md"],
  "generated_by": "search-planner"
}
```

### 输入输出

**输入** (topic-explorer 提供):
- `idea-log.md` - 研究兴趣点和关键词

**输出** (search-planner 生成):
- `search-plan.md` - 检索计划

**接口格式**: 详见 `../search-planner/SKILL.md`

### 用户消息示例

```
✓ 已完成 Idea 捕获 (阶段 1)

下一步: 生成检索方向

正在调用 search-planner skill...
─────────────────────────────

[search-planner 接管]
✓ 已生成检索计划 (search-plan.md)

建议的检索方向:
- 理论维度: 媒介环境学、技术哲学
- 方法维度: 问卷调查、文本分析
- 实证维度: 近5年实证研究

─────────────────────────────

[topic-explorer 接管]
✓ 阶段 2 完成

建议下一步:
A. 根据检索计划手动检索文献
B. 先导入已有文献 (导入文献 [path])
```

---

## 阶段 3: 文献整理与对话

### 何时调用

- 用户触发: `文献对话 [选题]`
- 用户触发: `文献分析 [主题]`
- 用户触发: `研究空白 [选题]`
- 用户触发: `对话位置 [选题]`
- 素材库建立后，自动建议

### 调用方式

**步骤 1: 验证输入**

```python
# 检查素材库
if not exists("assets/material_cards/"):
    return "❌ 未找到素材卡片，请先建立素材库:\n  导入文献 [path]"

# 检查素材卡片数量
card_count = count_files("assets/material_cards/*.md")
if card_count < 3:
    return f"⚠️ 素材卡片较少 ({card_count} 篇)，建议先导入更多文献"

# 检查研究问题
if not exists("idea-log.md"):
    return "❌ 未找到 idea-log.md，请先完成 Idea 捕获 (阶段 1)"
```

**步骤 2: 调用 literature-dialogue**

```bash
# topic-explorer 自动切换到 literature-dialogue skill
"正在调用 literature-dialogue skill..."
```

**步骤 3: 验证输出**

```python
# 验证三个输出文件
required_files = [
    "literature-matrix.md",
    "research-gap.md",
    "conversation-position.md"
]

for file in required_files:
    if not exists(file):
        return f"❌ literature-dialogue 未能生成 {file}"
    if not validate_yaml_frontmatter(file):
        return f"❌ {file} 格式错误"
```

**步骤 4: 更新 project.json**

```json
{
  "stage": 3,
  "status": "completed",
  "output_files": [
    "literature-matrix.md",
    "research-gap.md",
    "conversation-position.md"
  ],
  "generated_by": "literature-dialogue",
  "source_material_cards": 15
}
```

### 输入输出

**输入** (topic-explorer 提供):
- `assets/material_cards/` - 素材卡片 (来自 reference-library)
- `idea-log.md` - 研究问题 (可选)

**输出** (literature-dialogue 生成):
- `literature-matrix.md` - 文献整理矩阵
- `research-gap.md` - 研究空白分析
- `conversation-position.md` - 对话位置定位

**接口格式**: 详见 `../literature-dialogue/SKILL.md`

### 用户消息示例

```
✓ 素材库已建立 (15 篇文献)

下一步: 与文献对话，发现研究空白

正在调用 literature-dialogue skill...
─────────────────────────────

[literature-dialogue 接管]
✓ 已生成文献整理矩阵 (literature-matrix.md)
✓ 已识别研究空白 (research-gap.md)
✓ 已定位对话位置 (conversation-position.md)

发现的研究空白:
1. 缺乏教育情境下的实证研究 (⭐⭐⭐⭐⭐)
2. "批判性思维"概念未被历史化 (⭐⭐⭐⭐)
3. 缺少跨文化比较研究 (⭐⭐⭐)

─────────────────────────────

[topic-explorer 接管]
✓ 阶段 3 完成

建议下一步:
A. 优化选题 (基于研究空白)
B. 查看详细文献对话
C. 继续导入更多文献
```

---

## 素材库集成 (调用 reference-library)

### 何时调用

- 用户触发: `导入文献 [path]`
- 检索计划生成后，建议用户导入文献

### 调用方式

**步骤 1: 验证路径**

```python
# 验证路径是否存在
if not exists(path):
    return f"❌ 路径不存在: {path}"

# 检查是否为文献文件夹
if not is_directory(path):
    return "❌ 请提供文献文件夹路径"
```

**步骤 2: 调用 reference-library**

```bash
# topic-explorer 自动切换到 reference-library skill
"正在调用 reference-library skill..."
```

**步骤 3: 验证输出**

```python
# 验证素材卡片是否生成
if not exists("assets/material_cards/"):
    return "❌ reference-library 未能生成素材卡片"

# 检查素材卡片数量
card_count = count_files("assets/material_cards/*.md")
if card_count == 0:
    return "⚠️ 未生成素材卡片"
```

**步骤 4: 更新 project.json**

```json
{
  "reference_library": {
    "status": "initialized",
    "material_count": 15,
    "card_count": 15,
    "last_updated": "2026-01-31T00:00:00Z"
  }
}
```

### 输入输出

**输入** (用户提供):
- 文献路径 (PDF 文件夹)

**输出** (reference-library 生成):
- `assets/material_cards/` - 素材卡片
- `assets/materials/` - 符号链接

**接口格式**: 详见 `../reference-library/SKILL.md`

---

## 非线性流程支持

Topic Explorer 支持灵活的非线性工作流程：

### 场景 1: 先有文献，后做选题

```
用户: [已有素材库]
用户: 选题探索 技术对教育的影响

topic-explorer:
  [阶段 1: Idea 捕获]
  ✓ idea-log.md

  检测到素材库 (15 篇文献)

  下一步:
  A. 生成检索方向 (补充新文献)
  B. 直接进行文献对话 (使用现有文献)

用户: B

topic-explorer: 正在调用 literature-dialogue skill...
[literature-dialogue 执行]
```

### 场景 2: 跳过检索，直接选题

```
用户: 选题探索 技术对教育的影响

topic-explorer:
  [阶段 1: Idea 捕获]
  ✓ idea-log.md

  下一步:
  A. 生成检索方向 (推荐)
  B. 直接进入选题优化 (如果有初步想法)

user: B

topic-explorer:
  [阶段 4: 选题优化]
  基于初步想法进行优化讨论...
```

### 场景 3: 迭代优化选题

```
用户: 优化选题 技术媒介与认知能力

topic-explorer:
  [读取 project.json]
  当前阶段: 5 (已完成)

  检测到已有文献对话

  [执行阶段 4: 选题优化]
  基于文献对话进行批判性讨论...
```

---

## 错误处理

### Skill 调用失败

**场景**: 调用的 skill 未能生成预期输出

**处理**:
```
❌ search-planner 未能生成 search-plan.md

可能的原因:
1. idea-log.md 格式不正确
2. idea-log.md 内容不完整
3. search-planner skill 内部错误

建议:
1. 检查 idea-log.md 是否完整
2. 手动触发: 检索方向 [主题]
3. 查看 search-planner/SKILL.md 了解详细要求
```

### 输入验证失败

**场景**: 必需的输入文件不存在

**处理**:
```
❌ 未找到素材卡片

请先建立素材库:
  导入文献 [路径]

素材库会生成素材卡片，包含:
- 文献元数据
- 核心论点
- 关键概念
- 局限性
```

---

## 质量保证

### 调用前检查

- [ ] 必需的输入文件存在
- [ ] 输入文件格式正确
- [ ] 用户了解即将调用的 skill

### 调用后验证

- [ ] 预期的输出文件已生成
- [ ] 输出文件格式正确 (YAML frontmatter)
- [ ] 输出内容完整 (非空、无缺失字段)

### 用户反馈

- [ ] 清晰告知用户正在调用哪个 skill
- [ ] 展示 skill 的输出摘要
- [ ] 提供下一步建议

---

## 相关文档

- **search-planner**: `../search-planner/SKILL.md`
- **literature-dialogue**: `../literature-dialogue/SKILL.md`
- **reference-library**: `../reference-library/SKILL.md`
- **共享接口**: `../shared/interfaces.md`
- **工作流程示例**: `../shared/workflow-examples.md`
