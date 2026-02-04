# 阶段2-4: 查找并分析（执行检索 + 智能分析 + 生成清单）

## ⚠️ 重要：必须使用 subagent 执行

**本阶段（阶段2-4）必须使用 bash subagent 执行**，原因如下：

| 维度 | 主任务（Claude） | subagent |
|------|-----------------|----------|
| **上下文维护** | ❌ 需要维护长对话历史 | ✅ 独立上下文执行完整流程 |
| **文档读取** | ❌ 不适合读取大量工具文档 | ✅ 自主读取检索策略和工具文档 |
| **流程隔离** | ❌ 检索执行占用主上下文 | ✅ 完全隔离，不影响主任务 |
| **自主调整** | ❌ 需要频繁提示下一步操作 | ✅ 自主执行检索→分析→生成清单 |

**正确用法**：
```python
# ✅ 使用 Task tool 调用 subagent
Task(
    subagent_type="Bash",
    prompt=f"""
执行查找并分析任务（阶段2-4）：

**当前状态**：
- 选题名称：{topic_name}
- 迭代轮次：{iteration}
- 检索策略：planning/search-strategy-v{iteration}.md

**任务目标**：
1. 自主读取检索策略文档
2. 执行检索（CNKI + Semantic Scholar）
3. 智能分析（DeepSeek API，自动删除P2/P3）
4. 生成必读书籍清单
5. 生成检索总结
"""
)
```

**错误用法**：
```python
# ❌ 不要在主任务中直接调用检索工具
cnki_search_tool.search(...)

# ❌ 不要在主任务中逐步执行每个阶段
# 这样会占用主上下文，无法维护长对话历史
```

---

## 工作流程概览

本阶段包含三个连续步骤，形成**管道式数据流**：

```
检索结果 → 分析并过滤 → 结构化摘要 → 必读书目清单 + 检索总结
```

**核心设计原则**：
- ✅ 每个阶段读取上一阶段的**摘要文件**，而非重复处理原始数据
- ✅ 所有文件直接放在 `temp/iter-N/` 目录，不创建子目录
- ✅ 分析结果直接覆盖原始文件，简洁高效
- ✅ 摘要文件包含完整信息（含摘要），支持独立使用
- ✅ 生成两个输出：**书籍清单** + **检索总结**，为后续决策提供依据

---

## 目录结构设计

```
topics/<选题名称>/planning/temp/iter-1/
├── search_tasks.json              # 检索任务配置
├── execution_summary.json         # 阶段2执行摘要
├── cnki_01.yaml                   # 检索结果（阶段2生成）
├── cnki_02.yaml                   # 分析后添加 grade/reason（阶段3更新）
├── s2_01.yaml                     # 只保留 P0/P1（阶段3过滤）
└── analysis_summary.json          # 阶段3分析摘要（阶段4读取此文件）⭐

topics/<选题名称>/planning/
├── books-reading-list-v1.md       # 必读书籍清单（阶段4输出）
└── search-summary-v1.md           # 检索信息总结（阶段4输出）
```

**数据流**：
- 阶段2 → 生成检索结果 YAML 文件
- 阶段3 → 读取 YAML，添加评估结果，删除 P2/P3，生成 `analysis_summary.json`
- 阶段4 → 读取 `analysis_summary.json`，输出：
  - `books-reading-list-vN.md`（必读书籍清单）
  - `search-summary-vN.md`（检索信息总结，为优化决策提供上下文）

---

## 阶段2: 执行检索（批量自动执行）

### 工作流程

```
┌─────────────────────────────────────────────────────────────────┐
│ 阶段2: 执行检索                                                   │
│ ├─ 创建新的 iter-{N}/ 子目录                                      │
│ ├─ 生成检索任务配置 JSON 文件                                     │
│ ├─ 调用批量检索执行器                                             │
│ │  └─ 执行所有检索任务并输出结果                                  │
│ └─ 输出检索结果 YAML 文件                                         │
└─────────────────────────────────────────────────────────────────┘
```

### 步骤1：创建新的迭代目录

```bash
# Claude 确定当前迭代轮次
# 如果是第1轮：iteration=1
# 如果是第2轮：iteration=2（基于 temp/ 中已有的 iter-* 目录数量 + 1）

# 创建新的迭代目录
mkdir -p topics/<选题名称>/planning/temp/iter-${iteration}
```

