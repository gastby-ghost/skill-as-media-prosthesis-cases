# 阶段 5：研究方向形成

## 阶段目标

整合前四个阶段的产物，输出结构化的研究方案。

**输入**：`idea-log.md`、`search-plan.md`、`literature-matrix.md`、`optimization-notes.md`
**输出**：`research-proposal.md` - 可直接用于开题报告的研究方案

---

## 核心理念

**好的研究方案是清晰、完整、有说服力的。**

本阶段整合所有工作，产出：
1. 清晰的研究问题
2. 明确的论点/假设
3. 扎实的文献基础
4. 可行的研究设计
5. 清晰的研究意义

---

## 符合 structure.md 的输出格式

### YAML Front Matter 要求

`research-proposal.md` 必须包含完整的 YAML Front Matter：

```yaml
---
title: "选题标题"
version: 1.0
created: "TEMPLATE_TIME"
modified: "TEMPLATE_TIME"
author: "研究者姓名"
stage: exploration
status: in_progress
depends_on:
  - "../planning/literature-matrix.md"
  - "exploration/idea-log.md"
changelog:
  - version: 1.0
    date: "TEMPLATE_TIME"
    description: "初始研究方案"
lineage:
  - epoch-001
  - current
---
```

### 字段说明

| 字段 | 类型 | 必需 | 说明 |
|------|------|------|------|
| `title` | string | ✅ | 选题标题 |
| `version` | number | ✅ | 版本号 |
| `created` | string | ✅ | 创建时间（ISO 8601） |
| `modified` | string | ✅ | 修改时间（ISO 8601） |
| `author` | string | ✅ | 研究者姓名 |
| `stage` | string | ✅ | 当前阶段 |
| `status` | string | ✅ | 状态（in_progress/completed） |
| `depends_on` | array[string] | ✅ | 依赖文件路径 |
| `changelog` | array[object] | ✅ | 版本变更历史 |
| `lineage` | array[string] | ✅ | 演化路径（epoch 列表） |

### 输出文件路径

根据 `structure.md` 定义的嵌套目录结构：

```
topics/{选题}/
└── exploration/
    └── research-proposal.md  # 输出位置
```

详见：`templates/research-proposal.md.template`

---

## 版本管理规则

### 版本号递增规则

**小版本号递增**（1.0 → 1.1 → 1.2...）：
- 场景：内容修订、补充、优化
- 示例：基于文献对话调整选题、补充研究设计细节

**大版本号递增**（1.0 → 2.0 → 3.0...）：
- 场景：重大变更、研究问题调整、研究转向
- 示例：mutation 创建后的大版本更新、研究问题根本性改变

### 版本更新流程

```python
def update_proposal_version(topic_path: str, change_type: str, description: str):
    """
    更新 research-proposal.md 版本

    Args:
        topic_path: 选题目录路径
        change_type: 变更类型（minor/major）
        description: 变更描述
    """
    proposal_path = os.path.join(topic_path, 'exploration/research-proposal.md')

    # 读取现有版本
    with open(proposal_path, 'r', encoding='utf-8') as f:
        content = f.read()
        frontmatter, body = split_frontmatter(content)
        current_version = frontmatter.get('version', 1.0)

    # 确定新版本号
    if change_type == 'major':
        new_version = int(current_version) + 1
    else:
        new_version = current_version + 0.1

    # 更新 frontmatter
    frontmatter['version'] = new_version
    frontmatter['modified'] = datetime.now().isoformat()

    # 添加 changelog 条目
    changelog_entry = {
        'version': new_version,
        'date': datetime.now().isoformat(),
        'description': description
    }
    frontmatter['changelog'].insert(0, changelog_entry)

    # 更新 lineage
    if change_type == 'major':
        # 创建新 epoch 时更新
        frontmatter['lineage'].append(f'epoch-{new_version:03d}')

    # 写回文件
    new_content = merge_frontmatter_body(frontmatter, body)
    with open(proposal_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
```

### 与 .growth/ 的联动

**创建 mutation 时自动更新版本**：

```python
# 当创建 mutation 时
if change_type == 'major':
    create_mutation(...)
    update_proposal_version(topic_path, 'major', description)
    # 创建新的 epoch
    create_epoch(...)
```

### 版本历史示例

```yaml
changelog:
  - version: 2.0
    date: "2026-02-10T10:00:00Z"
    description: "基于初步数据调整研究问题"
  - version: 1.2
    date: "2026-02-05T14:30:00Z"
    description: "根据文献对话缩小选题范围"
  - version: 1.1
    date: "2026-02-03T09:00:00Z"
    description: "补充研究设计细节"
  - version: 1.0
    date: "2026-02-01T10:00:00Z"
    description: "初始研究方案"

lineage:
  - epoch-001  # 初始探索
  - epoch-002  # 文献对话
  - current    # 当前版本
```

