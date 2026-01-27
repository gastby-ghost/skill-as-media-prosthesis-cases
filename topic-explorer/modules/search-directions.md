# 阶段 2：检索方向生成

## 阶段目标

生成多维度、系统化的检索方向，确保不遗漏重要文献。

**输入**：`idea-log.md`、素材库（如有）
**输出**：`search-plan.md` - 结构化的检索计划

---

## 核心理念

**好的文献检索不是试错，而是系统的战略规划。**

本阶段从三个维度生成检索方向：
1. **理论维度**：相关理论框架、核心概念
2. **方法维度**：类似研究使用的方法
3. **实证维度**：相关案例、数据源、具体现象

---

## 执行流程

### 步骤 1：检查前置状态

读取 `idea-log.md`，验证：
- 关键词是否完整
- 研究方向是否明确
- 是否有素材库可用

---

### 步骤 2：生成检索方向

#### 场景 A：有素材库

基于素材库自动分析。

**AI 行为**：
1. 读取素材库索引（`material_index.json` 或类似）
2. 提取高频关键词、主题聚类
3. 识别文献引用网络（如有）
4. 基于缺失部分生成补充检索方向

**对话引导**：
```
【素材库分析结果】

已有文献覆盖：
✓ 主题 X（12 篇）
✓ 主题 Y（8 篇）
✓ 方法 Z（5 篇）

潜在空白：
⚠️ 理论视角：缺少 [理论 A] 的讨论
⚠️ 方法：缺少 [方法 B] 的应用
⚠️ 案例：缺少 [案例 C] 的研究

你希望：

A. 让我基于空白自动生成补充检索方向
B. 展示详细分析，你自己选择检索方向
C. 你有特定的检索策略，直接告诉我
```

#### 场景 B：无素材库

基于 idea keywords 和主题特征手动建议。

**AI 行为**：
1. 为每个关键词生成中英文检索词
2. 组合关键词形成检索式
3. 建议数据库和检索策略

**对话引导**：
```
基于你的研究主题 [主题名称]，我生成了三个维度的检索方向：

【维度 1：理论检索】
核心概念：
- 概念 1 (中文 + 英文)
- 概念 2 (中文 + 英文)

检索式（Google Scholar 示例）：
("concept 1" OR "concept 1 中文") AND ("concept 2" OR "concept 2 中文")

推荐数据库：
- Google Scholar（综合）
- [领域特定数据库]

【维度 2：方法检索】
类似研究可能使用的方法：
- 方法 A → 检索词：[...]
- 方法 B → 检索词：[...]

【维度 3：实证检索】
相关案例/现象：
- 案例 A → 检索词：[...]
- 案例 B → 检索词：[...]

你希望：

A. 使用这些检索式，我帮你整理成检索计划
B. 调整某些检索词或数据库
C. 你有自己的检索策略
```

---

### 步骤 3：制定检索策略

#### 数据库选择策略

**综合数据库**（必检）：
- Google Scholar
- Web of Science
- CNKI（中文）

**领域数据库**（根据研究方向）：
- 教育学：ERIC, JSTOR Education
- 社会学：Sociological Abstracts
- 传播学：Communication Source
- 历史：JSTOR, Project MUSE
- 哲学：PhilPapers, JSTOR

**灰色文献**：
- ProQuest Dissertations（学位论文）
- Google（政策文件、报告）
- ResearchGate, Academia.edu

#### 检索式构建原则

**布尔逻辑**：
- AND：缩小范围（不同概念组合）
- OR：扩大范围（同义词、变体）
- NOT：排除无关文献（谨慎使用）

**示例**：
```
主题：教育技术对批判性思维的影响

检索式（Google Scholar）：
("educational technology" OR "digital learning" OR "edtech")
AND
("critical thinking" OR "higher-order thinking" OR "reasoning")
AND
("impact" OR "effect" OR "outcome")

检索式（CNKI）：
教育技术 AND 批判性思维 AND (影响 OR 效果)
```

#### 检索策略

**漏斗式检索**（从宽到窄）：
1. **宽泛检索**：单个核心概念
   - 目的：了解领域全貌
2. **组合检索**：两个概念 AND
   - 目的：定位核心文献
3. **精准检索**：添加限制（年份、方法）
   - 目的：找到高质量相关研究

**滚雪球式检索**（从已知文献出发）：
1. 找到 1-2 篇高度相关的核心文献
2. 检索引用它们的文献（forward search）
3. 检索它们引用的文献（backward search）
4. 重复，直到饱和

---

### 步骤 4：记录到 search-plan.md

从模板创建 `search-plan.md`。

