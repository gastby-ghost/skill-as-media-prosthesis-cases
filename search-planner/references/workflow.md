# 智能检索执行系统 - 详细工作流程

本文档提供交互式检索执行的完整工作流程。

## 环境准备（首次使用必需）

```bash
# 1. 确保在项目根目录（包含 .venv 的目录）
cd <项目根目录>

# 2. 安装 CNKI 工具依赖（使用根目录 .venv）
uv pip install -r .claude/skills/search-planner/scripts/cnki-search-tool/requirements.txt

# 3. 安装 Playwright 浏览器
uv run playwright install

# 4. 安装 Semantic Scholar 工具依赖
uv pip install -r .claude/skills/search-planner/scripts/paper-search-tool/requirements.txt
```

## 工作流程概览

```
┌─────────────────────────────────────────────┐
│ 阶段1: 生成检索策略（Claude）                  │
│ ├─ 读取项目上下文                              │
│ ├─ 分析研究问题和关键词                        │
│ └─ 生成中英文检索式                            │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 阶段2: 执行检索（Claude 调用工具）             │
│ ├─ 调用 CNKI 检索中文文献                     │
│ ├─ 调用 Semantic Scholar 检索英文文献        │
│ └─ 合并并保存结果                             │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 阶段3: 智能分析（Claude）                      │
│ ├─ 评估每篇论文的相关性和质量                  │
│ ├─ 标注论文等级（P0/P1/P2/P3）               │
│ ├─ 移除 P3 论文（不相关）                     │
│ └─ 生成分析报告（包含 P0/P1/P2）              │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 阶段4: 优化决策（Claude）                      │
│ ├─ 评估检索质量是否达标                        │
│ ├─ 识别研究空白和覆盖不足                      │
│ └─ 决定：停止 OR 继续迭代                     │
└─────────────────────────────────────────────┘
```

## 完整示例：理论维度检索

### 阶段1：生成检索策略

**用户请求**：
```
请为"人机物共进化传播史"选题的理论维度生成检索策略。
```

**Claude 的处理流程**：

1. **读取项目上下文**：
   ```bash
   Read: topics/人机物共进化传播史/exploration/research-proposal.md
   ```

2. **分析研究问题**：
   - 核心概念：媒介物质性、媒介环境学、技术哲学
   - 关键问题：人机物如何共同演化
   - 研究领域：传播学、媒介研究、科学技术研究

3. **生成检索式**：

   **CNKI 检索式**：
   ```yaml
   - "TI='媒介物质性'"
   - "SU='媒介环境学'+'技术哲学'"
   - "KY='行动者网络'+'媒介'"
   - "TI='媒介' AND KY='物质性'"
   ```

   **Semantic Scholar 检索式**：
   ```yaml
   - "media materiality"
   - "media archaeology"
   - "actor-network theory media"
   - "technical media"
   - "distributed agency media"
   ```

### 阶段2：执行检索

**Claude 调用检索工具**：

#### CNKI 检索

```bash
# 检索式 1
cd .claude/skills/search-planner/scripts/cnki-search-tool
uv run main.py \
    adv "TI='媒介物质性'" \
    -o topics/<选题名称>/planning/temp/cnki_01.yaml \
    --articles 20

# 检索式 2
uv run main.py \
    adv "SU='媒介环境学'+'技术哲学'" \
    -o topics/<选题名称>/planning/temp/cnki_02.yaml \
    --articles 20

# ... 其他检索式
```

#### Semantic Scholar 检索

```bash
# 检索式 1
cd .claude/skills/search-planner/scripts/paper-search-tool
uv run search_papers.py \
    -s "media materiality" \
    -o topics/<选题名称>/planning/temp/s2_01.yaml \
    --max-results 30

# 检索式 2
uv run search_papers.py \
    -s "media archaeology" \
    -o topics/<选题名称>/planning/temp/s2_02.yaml \
    --max-results 30

# ... 其他检索式
```

#### 合并结果

**Claude 读取所有临时文件并合并**：

```python
# 伪代码：Claude 执行的合并逻辑
import yaml

all_papers = []

# 读取 CNKI 结果
for file in cnki_files:
    with open(file) as f:
        data = yaml.safe_load(f)
        all_papers.extend(data.get('articles', []))

# 读取 S2 结果
for file in s2_files:
    with open(file) as f:
        data = yaml.safe_load(f)
        for expr in data.get('search_expressions', []):
            all_papers.extend(expr.get('papers', []))

# 去重（基于标题）
unique_papers = deduplicate_by_title(all_papers)

# 保存最终结果
output = {
    "dimension": "理论",
    "version": 1,
    "iteration": 1,
    "timestamp": "2026-02-03T10:00:00Z",
    "queries": {
        "cnki": ["TI='媒介物质性'", ...],
        "s2": ["media materiality", ...]
    },
    "total_results": len(unique_papers),
    "papers": unique_papers
}

with open('topics/人机物共进化传播史/planning/search-results-v1-iter1-理论.yaml', 'w') as f:
    yaml.dump(output, f, allow_unicode=True)
```

