# 灵活检索指南

快速检索和定向检索的详细操作指南。系统检索的各阶段详见 `steps/` 目录。

---

## 快速检索

### 适用场景

- "帮我找几篇关于 XX 理论的论文"
- "搜索一下 XX 关键词"
- "有没有关于 XX 的最新研究"
- "找 XX 作者的相关论文"
- "我需要关于 XX 方法的参考文献"

### 完整流程

#### Step 1: 确定检索需求

从用户请求中提取：

| 信息 | 必要性 | 示例 |
|------|--------|------|
| 核心概念/关键词 | 必须 | "媒介物质性"、"界面" |
| 语言偏好 | 推荐 | 中文/CNKI、英文/OpenAlex、双语 |
| 预期数量 | 可选 | "几篇" = 10-20 篇 |
| 年份范围 | 可选 | "最新" = 近 3-5 年 |

#### Step 2: 选择迭代编号

检查 `topics/<选题>/planning/temp/` 下已有的 `iter-*` 目录，选择未使用的编号。

**建议编号段**（避免与系统检索冲突）：

| 检索模式 | 建议编号 | 说明 |
|----------|----------|------|
| 系统检索 | 1-9 | 当前约定 |
| 定向检索 | 10-49 | 聚焦特定方向 |
| 快速检索 | 50-99 | 轻量探索 |

这只是建议，实际可以灵活分配。

#### Step 3: 生成 search_tasks.json

Claude 直接编写 JSON，不走策略文件和 AI 任务生成。

**核心原则**：

1. **二元限定**：每个检索式 ≤ 2 个核心概念
   - ✅ `"算法推荐 用户行为"` — 2个概念
   - ❌ `"算法 推荐 用户 行为 伦理"` — 5个概念，过于狭窄
2. **中英各半**：每个检索方向同时覆盖 CNKI 和 OpenAlex
3. **任务数 2-6**：快速检索不需要太多任务
4. **学术术语**：使用领域通用表达（如 `information diffusion` 而非 `information spread`）

**完整格式**：

```json
{
  "topic": "选题名称",
  "mode": "quick",
  "iteration": 50,
  "search_purpose": "用户指定的检索目的",
  "tasks": [
    {
      "id": 1,
      "priority": "P0",
      "source": "cnki",
      "query": "概念1 概念2",
      "description": "检索说明",
      "max_results": 20,
      "delay": 2
    },
    {
      "id": 2,
      "priority": "P0",
      "source": "openalex",
      "query": "\"concept1\" AND \"concept2\"",
      "description": "英文对应检索",
      "max_results": 20,
      "delay": 2
    }
  ]
}
```

#### Step 4: 保存并执行

```bash
# 1. 创建目录
mkdir -p topics/<选题>/planning/temp/iter-<N>

# 2. 将 search_tasks.json 保存到
# topics/<选题>/planning/temp/iter-<N>/search_tasks.json

# 3. 执行
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题> \
  --iteration <N> \
  --skip-tasks-generation --skip-summary
```

**为什么跳过总结**：快速检索不需要 TOMT 覆盖度分析，总结生成依赖策略文件，快速检索没有策略文件。

#### Step 5: 向用户报告

读取 `temp/iter-<N>/*.yaml` 中的 P0/P1 论文，向用户展示：

- 找到多少篇相关论文（P0/P1 分布）
- 核心论文列表（标题、作者、年份、一句话说明）
- 建议下一步（如 "是否需要补充更多？" 或 "可合并到主库"）

### CNKI 检索式语法速查

```
空格分隔 = AND：媒介物质性 界面
竖线分隔 = OR：机器学习 | 深度学习
不要使用引号或特殊符号
```

### OpenAlex 检索式语法速查

```
逻辑符大写：AND, OR
短语加引号："generative ai" AND copyright
使用学术术语：information diffusion（非 spread）
```

### 常见快速检索场景模板

#### 按概念检索

```json
{"source": "cnki", "query": "媒介物质性 界面", "max_results": 20},
{"source": "openalex", "query": "\"media materiality\" AND interface", "max_results": 20}
```

#### 按作者检索

```json
{"source": "cnki", "query": "AU=作者名 核心概念", "max_results": 15},
{"source": "openalex", "query": "author.display_name:\"Surname Firstname\" AND \"concept\"", "max_results": 15}
```

#### 按方法检索

```json
{"source": "cnki", "query": "民族志 社交媒体", "max_results": 20},
{"source": "openalex", "query": "\"ethnography\" AND \"social media\"", "max_results": 20}
```

#### 最新研究

```json
{"source": "cnki", "query": "大语言模型 新闻", "max_results": 25},
{"source": "openalex", "query": "\"large language model\" AND journalism", "max_results": 25}
```

---

## 定向检索

### 适用场景

- "补充 Theory 维度的文献"
- "我需要更多关于 XX 方法的论文"
- "深化检索 XX 案例"
- "XX 方向的文献还不够"
- "找几篇用实验方法的论文"

