---
name: search-planner
description: 学术文献检索工具，支持三种模式：快速检索（"检索XX"/"找几篇关于XX的论文"）、定向检索（"补充XX方向"/"深化检索XX"）、系统检索（"检索执行 @topics/XX"）。在选题框架下执行 CNKI + OpenAlex 检索，AI 分级分析，输出结构化 YAML 结果。调用 shared.scripts.search_pipeline 和 shared.scripts.foundational_search_pipeline。
---

# Search Planner

学术文献检索，从轻量探索到系统覆盖。

## 三种模式

| 模式 | 触发方式 | 场景 | 产物 |
|------|----------|------|------|
| 快速检索 | "检索XX" / "找几篇XX的论文" | 探索方向、补充概念、作者检索 | YAML 结果 |
| 定向检索 | "补充XX方向" / "深化检索XX" | 补特定维度/方法/案例 | 策略+结果+总结 |
| 系统检索 | "检索执行 @topics/XX" | TOMT 全维度系统覆盖 | 完整6阶段产物 |

**模式选择**：用户指定具体方向 → 快速检索；在选题框架下补缺 → 定向检索；系统性覆盖 → 系统检索。

## 快速检索

无需策略文档，Claude 直接生成检索任务并执行。

1. Claude 生成 `search_tasks.json`（直接写 JSON，不走策略文件和 AI 任务生成）
2. 保存到 `planning/temp/iter-{N}/search_tasks.json`（选未用编号，建议 50+）
3. 执行（跳过策略生成和总结）：

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题> --iteration <N> \
  --skip-tasks-generation --skip-summary
```

**search_tasks.json 最小格式**：
```json
{
  "topic": "选题名", "mode": "quick", "iteration": 50,
  "tasks": [
    {"id": 1, "priority": "P0", "source": "cnki", "query": "概念1 概念2", "description": "...", "max_results": 20, "delay": 2},
    {"id": 2, "priority": "P0", "source": "openalex", "query": "\"concept1\" AND \"concept2\"", "description": "...", "max_results": 20, "delay": 2}
  ]
}
```

生成原则：二元限定（≤2概念组合），中英各半，任务数 2-6。详见 [灵活检索指南](references/flexible-search.md)。

## 定向检索

在选题框架下，针对用户指定的方向/维度/方法检索。

1. 读取选题上下文（research-proposal、已有检索总结）
2. 写针对性检索策略 `planning/search-strategy-v{N}.md`（迭代编号建议 10-49）
3. 执行完整 pipeline（含 AI 分析和总结）：

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题> --iteration <N>
```

策略文件只需**检索目标**和**检索任务**，不需要完整 TOMT 分析。详见 [灵活检索指南](references/flexible-search.md)。

## 系统检索

完整的 6 阶段迭代检索，追求 TOMT 全维度覆盖。

```
阶段0: foundational-resources.md
  → 阶段1: 奠基性检索（foundational_search_pipeline）
  → 阶段2: search-strategy-v{N}.md
  → 阶段3: 检索 + 分析（search_pipeline）
  → 阶段4: 覆盖度评估 → 继续或停止
  → 阶段5: merged-papers.yaml + 下载页面
```

```bash
# 奠基性检索
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.foundational_search_pipeline \
  --topic-dir topics/<选题>

# 一般检索
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题> --iteration <N>

# 合并与下载
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题>/planning
```

## 输入依赖

| 文件 | 快速 | 定向 | 系统 |
|------|------|------|------|
| `exploration/idea-log.md` | - | 推荐 | 必须 |
| `exploration/research-proposal.md` | - | 推荐 | 推荐 |
| `planning/foundational-resources.md` | - | - | 必须 |
| `planning/search-summary-v*.md` | - | 推荐 | 必须 |
| 用户指定的检索需求 | 必须 | 必须 | - |

## 参考文档

### 灵活检索
- **快速/定向检索详解**：[references/flexible-search.md](references/flexible-search.md)