### 步骤2：生成检索任务配置 JSON

**⚠️ 检索策略设计原则**：

1. **避免过度限定**：检索式最多使用 **2 个关键词同时出现**，避免组合过多导致漏检
   - ✅ 正确：`SU='技术哲学'*'媒介'`（两个关键词）
   - ❌ 错误：`SU='技术哲学'*'媒介'*'物质性'`（三个关键词，过于严格）

2. **优先使用字段限制**：
   - `SU=` 主题检索（推荐，覆盖面广）⭐
   - `KY=` 关键词检索（补充使用）
   - `TI=` 篇名检索（精确度高，但覆盖面窄）

3. **拆分复杂检索**：如果需要多个概念组合，拆分为多个检索任务
   - 不要：`SU='媒介物质性'*('中国'+'本土化'+'语境')`（三个词OR组合）
   - 要：
     ```json
     {"source": "cnki", "query": "SU='媒介物质性'*'中国'", "max_results": 20},
     {"source": "cnki", "query": "SU='媒介物质性'*'本土化'", "max_results": 20}
     ```

4. **CNKI 检索式语法**：
   - `*` = AND（逻辑与，两个词同时出现）
   - `+` = OR（逻辑或，任一词出现）
   - `'关键词'` = 精确匹配

5. **Semantic Scholar 检索式语法**：
   - ⚠️ **同样避免过度限定**：最多 2 个关键词 AND 组合
   - 使用自然语言或布尔逻辑
   - `"materiality of media"` = 短语精确匹配
   - `AND` = 逻辑与
   - `OR` = 逻辑或

   **示例**：
   - ✅ 正确：`"materiality of media" AND "digital"`（2个概念）
   - ❌ 错误：`"materiality of media" AND ("digital" OR "algorithm" OR "platform")`（3+个概念，过于严格）

Claude 根据检索策略生成 JSON 配置文件：

```json
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "tasks": [
    {
      "source": "cnki",
      "query": "SU='媒介物质性'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "cnki",
      "query": "SU='媒介环境学'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "cnki",
      "query": "SU='技术哲学'*'媒介'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "semanticscholar",
      "query": "media materiality",
      "max_results": 30,
      "delay": 2
    }
  ]
}
```

**配置保存位置**：
```bash
topics/<选题名称>/planning/temp/iter-${iteration}/search_tasks.json
```

### 步骤3：调用批量检索执行器

```bash
cd .claude/skills/search-planner/scripts
uv run batch_search_executor.py \
  -c topics/<选题名称>/planning/temp/iter-${iteration}/search_tasks.json \
  -o topics/<选题名称>/planning/temp/iter-${iteration}/
```

**执行器特点**：
1. ✅ **混合并行策略**：CNKI 和 Semantic Scholar 并行，内部串行
2. ✅ **自动添加延迟**：避免触发反爬/API 限流
3. ✅ **实时输出进度**
4. ✅ **自动生成摘要**：`execution_summary.json`
5. ✅ **错误隔离**：某个任务失败不影响后续任务

### 步骤4：查看执行摘要

```bash
cat topics/<选题名称>/planning/temp/iter-${iteration}/execution_summary.json
```

**摘要示例**：

```json
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "execution_time": {
    "start": "2026-02-04T10:30:00",
    "total_seconds": 185.5,
    "formatted": "3.09分钟"
  },
  "articles": {
    "total": 148,
    "cnki": 58,
    "semanticscholar": 90
  },
  "results": [
    {
      "source": "cnki",
      "query": "SU='媒介物质性'",
      "status": "success",
      "article_count": 20,
      "output_file": "topics/选题/planning/temp/iter-1/cnki_01.yaml"
    }
  ]
}
```

---

## 阶段3: 智能分析（DeepSeek API 并发分析）

### 工作流程

```
┌─────────────────────────────────────────────┐
│ 阶段3: 智能分析                              │
│ ├─ 读取 temp/iter-N/*.yaml 所有论文          │
│ ├─ 读取项目上下文（research-proposal.md）     │
│ ├─ 20并发调用 DeepSeek API 评估论文          │
│ ├─ 过滤 P2/P3，保留 P0/P1                    │
│ ├─ In-place 更新 YAML（添加 grade/reason）    │
│ └─ 生成 analysis_summary.json（关键！）       │
└─────────────────────────────────────────────┘
```