**模板结构**：
```markdown
---
created_at: 2026-01-27T11:00:00Z
version: 1.0
stage: search_directions
status: completed
---

# 检索方向与策略

## 检索关键词

### 核心概念
1. [概念 1]
   - 中文：[...]
   - 英文：[...] / [...] / [...]
   - 同义词：[...]

2. [概念 2]
   - ...

### 关键词组合
- 组合 A：[概念 1] AND [概念 2]
- 组合 B：[概念 1] AND [概念 3]

## 检索式

### Google Scholar
```
([检索式])
```

### CNKI
```
([检索式])
```

### [领域数据库]
```
([检索式])
```

## 数据库列表

### 必检数据库
- [ ] Google Scholar
- [ ] Web of Science
- [ ] CNKI

### 领域数据库
- [ ] [...]
- [ ] [...]

### 灰色文献
- [ ] ProQuest Dissertations
- [ ] Google（政策文件）

## 检索策略

### 阶段 1：宽泛检索
- 目标：了解领域全貌
- 数据库：[...]
- 预期文献数：50-100

### 阶段 2：精准检索
- 目标：定位核心文献
- 数据库：[...]
- 检索式：[...]

### 阶段 3：滚雪球检索
- 起始文献：[...]
- Forward search: [工具]
- Backward search: [工具]

## 素材库集成

已导入文献：[数量] 篇
覆盖主题：
- ✓ [主题 1]（[数量] 篇）
- ✓ [主题 2]（[数量] 篇）

待补充检索：
- [ ] [空白 1]
- [ ] [空白 2]

## 下一步
- [ ] 执行检索
- [ ] 导入文献到 literature-matrix.md
- [ ] 进入阶段 3（文献整理）
```

---

## 协作式交互示例

### 示例 1：无素材库，手动生成

```
用户：继续选题

Skill:【阶段 2：检索方向生成】

     读取 idea-log.md...
     ✓ 研究方向：实证+阐释混合
     ✓ 关键词：智慧教育、批判性思维、技术依赖

     基于你的研究主题，我生成了三个维度的检索方向：

     【维度 1：理论检索】
     核心概念与检索词：

     1. 技术与教育
        - 中文：智慧教育、教育技术、数字化学习
        - 英文：educational technology, digital learning, smart education, edtech

     2. 批判性思维
        - 中文：批判性思维、高阶思维、深度思考
        - 英文：critical thinking, higher-order thinking, reasoning, deep learning

     3. 关系/效果
        - 中文：影响、效果、作用、关系
        - 英文：impact, effect, outcome, relationship

     Google Scholar 检索式：
     ("educational technology" OR "digital learning" OR "smart education" OR "edtech")
     AND
     ("critical thinking" OR "higher-order thinking" OR "reasoning" OR "deep learning")
     AND
     ("impact" OR "effect" OR "outcome" OR "relationship")

     【维度 2：方法检索】

     你的研究是实证+阐释混合，需要检索相关方法：

     方法 A：问卷调查（实证部分）
     检索词："questionnaire" OR "survey" AND "critical thinking" AND "technology"

     方法 B：深度访谈（阐释部分）
     检索词："interview" OR "qualitative" AND "educational technology"

     方法 C：话语分析（阐释部分）
     检索词："discourse analysis" AND "educational technology"

     【维度 3：实证检索】

     相关案例和现象：

     案例 A：iPad/平板电脑在教育中的使用
     检索词："iPad" OR "tablet" AND "education" AND ("learning outcome" OR "achievement")

     案例 B：在线学习平台
     检索词："online learning platform" AND "critical thinking"

     推荐数据库：
     【综合数据库】（必检）
     - Google Scholar（综合）
     - Web of Science（SSCI）
     - CNKI（中文文献）

     【领域数据库】
     - ERIC（教育学）
     - PsycINFO（心理学，批判性思维相关）
     - JSTOR（跨学科）

     【灰色文献】
     - ProQuest Dissertations（学位论文）
     - Google（政策报告）

     你希望：

     A. 使用这些检索词和数据库，我帮你整理成完整的检索计划
     B. 调整某些检索词或数据库
     C. 你有自己的检索策略，直接告诉我

用户：A

Skill: 好的，让我整理成检索计划...

     [创建 search-plan.md]

     【检索计划已创建】

     策略建议：

     第 1 步：宽泛检索（了解全貌）
     - 使用 Google Scholar，检索式如上
     - 预期：50-100 篇相关文献
     - 目标：找到 5-10 篇核心文献

     第 2 步：精准检索（核心文献）
     - 限定年份：2015-2025
     - 限定类型：期刊论文、学位论文
     - 添加方法词：根据你的研究方法

     第 3 步：滚雪球检索（扩展文献网络）
     - 从核心文献的参考文献中找
     - 检索引用了核心文献的新研究

     你希望如何进行？

     A. 我现在就执行检索（需要你提供检索到的文献）
     B. 先创建文献矩阵模板，然后你手动导入
     C. 讨论一下检索策略的调整

用户：B

Skill: 好的，让我创建文献矩阵模板...

     [进入阶段 3：文献整理]
```