---

## 执行流程

### 步骤 1：整合所有阶段产物

读取前四个阶段的所有文件，提取关键信息。

**AI 行为**：
1. 提取 `idea-log.md` 中的关键词和方向
2. 提取 `search-plan.md` 中的检索策略
3. 提取 `literature-matrix.md` 中的核心文献和空白
4. 提取 `optimization-notes.md` 中的最终选题

**对话引导**：
```
【阶段 5：研究方向形成】

正在整合前四个阶段的工作...

✓ 已读取 idea-log.md
✓ 已读取 search-plan.md
✓ 已读取 literature-matrix.md
✓ 已读取 optimization-notes.md

【整合结果】

基于你的探索过程，我整理了完整的研究方案：

**选题**：[最终选题]

**关键文献**：
- 支持：[N] 篇
- 反对：[N] 篇
- 方法：[N] 篇
- 理论：[N] 篇

**研究空白**：[具体描述]

**创新点**：
1. [创新 1]
2. [创新 2]

现在生成完整的研究方案。

你希望：

A. 生成完整的研究方案（推荐）
B. 先预览大纲，再决定
C. 调整某些部分
```

---

### 步骤 2：生成研究方案

从模板创建 `research-proposal.md`，填写完整内容。

**模板结构**（详见 `templates/research-proposal.md.template`）：

1. **基本信息** - 标题、类型、领域
2. **研究问题（RQ）** - 主 RQ + 子 RQ
3. **假设/论点** - 社会科学用假设，人文学科用论点
4. **研究意义** - 理论意义 + 实践意义
5. **文献综述** - 核心概念 + 文献梳理 + 理论框架 + 研究空白
6. **研究设计** - 范式 + 方法 + 流程
7. **预期结果** - 量化/质性预期
8. **伦理考虑**（如适用）
9. **可行性与局限** - 可行性分析 + 局限性讨论
10. **所需资源** - 数据、文献、工具
11. **时间表** - 研究阶段划分
12. **参考文献** - 完整引用列表

---

### 步骤 3：质量检查

生成后进行质量检查。

**检查清单**：
- [ ] 研究问题清晰、具体、可辩论
- [ ] 假设/论点明确、可检验/可论证
- [ ] 文献综述覆盖主要观点
- [ ] 研究空白明确
- [ ] 研究设计可行
- [ ] 预期结果合理
- [ ] 伦理考虑充分（如涉及人类被试）

**对话引导**：
```
【研究方案已生成】

✓ research-proposal.md 已创建

【质量检查】

让我进行最后检查...

✅ 研究问题：清晰、具体
✅ 假设/论点：明确
⚠️ 研究设计：[具体问题]

建议：
[具体改进建议]

你希望：

A. 采纳所有建议
B. 部分采纳
C. 保持当前版本
```

---

## 研究方案要素说明

### 1. 研究问题（RQ）

**要求**：
- 清晰、具体、可辩论
- 避免是/否问题（除非是假设检验）
- 主 RQ + 子 RQ 结构（如有）

**示例**：

**社会科学**：
```
主 RQ: 教育技术如何改变大学生的批判性思维习惯？
  子 RQ1: 技术使用频率与批判性思维得分的关系是什么？
  子 RQ2: 师生对"学习"概念的理解如何因技术而改变？
```

**人文学科**：
```
主 RQ: 技术话语如何重构"学习"的概念？
  子 RQ1: 政策文件中"学习"的定义如何演变？
  子 RQ2: 这种重构背后隐含什么技术哲学？
```

### 2. 假设/论点

**社会科学（假设）**：
- 可证伪
- 明确变量关系
- 可操作化

**人文学科（论点）**：
- 可论证
- 基于史料/文本
- 有理论深度

### 3. 研究意义

**理论意义**：
- 填补研究空白
- 修正前人研究
- 提供新视角

**实践意义**：
- 政策建议
- 实践改进
- 社会价值

### 4. 文献综述

**核心要素**：
- 核心概念定义
- 主要文献梳理（主题分组）
- 理论框架
- **研究空白**（关键）

### 5. 研究设计

**关键问题**：
- 研究范式：实证/阐释/批判
- 研究方法：具体方法 + 操作步骤
- 数据来源：如何获取
- 分析方法：如何分析

---

## 社会科学 vs 人文学科

### 社会科学实证研究

**特点**：
- 可证伪假设
- 量化/质性数据
- 统计分析/编码分析