### 步骤1：调用分析脚本

```bash
cd topics/<选题名称>

# 使用 DeepSeek API 分析当前迭代的论文
uv run ../../.claude/skills/search-planner/scripts/paper_analysis_deepseek.py \
    --temp-dir planning/temp/iter-${iteration} \
    --project-dir . \
    --concurrency 20
```

**参数说明**：
- `--temp-dir`：检索结果目录（直接读取并更新 YAML 文件）
- `--project-dir`：项目目录（用于读取研究背景）
- `--concurrency`：并发数（默认 20）

**脚本会自动**：
1. 读取 `temp/iter-N/*.yaml` 中的所有论文
2. 调用 DeepSeek API 分析
3. **In-place 更新 YAML**：添加 `grade` 和 `reason` 字段
4. **删除 P2/P3 论文**：只保留 P0/P1
5. 生成 `analysis_summary.json`

### 步骤2：脚本执行流程

**脚本内部自动执行**：

#### 1. 读取项目上下文
- 读取 `exploration/research-proposal.md`（研究方案）
- 读取 `exploration/idea-log.md`（选题想法）

#### 2. 加载所有论文
- 读取 `temp/iter-N/*.yaml` 中的所有检索结果
- 加载所有论文到一个列表

#### 3. 并发分析论文（20 并发）
- 使用 DeepSeek API 分析每篇论文
- **智能评估模式**：综合五个维度评估论文质量
  - 摘要质量 45% + 方法论 25% + 引用网络 15% + 标题相关性 10% + 期刊声誉 5%
  - **摘要为王**：警惕期刊光环陷阱和关键词匹配陷阱
- 强制 JSON 格式输出（`grade` 和 `reason`）

#### 4. 过滤并 In-place 更新
- **In-place 修改 YAML**：添加 `grade` 和 `reason` 字段
- **删除 P2/P3 论文**：只保留 P0/P1 在文件中

#### 5. 生成结构化摘要
- 生成 `analysis_summary.json`，包含所有 P0/P1 的完整信息

### 步骤3：分析摘要文件格式

`analysis_summary.json` 是**阶段4的唯一输入**，包含完整信息：

```json
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "analysis_time": {
    "start": "2026-02-04T11:00:00",
    "total_seconds": 320.5,
    "formatted": "5.34分钟"
  },
  "statistics": {
    "input_total": 148,
    "p0_count": 12,
    "p1_count": 28,
    "p2_count": 65,
    "p3_count": 43,
    "retained_count": 40
  },
  "papers": [
    {
      "id": "cnki_01_001",
      "title": "按出版形式记忆：媒介物质性研究",
      "authors": ["作者A", "作者B"],
      "journal": "新闻与传播研究",
      "year": 2020,
      "source": "cnki",
      "abstract": "本文从媒介物质性视角出发，提出'按出版形式记忆'这一核心概念，探讨了媒介技术如何通过其物质属性影响社会记忆的建构。通过对报纸、期刊、数字媒体等不同出版形式的深入分析，揭示了媒介物质性与文化记忆之间的复杂关系...",
      "grade": "P0",
      "reason": "媒介物质性领域的奠基性著作，提出'按出版形式记忆'等核心概念，理论贡献突出",
      "url": "https://cnki.net/xxx",
      "doi": "10.xxxx/xxxx",
      "citations": 156
    },
    {
      "id": "s2_01_003",
      "title": "Media Archaeology: Approaches, Applications, and Implications",
      "authors": ["Author C", "Author D"],
      "journal": "New Media & Society",
      "year": 2018,
      "source": "semanticscholar",
      "abstract": "This paper provides a comprehensive overview of media archaeology as a theoretical approach and methodological framework. It examines the key concepts, leading scholars, and major debates within the field, while also exploring practical applications in contemporary media studies...",
      "grade": "P1",
      "reason": "系统梳理媒介考古学的理论源流和核心主张，论证清晰，信息密度高",
      "url": "https://semanticscholar.org/xxx",
      "doi": "10.1177/xxxx",
      "citations": 89
    }
    // ... 更多 P0/P1 论文
  ]
}
```

