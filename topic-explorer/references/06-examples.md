# 工作流程示例

本文档包含完整的工作流程示例，展示如何在实际场景中使用选题探索系统。

## 目录

1. [示例 1：从零开始的完整流程](#示例-1从零开始的完整流程新架构)
   - [初始化](#初始化)
   - [阶段 2：检索方向](#阶段-2检索方向调用-search-planner)
   - [阶段 3：文献整理](#阶段-3文献整理调用-reference-library--reference-library)
   - [阶段 4-5：选题优化与形成](#阶段-4-5选题优化与形成)
2. [示例 2：增量优化（已有选题）](#示例-2增量优化已有选题)
3. [示例 3：阶段感知优化](#示例-3阶段感知优化)
4. [示例 4：完整的历史维护](#示例-4完整的历史维护)
5. [示例 5：旧版选题迁移](#示例-5旧版选题迁移)
6. [交互模式总结](#交互模式总结)

---

## 示例 1：从零开始的完整流程（新架构）

**场景**：用户对"技术对教育的影响"感兴趣，从 idea 到研究方案的完整流程，展示完整的上下文加载和 `.growth/` 维护。

### 初始化

```
用户：选题探索 技术对教育的影响

Skill：【检测项目状态】

     检测结果：新选题
     → 需要创建项目目录结构
     → 初始化 .growth/ 文件夹

     【正在初始化...】

     ✓ 创建目录：topics/技术对教育的影响/
     ✓ 初始化 .growth/ 文件夹
     ✓ 创建 timeline.md
     ✓ 创建 epochs/ 和 mutations/
     ✓ 初始化 project.json

     【添加时间线记录】
     2026-02-01T10:00:00Z | 选题创建 | exploration | 从模糊idea出发 | `exploration/idea-log.md`

     【阶段 1：Idea 捕获】

     让我们先把你感兴趣的现象描述清楚。

     A. 自由描述（建议）
     B. 我有一个初步想法，但不确定
     C. 从素材库中寻找灵感

用户：A。我注意到学校买了大量 iPad，但学生批判性思维并没有提升

Skill: 很好的观察！这是一个有趣的矛盾。

     【关键词提炼】
     核心概念：
     - 智慧教育（smart education）
     - 教育技术（educational technology）
     - 批判性思维（critical thinking）
     - 技术依赖（technology dependency）

     潜在矛盾：
     - 技术投入增加 vs 思维能力下降
     - 教师期望 vs 实际效果

     [创建 `exploration/idea-log.md`]
```

### 阶段 2：检索方向（调用 search-planner）

```
用户：继续选题

Skill：【上下文加载】

     正在按优先级加载项目上下文...
     ✓ exploration/idea-log.md
     ✓ .growth/timeline.md
     ✓ project.json

     【当前项目状态】
     阶段：exploration
     已有文件：`exploration/idea-log.md`
     缺失文件：search-strategy, literature-matrix, research-gap

     下一步建议：
     A. 生成检索方向（调用 search-planner）
     B. 先导入已有文献
     C. 暂停

用户：A

Skill：【准备调用 search-planner】

     【上下文准备】
     - 选题标题：技术对教育的影响
     - 关键词：智慧教育、教育技术、批判性思维
     - 研究问题（初步）：技术投入是否真正提升了学习能力？
     - 历史检索：无（首次调用）
     - 素材卡片：0篇
     - 输出版本：v1

     【正在调用 search-planner skill...】

     search-planner:
     [基于完整上下文生成检索方向]

     ✓ `planning/search-strategy-v1.md` 已创建

     【验证输出】
     ✓ 文件格式正确（YAML front matter）
     ✓ 内容完整（关键词、检索式、数据库）

     【更新项目状态】
     ✓ `project.json` 已更新
     ✓ `timeline.md` 已添加记录：
       2026-02-01T11:00:00Z | 检索方向生成 | planning | 调用 search-planner | `planning/search-strategy-v1.md`

     下一步：
     A. 根据检索计划手动检索文献
     B. 先导入已有文献（如有）
```

### 阶段 3：文献整理（调用 reference-library + reference-library）

```
用户：导入文献 topics/技术对教育的影响/
       [用户已根据 search-strategy-v1.md 检索了 15 篇文献]

Skill：【调用 reference-library】

     【上下文准备】
     - 项目类型：研究项目（自动检测）
     - 上下文文件：`exploration/research-proposal.md`, `exploration/idea-log.md`
     - 输出目录：`topics/技术对教育的影响/assets/`

     【正在调用 reference-library skill...】

     reference-library:
     [API 驱动筛选 → DeepSeek API 总结 → 深度分析]
     ✓ 生成 15 篇素材卡片
     ✓ 创建符号链接

     【验证输出】
     ✓ assets/materials/：15 篇素材（符号链接）

     【更新项目状态】
     ✓ timeline 已添加记录

Skill：【检测素材卡片】

     素材卡片数量：15 篇（满足≥3篇要求）

     下一步建议：
     A. 进行文献对话（调用 reference-library）
     B. 先查看素材卡片

用户：A

Skill：【调用 reference-library】

     【上下文准备】
     - 研究问题：技术对教育的影响
     - 素材卡片：15 篇
     - 素材卡片摘要：
       * Smith et al. (2023) - 教育技术综述
       * Johnson (2022) - 批判性思维测量
       * ...

     【正在调用 reference-library skill...】

     reference-library:
     [基于素材卡片进行文献对话]

     ✓ literature/literature-matrix.md 已创建
     ✓ literature/research-gap.md 已创建
     ✓ literature/conversation-position.md 已创建

     【验证输出】
     ✓ 五个文件全部生成
     ✓ 研究空白已识别：
       1. 缺乏高等教育语境下的实证研究
       2. "批判性思维"概念未被历史化

     【更新项目状态】
     ✓ project.json 已更新
     ✓ timeline 已添加记录
     ✓ 创建 epoch-002-planning.md（阶段完成）
```

### 阶段 4-5：选题优化与形成

```
用户：继续选题

Skill：【上下文加载（阶段感知）】

     检测阶段：planning
     重点加载：
     ✓ `exploration/idea-log.md`
     ✓ `literature/literature-matrix.md`
     ✓ `literature/research-gap.md`

     【阶段感知优化】

     当前选题处于 planning 阶段，基于文献对话优化选题。

     已有文献基础：15 篇
     发现研究空白：
     - 空白 1：缺乏高等教育语境下的实证研究
     - 空白 2："批判性思维"概念未被历史化

     你希望如何调整选题？

     A. 基于研究空白 1 调整
     B. 基于研究空白 2 调整
     C. 综合多个空白重新定位

用户：A

Skill: 【选题优化】

     [优化讨论...]

     【更新版本】
     `exploration/research-proposal.md`：v1.0 → v1.1

     【添加 changelog】
     - version: 1.1
       date: 2026-02-05
       description: 根据文献对话调整选题 - 聚焦高等教育语境

     【创建 epoch-003-exploration】（探索阶段完成）

     下一步：
     A. 形成最终研究方案
     B. 继续优化

[... 最终生成完整的研究方案 ...]
```

### 阶段 4a：验证性圆桌（议程驱动模式）

**场景**：文献对话完成后，进入阶段4a 验证性圆桌。圆桌以压力概览中的挑战为议程，逐一讨论每个文献挑战。

```
用户：继续选题

Skill：【上下文加载】

     检测阶段：阶段4a（验证性圆桌）
     加载：
     ✓ exploration/（全量）
     ✓ literature/ 6个文件

     【压力概览生成】

     从 literature/ 提取攻击向量，按致命度排序：

     | # | 挑战 | 致命度 | 来源 | 建议攻击方向 |
     |---|------|--------|------|-------------|
     | 1 | "批判性思维"概念操作化不足 | ⭐⭐⭐⭐⭐ | research-gap 空白2 | 如何测量？量表选择？ |
     | 2 | 横截面设计无法推断因果 | ⭐⭐⭐⭐ | research-gap 空白3 | 纵向设计？准实验？ |
     | 3 | 移动设备使用分类模糊 | ⭐⭐⭐ | conversation-position 对象1 | 使用类型细分？ |

     建议邀请专家：
     - 教育测量专家（对应挑战1）
     - 研究方法论专家（对应挑战2）
     - 技术社会学专家（对应挑战3）

     进入议程驱动圆桌？

     A. 确认，开始（推荐）
     B. 调整议程或专家
     C. 暂停

用户：A

Skill: 【议程驱动圆桌启动】

     参会专家：
     | 人物 | 领域 | 核心立场 | 选择理由 |
     |------|------|----------|----------|
     | 刘教授 | 教育测量学 | 核心概念必须操作化 | 对应挑战1 |
     | 张教授 | 研究方法论 | 因果推断需要更强设计 | 对应挑战2 |
     | 陈博士 | 技术社会学 | 技术使用是社会实践 | 对应挑战3+意外视角 |

     ═══════════════════════════════════
     === 议程项 1/3："批判性思维"概念操作化不足 ===
     ═══════════════════════════════════

     致命度：⭐⭐⭐⭐⭐
     来源：research-gap 空白2
     核心问题：你的研究声称研究"批判性思维"，但综述显示文献中的定义多达12种，
     你的研究将使用哪一种？如何确保测量的是你声称要研究的东西？

     【第 1 轮】专家们怎么看这个挑战？

     【刘教授】【质疑】：综述指出 Watson-Glaser 和 California Critical Thinking
     Skills Test 测量的是不同的东西。你选择哪个？为什么？
     **简言之**：工具选择 = 概念选择，这不是技术问题，是认识论问题。

     【张教授】【补充】：更根本的问题是——"批判性思维"作为一个家族相似概念，
     是否可能被单一量表捕捉？也许你的研究问题本身就是问题。
     **简言之**：也许不是操作化不足，而是问题本身需要重新表述。

     【陈博士】【陈述】：从技术社会学角度看，"批判性思维"在不同媒介环境下
     有不同的表现形式。用传统量表测量移动设备语境下的批判性思维，
     可能遗漏了最有趣的部分。
     **简言之**：语境差异比操作化问题更根本。

用户：刘教授说得对，工具选择确实是认识论选择。
我倾向于使用 California CTST，因为它更接近我研究的"论证评估"维度。
但陈博士说得也有道理，也许我需要在传统量表之外增加开放性问题。

     【主持】小结：
     - 核心分歧：精确操作化 vs 承认语境差异
     - 用户立场：选择传统量表（CTST）+ 补充开放性问题
     - 待解决：开放性问题的设计需要进一步思考

     议程项 1 结论：
     ⚠️ 部分回应 — 用户选择了量表 + 补充策略，但开放性问题设计待定

     进入下一个议程项？
     A. 继续（推荐）→ 议程项 2
     B. 再深入一轮这个挑战
     C. 跳过剩余议程，进入开放讨论

用户：A

     ═══════════════════════════════════
     === 议程项 2/3：横截面设计无法推断因果 ===
     ═══════════════════════════════════

     致命度：⭐⭐⭐⭐
     来源：research-gap 空白3
     核心问题：你的研究问题涉及"影响"，但横截面问卷只能发现相关，不能推断因果。

     [... 专家讨论 ...]

     议程项 2 结论：✅ 已回应 — 用户接受将 RQ 从"影响"调整为"关联"

     ═══════════════════════════════════
     === 议程项 3/3：移动设备使用分类模糊 ===
     ═══════════════════════════════════

     致命度：⭐⭐⭐
     来源：conversation-position 对象1
     核心问题：综述显示"移动设备使用"本身缺乏统一分类，学习vs娱乐的边界模糊。

     [... 专家讨论 ...]

     议程项 3 结论：✅ 已回应 — 将采用 APP 使用日志分类替代自报告

     ═══════════════════════════════════
     === 开放轮 ===
     ═══════════════════════════════════

     有没有跨议程的洞见或补充？

用户：议程1和议程3其实有关——如果用APP日志分类，
开放性问题的设计可以直接围绕"不同类型APP使用时的思维过程"展开。

     【主持】好发现！这形成了一个方法论上的自洽链：
     量化部分（CTST + APP日志）与质性部分（开放性问题）形成三角验证。

     ═══════════════════════════════════

     ## 议程覆盖检查

     | # | 挑战 | 致命度 | 讨论状态 | 结论 |
     |---|------|--------|---------|------|
     | 1 | "批判性思维"操作化不足 | ⭐5 | ✅ 深入讨论 | ⚠️ 部分回应 |
     | 2 | 横截面无法推断因果 | ⭐4 | ✅ 深入讨论 | ✅ 已回应 |
     | 3 | 使用分类模糊 | ⭐3 | ✅ 深入讨论 | ✅ 已回应 |

     未覆盖的挑战将标记为优化方案的待处理项。
     跨议程发现：挑战1+3形成方法论自洽链。

     ✓ exploration/roundtable-stage4.md 已创建
     → 自动触发阶段4b：攻核验证
```

---

## 示例 2：增量优化（已有选题）

**场景**：用户之前已完成选题探索，现在想基于新想法优化选题。

```
用户：优化选题 移动设备与论证评估

Skill：【上下文加载 - 增量模式】

     检测项目状态：已有选题
     当前阶段：execution
     已有文件：
     ✓ `exploration/research-proposal.md` (v2.0)
     ✓ `literature/literature-matrix.md`
     ✓ `design/research-plan.md`
     ✓ `execution/iteration-history.md`

     【读取现有研究方案】
     标题：移动设备使用对论证评估能力的影响
     研究问题：RQ1: 移动设备使用频率与论证评估能力是否呈负相关？
                RQ2: 注意力分散是否在其中起中介作用？

     【增量优化模式】
     检测到已有选题，进入优化模式。

     你希望如何继续？

     A. 优化当前选题（基于新想法调整）
     B. 查看当前选题详情
     C. 开始新的研究方向

用户：A。我有了新想法：可能不是所有移动设备都有负面影响，可能取决于使用类型

Skill: 【基于新想法的优化】

     【上下文感知分析】
     当前研究假设：H1: 移动设备使用频率与论证评估能力呈负相关

     新想法维度：使用类型（学习相关 vs 娱乐相关）

     【阶段感知优化】
     当前选题处于 execution 阶段，基于初步结果调整选题。

     发现摘要（从 iteration-history.md）：
     - 发现 1：使用时长与论证评估呈正相关（与假设相反）
     - 发现 2：学习类应用与娱乐类应用效果不同

     与原假设的差异：
     - 简单的负相关假设不支持
     - 需要考虑使用类型作为调节变量

     你希望如何调整？

     A. 修订研究问题以匹配发现
     B. 调整假设以解释发现
     C. 考虑研究转向（pivot）

用户：A

Skill: 【创建 mutation 记录】

     mutation-001.md：修订研究问题

     【更新版本】
     `exploration/research-proposal.md`：v2.0 → v3.0（大版本递增）

     【更新 lineage】
     - epoch-001
     - epoch-002
     - current

     【添加 timeline 记录】
```

---

## 示例 3：阶段感知优化

**场景**：选题处于不同阶段时的优化差异。

### 场景 A：选题处于 exploration 阶段

```
Skill: 【阶段检测】exploration

     【优化重点】选题聚焦、问题提炼

     当前选题：技术对教育的影响

     你希望：
     A. 缩小选题范围（聚焦具体语境/概念/机制）
     B. 明确研究问题（从宽泛到具体）
     C. 选择研究类型（实证/阐释/批判）
```

### 场景 B：选题处于 planning 阶段

```
Skill: 【阶段检测】planning

     【优化重点】基于文献对话优化选题

     已有文献基础：15 篇
     发现研究空白：
     - [空白 1] 缺乏高等教育语境下的实证研究
     - [空白 2] "批判性思维"概念未被历史化

     你希望如何调整选题？

     A. 基于研究空白 1 调整
     B. 基于研究空白 2 调整
     C. 综合多个空白重新定位
     D. 保持当前方向，但在讨论中回应空白
```

### 场景 C：选题处于 execution 阶段

```
Skill: 【阶段检测】execution

     【优化重点】基于初步结果调整选题

     初步结果已获得，可能需要调整选题。

     发现摘要：
     - 发现 1：使用时长与论证评估呈正相关（意外）
     - 发现 2：娱乐类应用使用频率更高，但学习类应用与论证评估正相关

     与原假设的差异：
     - 原假设：负相关
     - 实际：使用类型起调节作用

     你希望如何调整？

     A. 修订研究问题：移动设备使用类型对论证评估的差异化影响
     B. 调整假设：考虑使用类型的中介/调节作用
     C. 保持原问题，调整解释框架
     D. 考虑研究转向（pivot）
```

---

## 示例 4：完整的历史维护

**场景**：展示 `.growth/` 文件夹如何记录项目演化。

### timeline.md 的累积记录

```markdown
# Timeline: 项目时间线

| 时间戳 | 事件 | 阶段 | 详细说明 | 关联文件 |
|--------|------|------|----------|----------|
| 2026-02-01T10:00:00Z | 选题创建 | exploration | 从模糊idea出发 | `exploration/idea-log.md` |
| 2026-02-01T11:00:00Z | 检索方向生成 | planning | 调用 search-planner | `planning/search-strategy-v1.md` |
| 2026-02-03T14:00:00Z | 素材库导入 | planning | 导入 15 篇素材 | `assets/materials/` |
| 2026-02-05T10:00:00Z | 文献对话完成 | literature | 发现研究空白 | `literature/research-gap.md` |
| 2026-02-08T09:00:00Z | 研究问题调整 | exploration | 选题优化 | `exploration/research-proposal.md` (v1.1) |
| 2026-02-15T10:00:00Z | 研究设计完成 | design | 基于文献优化方案 | `design/research-plan.md` |
| 2026-03-01T10:00:00Z | 迭代转向 | execution | 基于数据调整 | `execution/iteration-history.md` |
| 2026-03-15T16:00:00Z | 研究问题修订 | execution | 修订研究问题 | `exploration/research-proposal.md` (v3.0) |
| 2026-04-01T10:30:00Z | 论证生成 | output | 整合研究成果 | `output/arguments.yaml` |
```

### epochs/ 的阶段划分

```
.growth/epochs/
├── epoch-001-exploration.md
│   └── 2026-02-01 ~ 2026-02-08 | 从idea到研究方案（v1.0 → v1.1）
├── epoch-002-planning.md
│   └── 2026-02-01 ~ 2026-02-05 | 文献检索与对话
├── epoch-003-design.md
│   └── 2026-02-08 ~ 2026-02-15 | 研究设计与初次执行
└── epoch-004-execution.md
    └── 2026-02-15 ~ 2026-03-15 | 研究迭代与转向
```

### mutations/ 的变更记录

```
.growth/mutations/
├── mutation-001.md
│   └── 2026-03-15 | 研究问题调整 | 从"使用频率的影响"到"使用类型的差异化影响"
└── mutation-002.md
    └── 2026-03-20 | 研究设计调整 | 增加使用类型的调节变量
```

---

## 交互模式总结

### 协作式对话特点

1. **始终提供选项** - A/B/C 模式
2. **AI 自我批判** - 给建议时说明局限
3. **鼓励迭代** - 随时可以回退调整
4. **跳跃式工作** - 不强制线性流程
5. **上下文感知** - 自动加载相关文件
6. **阶段感知** - 根据所处阶段调整策略
7. **历史意识** - 通过 `.growth/` 了解演化

### 典型交互模式

| 场景 | 推荐模式 | 理由 |
|------|----------|------|
| 从零开始 | A（AI建议） | 快速头脑风暴 |
| 有素材库 | B（AI分析） | 基于具体材料 |
| 已有明确想法 | C（用户主导） | 用户提供，AI批判 |
| 优化选题（exploration） | A 或 B | 选题聚焦 |
| 优化选题（planning） | B | 基于文献空白 |
| 优化选题（execution） | C | 基于初步结果 |
| 生成检索方向 | A 或 B | 视素材库情况 |
| 文献对话 | B（必须） | 需要素材卡片 |

---

## 示例 5：旧版选题迁移

**场景**：旧版 topic-explorer 选题（如"人机物共进化传播史"）需要迁移到新流程。旧版缺少圆桌、攻核、库投影等新环节。

```
用户：迁移选题 @topics/人机物共进化传播史

Skill：【迁移检测】

     检测到旧版 project.json 格式：
     - 无 `phases` 字段
     - 使用旧 schema（phase: 5, fullAssessment, coreInsight 等）

     【迁移模式】

     将在已有信息基础上按新标准重新走一遍流程。

     已有阶段产出（将复用）：
     ✓ 阶段1 idea-log（需格式升级）
     ✓ 阶段2 search-strategy（v1, v2）
     ✓ 阶段3 literature 五文件
     ✓ 素材库 + organized 聚类结果
     ✓ 文章草稿（article/）

     缺失的新环节（将运行）：
     △ 阶段1+ 探索性圆桌
     △ 阶段1++ 全局库投影
     △ 阶段4a 验证性圆桌
     △ 阶段4b 攻核验证
     △ 阶段4c optimization-notes
     △ 阶段5 research-proposal

     将逐阶段处理，每阶段让你确认后继续。
     是否开始迁移？

用户：开始
```

### 阶段1：idea-log 格式升级

```
Skill：【阶段1：Idea 协作探索 - 格式升级】

     检查 exploration/idea-log.md：
     ✓ 有核心内容（研究问题、三元定义、理论框架）
     ✗ 缺 YAML frontmatter
     ✗ 缺"最终决定"段落
     ✗ 缺 <!-- APPEND_BELOW --> 标记

     将增量补充缺失元素（不删除任何现有内容）：
     - 补 frontmatter（从 project.json 提取 createdAt, discipline 等）
     - 补"最终决定"：已有明确方向 → 标为"找到方向"
     - 补 APPEND 标记

     是否确认升级？

用户：确认

Skill: ✓ exploration/idea-log.md 已升级
     ✓ YAML frontmatter 已添加
     ✓ "最终决定"段落已插入
     ✓ APPEND 标记已添加

     → 阶段1完成。进入阶段1+。
```

### 阶段1+：探索性圆桌

```
Skill：【阶段1+：探索性圆桌】

     exploration/roundtable-stage1.md 不存在。

     检测到 idea-log 中有 deepening-results 记录，可以选择：
     A. 从已有内容总结为 roundtable 格式（快，但缺交锋张力）
     B. 真正运行圆桌（慢，但暴露更深盲点）

用户：B，运行圆桌

Skill: 【正在运行探索性圆桌...】
     source=scholar
     输入：idea-log 核心内容（三元定义、理论框架、研究问题）

     [... 圆桌交互过程 ...]

     ✓ exploration/roundtable-stage1.md 已创建
     → 阶段1+完成。进入阶段1++。
```

### 阶段1++：全局库投影

```
Skill：【阶段1++：全局库投影】

     topic-fingerprint.yaml 和 library-prior.yaml 不存在。
     必须生成。

     从 idea-log 提取核心概念：
     - 核心概念：可重复的历史辩证结构、技术个体、共同个体化
     - 研究对象：人机物三元关系
     - 理论框架：斯蒂格勒 + 西蒙栋 + 基特勒学派

     生成 topic-fingerprint.yaml → 展示给你确认
     运行 build_library_prior → 展示匹配结果
     你确认导入清单 → 运行 import_from_organized

用户：确认

Skill: ✓ planning/topic-fingerprint.yaml 已创建
     ✓ planning/library-prior.yaml 已创建
     ✓ 匹配 organized/ 中 23 篇相关论文，导入 15 篇
     → 阶段1++完成。
```

### 阶段2-3：跳过确认

```
Skill：【阶段2-3：检索方向 + 文献对话】

     阶段2：
     ✓ planning/search-strategy-v1.md 存在
     ✓ planning/search-strategy-v2.md 存在
     → 直接复用，无需转化

     阶段3：
     ✓ literature/literature-matrix.md 存在
     ✓ literature/research-gap.md 存在
     ✓ literature/conversation-position.md 存在
     → 直接复用

     圆桌是否暴露了需要补充检索的新盲点？
     A. 无新盲点，继续
     B. 有新盲点，补充检索

用户：A

Skill: → 阶段2-3完成。进入阶段4a。
```

### 阶段4a-4b：验证性圆桌 + 攻核

```
Skill：【阶段4a：验证性圆桌】

     roundtable-stage4.md 不存在。这是旧选题从未经历的新环节。
     将真正运行。

     source=author
     从 literature-matrix 选择对立立场作者：
     - 作者A（技术决定论立场）vs 你的"共同个体化"框架
     - 作者B（人类中心主义）vs 你的"三元对称"框架

     [... 圆桌压力测试交互过程 ...]

     ✓ exploration/roundtable-stage4.md 已创建

     → 自动触发阶段4b：攻核验证

     [... 攻核过程 ...]

     攻核结果：B-变形
     → 核心前提需要重新表述，但不致命
     → 进入阶段4c
```

### 阶段4c：选题优化

```
Skill：【阶段4c：选题优化】

     exploration/optimization-notes.md 不存在。

     检测到已有 deepening-results-v1.md：
     → 将其内容映射到 optimization-notes 模板格式
     → 叠加 4a/4b 圆桌+攻核结果

     正在合成 optimization-notes.md...

     ✓ exploration/optimization-notes.md 已创建
       （迁移生成：内容来自 deepening-results-v1.md + roundtable-stage4 + 攻核结果）

     基于攻核变形结果，建议调整：[具体调整建议]

     你是否同意这个调整方向？
     A. 同意，按此调整
     B. 部分同意，我补充修改
     C. 不同意，重新讨论

用户：A

Skill: ✓ optimization-notes.md 已更新（含最终决策）
     → 阶段4完成。进入阶段5。
```

### 阶段5：方案形成 + project.json 更新

```
Skill：【阶段5：方案形成】

     exploration/research-proposal.md 不存在。

     检测到已有文章草稿（article/draft-structure.md）：
     → 从文章结构反向提取研究方案，填入模板格式

     正在合成 research-proposal.md...

     ✓ exploration/research-proposal.md 已创建
       （迁移生成：内容来自 article/draft-structure + idea-log + literature 对话文件）

     → 阶段5完成。

═══════════════════════════════════

【迁移完成】

所有阶段已处理完毕。正在更新 project.json...

旧字段映射：
  topic/id → name: "human-machine-matter-coevolution-communication-history"
  createdAt → created_at: "2026-02-01T00:00:00Z"
  fullAssessment → assessment: {problem_quality: 85, originality: 90, ...}
  coreInsight → core_concept: "可重复的历史辩证结构..."

文件系统推断 phases：
  idea_capture: true
  exploratory_roundtable: true
  library_projection: true
  literature_search: true
  literature_dialogue: true
  roundtable_verification: true
  optimization: true
  proposal_formation: true

新字段：
  migrated_from: "legacy"
  migrated_at: "2026-04-15T..."

✓ project.json 已更新为新格式
✓ 迁移完成，选题已就绪
```

---

更多交互模式说明，见 [05-interaction-patterns.md](05-interaction-patterns.md)