### 与系统检索的区别

| 维度 | 定向检索 | 系统检索 |
|------|---------|---------|
| 覆盖范围 | 用户指定方向 | TOMT 全维度 |
| 策略复杂度 | 简洁聚焦 | 完整结构化 |
| 迭代次数 | 通常 1 次 | 多轮迭代 |
| 前置要求 | 选题上下文（按需） | 完整选题框架 |
| 总结质量 | 标准 TOMT 分析 | 含迭代决策 |

### 完整流程

#### Step 1: 理解定向需求

从用户请求中识别：

- 要补充的方向/维度/方法/案例
- 与选题核心问题的关系
- 已有覆盖情况（如能读取已有总结）

#### Step 2: 读取选题上下文

根据可用性读取（必须读取项标注 ⚠️）：

| 文件 | 用途 | 必要性 |
|------|------|--------|
| `exploration/concept-boundary-ledger.md` | 提取与检索方向相关的承重概念（synonyms/nearby_concepts/exclusion_zone/search_notes） | ⚠️ **必须** |
| `exploration/research-proposal.md` | 理解研究问题和核心概念 | 推荐 |
| `planning/search-summary-v*.md`（最新一轮） | 了解已有覆盖和缺口 | 推荐 |
| `planning/foundational-resources.md` | 避免重复奠基性资源 | 可选 |
| `exploration/iteration-brief.md` | 选题已迭代时，获取上一轮搜索经验 | 推荐（如存在） |

#### Step 3: 写检索策略

生成 `planning/search-strategy-v{N}.md`。

**定向检索策略模板**（简化版，不需要完整 TOMT 分析）：

```markdown
# 定向检索策略：{方向名称}

## 检索目标
- 要补充什么方向
- 与选题核心问题的关系
- 为什么这个方向重要/为什么现有覆盖不足

## 检索任务

### 任务1：{具体方向}
- 数据源: CNKI
- 检索式: `概念1 概念2`
- 预期补充: X-Y 篇论文
- TOMT维度: Theory/Object/Method/Tool

### 任务2：{英文对应}
- 数据源: OpenAlex
- 检索式: `"concept1" AND "concept2"`
- 预期补充: X-Y 篇论文
- TOMT维度: 同上

### 任务3-N：按需补充更多方向
...

## 质量控制
- 年份范围: ...
- 排除主题: ...
```

**与系统检索策略的区别**：定向策略不需要"质量控制"中的 TOMT 全维度覆盖分析，也不需要"本轮完成标准"。聚焦于用户指定的方向即可。

#### Step 4: 执行检索

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题> \
  --iteration <N>
```

这一步会：
1. 从策略文件自动生成 `search_tasks.json`
2. 并行执行 CNKI + OpenAlex 检索
3. 对结果做 AI 分级分析
4. 生成 `search-summary-v{N}.md`

#### Step 5: 报告结果

读取 `search-summary-v{N}.md`，向用户展示：

- 找到的论文数量和质量（P0/P1 分布）
- 是否有效补充了指定方向
- 是否需要继续深化

#### Step 6: 回写 concept-boundary-ledger

检索完成后，**必须**将检索发现回写到 ledger 中相关承重概念的条目：

- 补充检索中发现的术语形式到 `synonyms`
- 标注有效/无效术语组合到 `search_notes`
- 如发现频繁出现的近邻概念，补充到 `nearby_concepts`
- 如有概念状态需要推进（provisional → search-informed），更新 `status`

回写内容聚焦于**检索术语层面**的发现，不越界到文献内容分析（那是 paper-pipeline 的职责）。

### 常见定向检索方向

| 方向 | CNKI 示例 | OpenAlex 示例 |
|------|-----------|---------------|
| 理论框架 | `框架理论 新闻` | `"framing theory" AND news` |
| 研究方法 | `民族志 传播研究` | `"ethnography" AND "communication research"` |
| 具体案例 | `微博 舆情` | `"Weibo" AND "public opinion"` |
| 技术工具 | `大语言模型 传播` | `"large language model" AND communication` |
| 方法论 | `系统综述 方法论` | `"systematic review" AND methodology` |
| 争议性议题 | `XX 争议` | `"XX" AND (debate OR controversy)` |
| 跨学科 | `社会学 传播学` | `sociology AND "communication studies"` |
| 时间演变 | `技术变迁 历史` | `"technological change" AND history` |

---

## 结果管理

### 快速检索结果

存放在 `planning/temp/iter-<N>/` 中，可以选择：

- **保留并合并**：后续通过 `merge_search_results.py` 合并到 `merged-papers.yaml`
- **清理**：如果结果不满意，删除对应 `iter-<N>` 目录
- **就地使用**：直接读取 YAML 结果，不需要合并

### 定向检索结果

与系统检索使用相同目录结构，`merge_search_results.py` 会自动扫描所有 `iter-*` 目录。

### 合并到主库

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题>/planning
```

### 生成下载页面

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
  -i topics/<选题>/planning/merged-papers.yaml
```