**关键字段说明**：
- `statistics`: 统计信息（输入总数、各等级数量、保留数量）
- `papers`: 所有 P0/P1 论文的完整信息
  - 每篇论文包含：
    - `id`: 唯一标识
    - `title`: 标题
    - `authors`: 作者列表
    - `journal`: 期刊名称
    - `year`: 发表年份
    - `source`: 数据源（cnki/semanticscholar）
    - `abstract`: **论文摘要**（完整内容）
    - `grade`: 评估等级（P0/P1）
    - `reason`: 评估理由
    - `url`: 下载链接
    - `doi`: DOI
    - `citations`: 引用次数
  - **阶段4只需读取此文件，无需再处理 YAML**

### 步骤4：控制台输出统计

```
✅ 论文分析完成
- 输入总数: 148 篇
- P0 核心必读: 12 篇
- P1 重要参考: 28 篇
- P2 相关文献: 65 篇 (已过滤)
- P3 不相关: 43 篇 (已过滤)
- 保留论文: 40 篇

📁 分析结果已保存到:
- temp/iter-1/*.yaml (已更新，40 篇)
- analysis_summary.json (结构化摘要)

⏱️  分析耗时: 5.34 分钟
```

---

## 阶段4: 生成必读书籍清单与检索总结

本阶段输出两个关键文件：
1. **必读书籍清单** - 基于论文引用的经典著作
2. **检索信息总结** - 为下一阶段（优化决策）提供上下文

### 工作流程

```
┌─────────────────────────────────────────────┐
│ 阶段4: 生成书籍清单 + 检索总结                │
│ ├─ 读取 analysis_summary.json（唯一输入）     │
│ ├─ 基于论文引用提取经典书籍                   │
│ ├─ 生成 books-reading-list-v{N}.md           │
│ └─ 生成 search-summary-v{N}.md               │
└─────────────────────────────────────────────┘
```

### 步骤1：读取分析摘要

```bash
Read: topics/<选题名称>/planning/temp/iter-${iteration}/analysis_summary.json
```

### 步骤2：生成必读书籍清单

**Claude 任务**：基于 P0/P1 论文的分析，提取：
1. **论文中引用的经典书籍**（高频引用的著作）
2. **领域奠基性著作**（根据论文内容推断）
3. **理论源头著作**（论文中反复提到的核心理论来源）

```bash
Write: topics/<选题名称>/planning/books-reading-list-v${iteration}.md
```

**书籍清单格式**：

```markdown
# 必读书籍清单 - v1

## 统计信息
- **选题**: 媒介物质性研究
- **迭代轮次**: 1
- **生成时间**: 2026-02-04 11:10:00
- **来源论文**: 40 篇（P0: 12篇，P1: 28篇）
- **提取书籍**: 15 本

---

## 经典理论著作（按重要性排序）

### 1. [书名]
- **作者**: [作者]
- **出版社**: [出版社]
- **出版年份**: [年份]
- **引用来源**: 被 P0 论文引用 8 次，P1 论文引用 12 次（共计 20 次）
- **推荐理由**: [基于论文内容分析，说明为什么这是必读书籍]
- **核心观点**: [书籍的核心理论贡献]

### 2. [书名]
- **作者**: [作者]
- **出版社**: [出版社]
- **出版年份**: [年份]
- **引用来源**: 被 P0 论文引用 5 次，P1 论文引用 8 次（共计 13 次）
- **推荐理由**: [推荐理由]
- **核心观点**: [核心观点]

[更多书籍...]

---

## 领域方法论著作

### 1. [方法论书名]
- **作者**: [作者]
- **出版社**: [出版社]
- **出版年份**: [年份]
- **推荐理由**: [为什么这本方法论著作重要]
- **核心方法**: [书籍介绍的核心研究方法]

[更多方法论著作...]

---

## 补充阅读

### 1. [书名]
- **作者**: [作者]
- **出版社**: [出版社]
- **出版年份**: [年份]
- **推荐理由**: [补充说明]

---

## 附录：书籍提取来源

### 提取方法说明
- 基于 40 篇 P0/P1 论文的**参考文献列表**提取
- 统计书籍的**引用频次**，优先推荐高频书籍
- 结合论文的**摘要和评估理由**，判断书籍重要性
- **手动筛选**：排除教科书、手册类，保留理论著作

### 引用频次统计
- 高频引用（≥10次）: X 本
- 中频引用（5-9次）: X 本
- 低频引用（1-4次）: X 本
```

### 步骤3：生成检索信息总结