**方案结构**：
```
研究问题
├── 假设（H1, H2, ...）
├── 变量操作化
├── 研究设计（实验/调查/混合）
├── 数据收集
├── 统计分析
└── 预期结果
```

### 人文学科阐释研究

**特点**：
- 可论证论点
- 史料/文本分析
- 理论阐释

**方案结构**：
```
研究问题
├── 论点（主论点 + 分论点）
├── 理论框架
├── 文本/史料选择
├── 分析方法（话语分析/文本分析）
├── 阐释逻辑
└── 预期贡献
```

---

## 协作式交互示例

### 示例 1：整合成功

```
Skill:【阶段 5：研究方向形成】

     正在整合前四个阶段的工作...

     ✓ 已读取 idea-log.md
     ✓ 已读取 search-plan.md
     ✓ 已读取 literature-matrix.md（15 篇文献）
     ✓ 已读取 optimization-notes.md

     【整合结果】

     基于你的探索过程，我整理了完整的研究方案：

     **选题**：
     "注意力经济逻辑如何通过教育技术重构课堂讨论？"

     **关键文献**：
     - 支持型：5 篇
     - 反对型：2 篇
     - 方法型：4 篇
     - 理论型：4 篇

     **研究空白**：
     现有研究多关注技术效能，缺少对技术背后的注意力经济逻辑的批判性分析

     **创新点**：
     1. 引入注意力经济理论到教育技术研究
     2. 关注课堂讨论这一具体场景
     3. 混合方法（问卷 + 话语分析）

     现在生成完整的研究方案。

     你希望：

     A. 生成完整的研究方案（推荐）
     B. 先预览大纲，再决定
     C. 调整某些部分

User: A

Skill: 好的，让我从模板创建研究方案...

     [读取 templates/research-proposal.md.template]
     [填写内容]

     【研究方案已生成】

     ✓ research-proposal.md 已创建（第 5 版本）

     【质量检查】

     让我进行最后检查...

     ✅ 研究问题：清晰、具体
     ✅ 论点：明确、可论证
     ✅ 文献综述：覆盖全面
     ✅ 研究空白：突出
     ✅ 研究设计：可行
     ✅ 混合方法：设计合理

     研究方案已完成！可直接用于开题报告。

     下一步：

     A. 开始文献精读
     B. 进入研究设计阶段
     C. 导出为其他格式

User: B

Skill: 好的，研究设计阶段可以配合以下技能：

     - research-designer（研究设计 skill）
     - 或者直接开始数据收集

     你希望：
     [...]
```

---

## 阶段 5 复查清单

**完成标准**：
- [ ] `research-proposal.md` 已创建并填写完整
- [ ] 研究问题清晰、具体、可辩论
- [ ] 假设/论点明确
- [ ] 文献综述覆盖主要观点
- [ ] 研究空白明确
- [ ] 研究设计可行
- [ ] 质量检查通过

**质量检查**：
- [ ] 研究问题是否可操作？
- [ ] 假设是否可证伪（社会科学）或论点是否可论证（人文学科）？
- [ ] 文献综述是否覆盖主要观点？
- [ ] 研究空白是否明确？
- [ ] 研究设计是否可行？
- [ ] 预期结果是否合理？
- [ ] 伦理考虑是否充分（如适用）？

---

## 注意事项

### 研究问题质量

**好的研究问题**：
- ✅ 清晰、具体
- ✅ 可辩论
- ✅ 可操作
- ✅ 有理论/实践意义

**不好的研究问题**：
- ❌ 过于宽泛："技术对教育的影响"
- ❌ 是/否问题："技术是否影响教育？"
- ❌ 伪问题："如何用技术提高教育质量？"（预设了技术能提高）

### 研究设计可行性

**数据可获得性**：
- 量化数据：样本是否可获取？
- 质性数据：访谈对象是否愿意参与？
- 史料/文本：是否可获得？

**时间成本**：
- 问卷设计 + 施测 + 分析：至少 3-6 个月
- 深度访谈（20-30 人）：2-4 个月
- 文本分析：视文本量

**技术难度**：
- 统计分析：是否掌握？
- 质性分析软件：是否需要学习？
- 话语分析方法：是否熟悉？

### 伦理考虑

**如涉及人类被试**：
- [ ] 知情同意
- [ ] 隐私保护
- [ ] 数据匿名化
- [ ] 机构审查（IRB）审批（如需要）

---

## 相关技能

- **research-designer** - 研究设计详细指导
- **paper-writing-sop** - 社会科学论文写作
- **humanities-paper-writing-sop** - 人文学科论文写作
