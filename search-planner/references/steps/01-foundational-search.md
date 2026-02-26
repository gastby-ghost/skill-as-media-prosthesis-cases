# 阶段1: 奠基性论文定向检索（单独模式）

## 核心原则

**奠基性论文检索与一般论文检索完全不同：**
- 使用**作者名 + 核心概念**组合，而非主题词组合
- 时间范围**更早**（1980-2010），而非近些年
- 检索到的论文**自动评为 P0**

## 输入

- **文件**: `planning/foundational-resources.md`（阶段0输出）
- **内容**: 奠基性论文候选列表，包含检索关键词

## 输出

- **文件**: `planning/temp/foundational/foundational-papers.yaml`
- **格式**: YAML 格式的论文列表（自动评为 P0）

## 执行方式

- **是否使用 subagent**: 是
- **原因**: 检索执行需要独立上下文，避免占用主任务上下文
- **预期时间**: 5-10 分钟

---

## 工作流程

```
┌─────────────────────────────────────────────┐
│ 阶段1: 奠基性论文定向检索（单独模式）           │
│ ├─ 步骤1: 读取 foundational-resources.md    │
│ ├─ 步骤2: 生成精准检索式                     │
│ │         （作者名 + 核心概念 + 年份范围）    │
│ ├─ 步骤3: 执行检索（CNKI + S2）             │
│ ├─ 步骤4: 自动评为 P0（无需分析）            │
│ └─ 输出: foundational-papers.yaml          │
└─────────────────────────────────────────────┘
```

---

## 步骤详解

### 步骤1: 读取奠基性论文候选列表

**操作**：
```bash
Read: topics/<选题名称>/planning/foundational-resources.md
```

**提取信息**：
- 论文标题（可能不完整）
- 作者名（最可靠的检索词）
- 预估年份范围
- 核心概念

### 步骤2: 生成精准检索式

**核心原则**：奠基性论文的检索策略与一般论文完全不同。

#### 检索策略对比

| 维度 | 奠基性论文检索 | 一般论文检索 |
|------|----------------|--------------|
| **核心检索词** | 作者名 + 核心概念 | 主题词组合 |
| **时间范围** | 1980-2010（更早） | 2010-至今（较近） |
| **CNKI 语法** | `AU=作者名 AND KY=核心概念` | `KY=概念1 AND KY=概念2` |
| **S2 语法** | `author:作者名 AND "核心概念"` | `"概念1" AND "概念2"` |
| **结果预期** | 少量高价值论文 | 大量相关论文 |

#### 检索式生成规则

**CNKI 检索式**：
```
# 基本格式
AU=作者名 AND (KY=核心概念1 OR KY=核心概念2)

# 示例
AU=Latour AND (KY=行动者网络 OR KY=ANT)
AU=McLuhan AND (KY=媒介 OR KY=技术)
AU=Callon AND KY=转译
```

**Semantic Scholar 检索式**：
```
# 基本格式
author:"作者名" AND "核心概念"

# 示例
author:"Bruno Latour" AND "actor-network"
author:"Marshall McLuhan" AND "medium"
author:"Michel Callon" AND "translation"
```

### 步骤3: 执行检索

**使用 subagent 执行**：

```python
Task(
    subagent_type="Bash",
    prompt=f"""执行奠基性论文定向检索（阶段1）：

**当前状态**：
- 选题目录：{topic_dir}
- 检索类型：奠基性论文

**执行命令**：
# 1. 生成奠基性论文检索任务配置
uv run python /home/shan/Humans_Mechines_Evolution/.claude/skills/search-planner/scripts/generate_search_tasks.py \\
    --strategy {topic_dir}/planning/foundational-search-strategy.md \\
    --output {topic_dir}/planning/temp/foundational/search_tasks.json \\
    --mode foundational

# 2. 执行检索
uv run python /home/shan/Humans_Evolution/.claude/skills/search-planner/scripts/batch_search_executor.py \\
    --topic-dir {topic_dir} \\
    --iteration foundational

# 3. 自动评为 P0（跳过分析）
# 奠基性论文自动评为 P0，无需 DeepSeek 分析
""",
    description="执行奠基性论文定向检索"
)
```

### 步骤4: 自动评为 P0

**核心原则**：奠基性论文无需通过 DeepSeek 分析，自动评为 P0。

**原因**：
- 奠基性论文的价值是公认的，不需要 AI 评估
- 这些论文是研究的基础，必须阅读
- 避免误判（奠基性论文可能引用数不高，但价值无可争议）

**实现方式**：
```python
# 在 paper_analysis_deepseek.py 中添加特殊处理
if iteration == "foundational":
    # 跳过分析，直接评为 P0
    for paper in papers:
        paper["grade"] = "P0"
        paper["reason"] = "奠基性论文，自动评为 P0"
```

---

## 输出文件格式

生成 `planning/temp/foundational/foundational-papers.yaml`：

```yaml
# 奠基性论文清单
# 自动生成时间: [时间]
# 来源: 阶段1 奠基性论文定向检索

papers:
  - title: "The Social Construction of Scientific Facts"
    authors:
      - Latour, Bruno
      - Woolgar, Steve
    year: 1979
    source: S2
    abstract: "..."
    grade: P0
    reason: "奠基性论文，自动评为 P0"
    search_query: 'author:"Bruno Latour" AND "social construction"'

  - title: "Some Elements of a Sociology of Translation"
    authors:
      - Callon, Michel
    year: 1986
    source: CNKI
    abstract: "..."
    grade: P0
    reason: "奠基性论文，自动评为 P0"
    search_query: "AU=Callon AND KY=转译"
```

---

## 与一般论文检索的区别

| 维度 | 奠基性论文检索（阶段1） | 一般论文检索（阶段2） |
|------|-------------------------|----------------------|
| **输入** | `foundational-resources.md` | `search-strategy-v{N}.md` |
| **检索策略** | 作者名 + 核心概念 | 主题词组合 |
| **时间范围** | 1980-2010 | 2010-至今 |
| **结果数量** | 少量（10-30 篇） | 大量（50-200 篇/轮） |
| **评级方式** | 自动 P0 | DeepSeek 分析 |
| **输出路径** | `temp/foundational/` | `temp/iter-{N}/` |
| **迭代** | 不迭代（一次完成） | 可能多次迭代 |

---

## 关键设计原则

### 1. 为什么奠基性论文需要单独检索？

1. **检索策略不同**：
   - 一般检索使用主题词组合，适合检索近些年的论文
   - 奠基性论文需要使用作者名精准定位

2. **时间范围不同**：
   - 奠基性论文通常年份较早（1980-2010）
   - 一般检索容易遗漏这些早期论文

3. **价值判断不同**：
   - 奠基性论文的价值是公认的，不需要 AI 评估
   - 一般论文需要通过摘要分析来评估质量

### 2. 为什么自动评为 P0？

1. **避免误判**：奠基性论文可能引用数不高（因为年代久远），但价值无可争议
2. **提高效率**：无需通过 DeepSeek 分析，节省时间和成本
3. **保证覆盖**：确保研究的理论基础不会遗漏

### 3. 如何避免遗漏？

1. **阶段0 充分识别**：在阶段0尽可能完整地识别奠基性论文候选
2. **迭代补充**：如果在一般检索中发现遗漏的奠基性论文，可以在后续迭代中补充
3. **用户确认**：在最终审查时，用户可以指出遗漏的奠基性论文

---

## 下一步

进入 **[阶段2: 一般论文检索策略生成](02-retrieval-strategy.md)**，基于研究问题生成一般论文的检索策略。