**目的**：为下一阶段（优化决策）提供上下文，帮助判断是否需要迭代优化。

```bash
Write: topics/<选题名称>/planning/search-summary-v${iteration}.md
```

**检索总结格式**：

```markdown
# 检索信息总结 - v1

## 基本信息
- **选题**: 媒介物质性研究
- **迭代轮次**: 1
- **检索时间**: 2026-02-04 10:30 - 11:05
- **检索耗时**: 约 35 分钟

---

## 检索策略回顾

### CNKI 检索
1. `SU='媒介物质性'` → 20 篇
2. `SU='媒介环境学'` → 18 篇
3. `SU='技术哲学'*'媒介'` → 20 篇
- **CNKI 合计**: 58 篇

### Semantic Scholar 检索
1. `media materiality` → 30 篇
2. `media archaeology` → 30 篇
3. `actor-network theory media` → 30 篇
- **S2 合计**: 90 篇

### 总检索结果: 148 篇

---

## 质量分析结果

### AI 评估分布
- **P0 核心必读**: 12 篇（8.1%）
- **P1 重要参考**: 28 篇（18.9%）
- **P2 相关文献**: 65 篇（43.9%）→ 已过滤
- **P3 不相关**: 43 篇（29.1%）→ 已过滤

### 最终保留: 40 篇（27.0%）

---

## 领域覆盖分析

### 研究主题分布
基于 40 篇保留论文的摘要分析：

1. **媒介理论**（15 篇，37.5%）
   - 关键词：媒介物质性、媒介考古学、技术哲学
   - 代表著作：按出版形式记忆、媒介环境学理论

2. **行动者网络理论**（10 篇，25%）
   - 关键词：ANT、转译、网络
   - 代表著作：Reassembling the Social

3. **数字媒介研究**（8 篇，20%）
   - 关键词：数字技术、算法、平台
   - 研究焦点：社交媒体、算法治理

4. **媒介与文化记忆**（7 篇，17.5%）
   - 关键词：集体记忆、档案、媒介化
   - 研究焦点：数字记忆、媒介记忆

### 时间分布
- **2020-2025**: 18 篇（45%）
- **2015-2019**: 15 篇（37.5%）
- **2010-2014**: 5 篇（12.5%）
- **2009年以前**: 2 篇（5%）

### 地理分布
- **中国大陆**: 22 篇（55%）
- **欧美**: 14 篇（35%）
- **其他地区**: 4 篇（10%）

### 期刊分布
- **新闻传播学核心期刊**: 16 篇（40%）
- **社会学期刊**: 8 篇（20%）
- **文化研究期刊**: 6 篇（15%）
- **哲学期刊**: 4 篇（10%）
- **其他**: 6 篇（15%）

---

## 理论源流梳理

### 核心理论来源
基于论文引用分析：

1. **法兰克福学派**（批判理论）
   - 代表人物：本雅明、阿多诺
   - 相关论文：8 篇

2. **媒介环境学**（多伦多学派）
   - 代表人物：麦克卢汉、伊尼斯
   - 相关论文：6 篇

3. **行动者网络理论**（ANT）
   - 代表人物：拉图尔、卡龙
   - 相关论文：10 篇

4. **后现象学**
   - 代表人物：伊德（Don Ihde）
   - 相关论文：4 篇

5. **物质文化研究**
   - 代表人物：丹尼尔·米勒（Daniel Miller）
   - 相关论文：5 篇

---

## 研究空白识别

### 当前研究的薄弱环节
基于 40 篇论文的分析：

1. **本土化理论不足**
   - 现状：过度依赖西方理论框架
   - 机会：结合中国语境的理论创新

2. **实证研究较少**
   - 现状：偏重理论思辨，实证研究比例低
   - 机会：媒介物质性的实证案例分析

3. **跨学科整合不够**
   - 现状：新闻传播学内部视角为主
   - 机会：引入 STS、人类学、社会学视角

4. **新兴技术关注不足**
   - 现状：对 AI、区块链等新技术的物质性研究较少
   - 机会：前沿技术的物质性批判

---

## 下一轮检索建议

### 优化方向
1. **补充本土研究**
   - 检索式：`SU='媒介物质性'*'中国'`
   - 预期补充：10-15 篇

2. **深化特定主题**
   - 行动者网络理论应用：`SU='ANT'*'媒介'`
   - 数字媒介物质性：`SU='算法'*'物质性'`
   - 预期补充：15-20 篇

3. **拓展英文文献**
   - Semantic Scholar：`"materiality of media" AND "digital"`
   - 预期补充：20-30 篇

### 是否需要迭代？
- **当前质量**: P0+P1 共 40 篇，质量较好
- **覆盖完整性**: 核心领域已覆盖，但存在空白
- **建议**: 如果研究深度需求较高，建议进行第 2 轮迭代

---

## 必读书籍清单
详见: [books-reading-list-v1.md](./books-reading-list-v1.md)
```