### 阶段3：智能分析

**用户请求**：
```
请分析 topics/人机物共进化传播史/planning/search-results-v1-iter1-理论.yaml
```

**Claude 的分析流程**：

1. **读取检索结果**：
   ```bash
   Read: topics/人机物共进化传播史/planning/search-results-v1-iter1-理论.yaml
   ```

2. **逐篇评估论文**：

   **评估维度**：
   - **标题相关性**：是否包含核心概念
   - **摘要质量**：是否清晰阐述研究问题和方法
   - **期刊声誉**：期刊的领域影响力
   - **引用网络**：被引次数、发表年份
   - **方法论**：与研究问题的契合度

   **等级标注**：
   - **P0 核心必读**：奠基性理论、顶级期刊、高被引
   - **P1 重要参考**：重要理论补充、Q1/Q2 期刊
   - **P2 相关文献**：背景知识、相关领域
   - **P3 不相关**：主题偏离、质量不足（自动移除）

3. **生成分析报告**：

   **文件**：`planning/search-analysis-v1-iter1-理论.yaml`

   ```yaml
   dimension: 理论
   version: 1
   iteration: 1
   timestamp: "2026-02-03T10:30:00Z"
   statistics:
     total_analyzed: 85
     by_grade:
       P0: 12
       P1: 18
       P2: 35
       P3: 20  # 已移除
     retained: 65  # P0 + P1 + P2
   papers:
     - title: "Always Already New"
       authors: ["Lisa Gitelman"]
       grade: P0
       score:
         total: 92
         breakdown:
           title_relevance: 95
           abstract_quality: 90
           journal_reputation: 95
           citation_network: 88
           methodology: 85
       reason: "媒介物质性领域的奠基性著作，MIT 出版社出版"
     # ... 其他论文
   ```

### 阶段4：优化决策

**Claude 的决策流程**：

1. **评估检索质量**：

   - **目标数量**：理论维度目标 50 篇高质量论文
   - **当前数量**：30 篇（P0: 12 + P1: 18）
   - **完成比例**：60%
   - **是否达标**：否

2. **识别研究空白**：

   基于 P0/P1 论文，识别尚未覆盖的理论方向：
   - 缺少：媒介环境学经典文献（Postman, Ong, McLuhan）
   - 缺少：行动者网络理论核心著作（Latour, Callon）
   - 缺少：技术哲学基础理论（Heidegger, Simondon）

3. **生成优化策略**：

   ```yaml
   decision: continue
   reason: "当前高质量论文数量（30篇）未达目标（50篇），需要补充检索"
   optimization_strategies:
     - type: "expand_scope"
       description: "补充核心理论经典文献"
       actions:
         - "检索 Neil Postman 的著作"
         - "检索 Marshall McLuhan 的经典论文"
         - "检索 Bruno Latour 的行动者网络理论"
     - type: "add_synonyms"
       description: "添加同义词和相关概念"
       actions:
         - "添加检索式：'medium theory'"
         - "添加检索式：'orality and literacy'"
         - "添加检索式：'technological determinism'"
     - type: "track_authors"
       description: "追踪核心学者的其他著作"
       actions:
         - "检索 Lisa Gitelman 的其他著作"
         - "检索 John Durham Peters 的论文"
   ```

4. **保存决策报告**：

   **文件**：`planning/search-decision-v1-iter1-理论.md`

5. **继续迭代**：

   如果用户决定继续，返回阶段2，使用优化后的检索式执行第二轮检索。

## 完成条件

当以下任一条件满足时，停止迭代：

1. **数量达标**：高质量论文（P0+P1）≥ 预期目标的 80%
2. **质量饱和**：连续 2 轮高质量论文增长 < 10%
3. **检索耗尽**：连续 2 轮新增高质量论文 < 3 篇
4. **用户决定**：用户满意当前结果，决定停止

## 最终汇总报告

完成所有维度检索后，Claude 生成最终汇总报告：

**文件**：`planning/search-summary-v1.md`

```markdown
# 检索结果汇总 v1

## 执行摘要

- **检索轮次**：9 轮（理论 3 轮、方法 2 轮、实证 4 轮）
- **原始论文**：321 篇
- **高质量论文**：101 篇（P0: 32 篇, P1: 69 篇）

## 各维度结果

### 1. 理论维度（✅ 已完成）

- 目标: 50 篇
- 实际: 52 篇（P0: 18 篇, P1: 34 篇）
- 迭代轮次: 3 轮

**核心论文列表（P0）**：
1. Gitelman, L. (2006). Always Already New.
2. McLuhan, M. (1964). Understanding Media.
...

### 2. 方法维度（✅ 已完成）
...

### 3. 实证维度（⚠️ 未达预期）
...

## 下一步行动

1. 下载 P0 级论文（32 篇）
2. 选择性下载 P1 级论文（69 篇）
3. 导入素材库：`导入文献 topics/人机物共进化传播史/planning/search-summary-v1.md`
4. 启动文献对话：`文献对话 人机物共进化传播史`
```