---

### 示例 2：有素材库，基于空白生成

```
用户：继续选题

Skill:【阶段 2：检索方向生成】

     读取 idea-log.md...
     检测素材库：/home/shan/material/tech_edu/

     【素材库分析】

     已有文献：15 篇
     时期覆盖：2018-2025

     主题覆盖分析：
     ✓ 主题 1：技术政策与话语（5 篇）- 覆盖较好
     ✓ 主题 2：技术效能评估（6 篇）- 覆盖较好
     ⚠️ 主题 3：教师视角（4 篇）- 覆盖较弱

     理论视角分析：
     ✓ 技术接受模型（TAM）- 3 篇
     ✓ 建构主义 - 2 篇
     ⚠️ 批判理论（critical theory）- 仅 1 篇
     ⚠️ 技术哲学（Postman 等）- 缺失

     方法分析：
     ✓ 量化研究（问卷、实验）- 8 篇
     ✓ 质性研究（访谈、观察）- 4 篇
     ⚠️ 混合方法 - 仅 1 篇
     ⚠️ 话语分析 - 缺失

     【文献网络分析】
     （如有引用数据）

     高频被引文献（核心文献）：
     1. [文献 A] - 被引用 5 次
     2. [文献 B] - 被引用 3 次

     【空白识别】

     空白 1：批判理论视角缺失
     → 需要检索：critical theory, Frankfurt School, technology critique

     空白 2：技术哲学文献缺失
     → 需要检索：Neil Postman, technology philosophy, media ecology

     空白 3：混合方法研究较少
     → 需要检索："mixed methods" AND "educational technology"

     空白 4：话语分析方法缺失
     → 需要检索："discourse analysis" AND "educational policy"

     你希望：

     A. 基于这些空白自动生成补充检索计划
     B. 展示更详细的分析，你自己选择
     C. 你有特定的补充方向

用户：A

Skill: 好的，让我基于空白生成补充检索计划...

     【补充检索计划】

     空白 1：批判理论
     Google Scholar:
     ("critical theory" OR "Frankfurt School" OR "Marcuse" OR "Adorno")
     AND
     ("educational technology" OR "digital learning")

     JSTOR (人文社科):
     same as above

     空白 2：技术哲学
     Google Scholar:
     ("Neil Postman" OR "technology philosophy" OR "media ecology" OR "technological determinism")
     AND
     ("education" OR "learning")

     空白 3：混合方法
     Google Scholar:
     ("mixed methods" OR "triangulation")
     AND
     ("educational technology" AND "critical thinking")

     空白 4：话语分析
     Google Scholar:
     ("discourse analysis" OR "critical discourse analysis")
     AND
     ("educational technology policy" OR "smart education discourse")

     [创建 search-plan.md，包含已有文献分析和补充检索计划]

     你希望：

     A. 执行补充检索
     B. 先进入阶段 3，整理已有文献
     C. 调整检索方向

用户：B

Skill: 好的，进入阶段 3...

     [创建 literature-matrix.md，预填充已有文献]
```

---

## 阶段 2 复查清单

**完成标准**：
- [ ] `search-plan.md` 已创建
- [ ] 关键词（中英文）已列出
- [ ] 检索式已构建（至少 2 个数据库）
- [ ] 数据库列表已确定
- [ ] 检索策略已明确

**质量检查**：
- [ ] 检索词是否覆盖核心概念？
- [ ] 检索式语法是否正确？
- [ ] 数据库选择是否适合研究方向？
- [ ] 是否考虑了素材库的覆盖情况？
- [ ] 是否有明确的下一步计划？

---

## 注意事项

### 检索式优化
- **宽窄平衡**：太宽会返回太多无关文献，太窄会遗漏重要文献
- **同义词**：考虑同一概念的不同表述（especially 中英文）
- **年份限制**：一般建议近 5-10 年，经典理论除外

### 数据库选择
- **必检数据库**：Google Scholar, Web of Science
- **领域数据库**：根据研究方向选择
- **语言**：考虑是否需要非英语文献

### 素材库集成
- 先分析已有文献的覆盖情况
- 基于空白生成补充检索方向
- 避免重复检索已有内容