---

## 完整工作流示例

```bash
# ===== 阶段2: 执行检索 =====
mkdir -p topics/媒介物质性研究/planning/temp/iter-1

cat > topics/媒介物质性研究/planning/temp/iter-1/search_tasks.json << 'EOF'
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "tasks": [
    {"source": "cnki", "query": "SU='媒介物质性'", "max_results": 20, "delay": 2},
    {"source": "cnki", "query": "SU='技术哲学'*'媒介'", "max_results": 20, "delay": 2},
    {"source": "semanticscholar", "query": "media materiality", "max_results": 30, "delay": 2}
  ]
}
EOF

cd .claude/skills/search-planner/scripts
uv run batch_search_executor.py \
  -c topics/媒介物质性研究/planning/temp/iter-1/search_tasks.json \
  -o topics/媒介物质性研究/planning/temp/iter-1/

# 查看执行摘要
cat topics/媒介物质性研究/planning/temp/iter-1/execution_summary.json

# ===== 阶段3: 智能分析 =====
cd topics/媒介物质性研究
uv run ../../.claude/skills/search-planner/scripts/paper_analysis_deepseek.py \
    --temp-dir planning/temp/iter-1 \
    --project-dir . \
    --concurrency 20

# 查看分析摘要
cat topics/媒介物质性研究/planning/temp/iter-1/analysis_summary.json | jq .

# ===== 阶段4: 生成书籍清单 + 检索总结 =====
# Claude 读取 analysis_summary.json，自动生成：
# 1. books-reading-list-v1.md（必读书籍清单）
# 2. search-summary-v1.md（检索信息总结）
```

---

## 设计优势

### 1. 简洁的目录结构
- 所有文件直接放在 `temp/iter-N/` 目录
- 不创建子目录，文件管理简单

### 2. 高效的信息传递
- 阶段3 生成结构化摘要 `analysis_summary.json`（含完整摘要）
- 阶段4 直接读取摘要，**无需重复处理 YAML**
- 显著减少 I/O 和解析开销

### 3. 阶段4 双输出设计
- **必读书籍清单**：基于论文引用提取经典著作，指导深度阅读
- **检索信息总结**：为下一阶段（优化决策）提供完整上下文
  - 领域覆盖分析
  - 理论源流梳理
  - 研究空白识别
  - 下一轮检索建议

### 4. In-place 更新的优势
- 分析结果直接覆盖原始文件
- 最终 YAML 文件只包含 P0/P1 高质量论文
- 文件数量少，易于管理

### 5. 支持迭代优化
- 每轮迭代生成独立的书籍清单和检索总结
- 检索总结明确指出研究空白和优化方向
- 为是否进行下一轮迭代提供决策依据

---

## 故障排除

### 执行器找不到工具

```bash
# 检查工具目录是否存在
ls .claude/skills/search-planner/scripts/cnki-search-tool/main.py
ls .claude/skills/search-planner/scripts/paper-search-tool/search_papers.py
```

### 分析脚本参数错误

```bash
# 查看帮助信息
uv run .claude/skills/search-planner/scripts/paper_analysis_deepseek.py --help
```

### 摘要文件格式错误

```bash
# 验证 JSON 格式
cat topics/选题/planning/temp/iter-1/analysis_summary.json | jq .
```

### 查看被过滤的论文

如果需要查看被过滤的 P2/P3 论文，可以在运行阶段3 之前备份原始数据：

```bash
# 备份原始检索结果
cp topics/选题/planning/temp/iter-1/*.yaml topics/选题/planning/temp/iter-1/backup/

# 运行分析后，对比保留的论文
ls topics/选题/planning/temp/iter-1/*.yaml  # 只含 P0/P1
ls topics/选题/planning/temp/iter-1/backup/*.yaml  # 所有原始论文
```