### 系统检索各阶段
| 阶段 | 文档 |
|------|------|
| 总览 | [00-workflow-overview.md](references/steps/00-workflow-overview.md) |
| 阶段0 奠基性资源 | [00-foundational-resources.md](references/steps/00-foundational-resources.md) |
| 阶段1 奠基性检索 | [01-foundational-search.md](references/steps/01-foundational-search.md) |
| 阶段2 检索策略 | [02-retrieval-strategy.md](references/steps/02-retrieval-strategy.md) |
| 阶段3 检索执行 | [03-search-pipeline.md](references/steps/03-search-pipeline.md) |
| 阶段4 覆盖度决策 | [06-optimization-decision.md](references/steps/06-optimization-decision.md) |
| 阶段5 合并下载 | [07-merge-download.md](references/steps/07-merge-download.md) |
| 迭代目录管理 | [08-iteration-management.md](references/steps/08-iteration-management.md) |

### 补充文档
- **检索式模板**：[references/retrieval-strategies.md](references/retrieval-strategies.md)
- **总结结构**：[references/summary-structure.md](references/summary-structure.md)
- **论文管理**：[references/paper-management.md](references/paper-management.md)
- **环境准备**：[references/steps/01-environment-setup.md](references/steps/01-environment-setup.md)

## 全局素材库感知

检索前先感知 organized/ 全局素材库，避免重复检索已有论文。

### 启动检查

1. **检查 `library-prior.yaml`** 是否存在于 `planning/`
2. 存在 → 做被动 **freshness 警告**：
   ```bash
   PYTHONPATH=.claude/skills uv run python -m shared.scripts.check_prior_freshness topics/<选题>
   ```
3. 不存在 → **lazy fallback**：
   - 有 topic 目录（inferred 模式）：Claude 从 research-proposal/idea-log 生成 fingerprint，运行 build_library_prior
   - 无 topic 目录（minimal 模式）：从检索词生成临时 fingerprint，运行 build_library_prior（不持久化）

### 检索策略注入

- 读 `library-prior.yaml` 的 **coverage_assessment** → `candidate_gap` 的概念优先检索
- 读 **identity_index**（通过 search-context.json）→ 检索结果按 doi/arxiv_id/normalized_title 去重
- 读 **import_candidates** → 这些论文已在 materials/ 中，无需再检索

### rebuild_search_context

organized/ 数据变更后重建索引：
```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.rebuild_search_context
```

## 本地素材感知

检索流程自动感知选题目录下 `materials/` 中已有的论文，避免重复检索和重复入库。

### 自动构建素材索引

系统检索启动前，先构建选题级素材索引：

```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.build_materials_index topics/<选题>
```

输出 `planning/materials-index.json`，包含：
- `paper_keys`: 多维度身份键映射（doi/arxiv/normalized_title → bibkey）
- `entries`: 论文列表（标题、DOI、arXiv ID、评级）
- `grade_counts`: 按 P0/P1/P2/P3 分组计数

### 检索任务生成感知

`tasks_generator` 读取 `materials-index.json`，将已有素材按 grade 分组注入 LLM prompt：
- system prompt 添加「已有素材感知」指令，明确禁止生成重复查询
- user prompt 注入 `## 已有素材（N 篇，无需重复检索）` 摘要（每 grade 最多 30 篇标题）

### 合并阶段去重标记

`merge_search_results` 读取 `materials-index.json`，与已有素材按 paper_key 去重：
- 匹配到的论文标记 `"dedup_source": "materials"` 但仍保留
- 输出摘要新增 `"materials_dedup": N` 计数

### 优雅降级

- `materials-index.json` 不存在时，tasks_generator 跳过素材注入，merge_search_results 跳过去重
- `materials/` 目录不存在时，`build_materials_index` 输出空索引

## 运行规则

- 英文检索源对接 OpenAlex，中间文件可能保留 `semanticscholar_*.yaml` 历史命名
- 一般检索自动过滤 P2/P3，仅保留 P0/P1
- 合并阶段增量更新 `merged-papers.yaml`，按 DOI/arXiv/标题去重
- 环境变量：`.env` 中需配置 `DEEPSEEK_API_KEY`
