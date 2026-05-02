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

无需策略文档，Claude 描述检索方向后由 `tasks_generator` 统一经 AI 生成结构化任务。

1. Claude 描述检索方向（如"找几篇关于算法推荐与信息茧房的论文，中英文各半"）
2. 调用 `tasks_generator.quick` 模式生成 `search_tasks.json`（保存在 `planning/temp/iter-{N}/`，建议编号 50+）
3. 执行检索 + AI 分级分析：

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题> --iteration <N>
```

4. ⚠️ **必须合并结果**（`search_pipeline` 不自动执行此步）：

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题>/planning
```

跳过此步 → `merged-papers.yaml` 和 `merged-papers-download.html` 不会更新，检索结果无法被下游消费。

生成原则：二元限定（≤2概念组合），中英各半，任务数 2-6。详见 [灵活检索指南](references/flexible-search.md)。

## 定向检索

在选题框架下，针对用户指定的方向/维度/方法检索。

1. 读取选题上下文（**concept-boundary-ledger**、research-proposal、已有检索总结）
2. 从 ledger 提取与检索方向相关的承重概念，获取 synonyms/nearby_concepts/exclusion_zone/search_notes
3. 写针对性检索策略 `planning/search-strategy-v{N}.md`（迭代编号建议 10-49）
4. 执行检索 + AI 分级分析：

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题> --iteration <N>
```

策略文件只需**检索目标**和**检索任务**，不需要完整 TOMT 分析。详见 [灵活检索指南](references/flexible-search.md)。

5. ⚠️ **必须合并结果**（`search_pipeline` 不自动执行此步）：

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题>/planning
```

跳过此步 → `merged-papers.yaml` 和 `merged-papers-download.html` 不会更新，检索结果无法被下游消费。

6. **必须回写 ledger**（同上方的"回写 concept-boundary-ledger"规则）。

## 系统检索

完整的 6 阶段迭代检索，追求 TOMT 全维度覆盖。

```
阶段0: foundational-resources.md
  → 阶段0.5: 消费 concept-boundary-ledger（提取检索指令注入策略）
  → 阶段1: 奠基性检索（foundational_search_pipeline）
  → 阶段2: search-strategy-v{N}.md（检索指令来自 ledger）
  → 阶段3: 检索 + 分析（search_pipeline）
  → 阶段3.5: 回写 concept-boundary-ledger（检索发现同步到账本）
  → 阶段4: 覆盖度评估 → 继续或停止
  → 阶段5: merged-papers.yaml + 下载页面
```

### 消费 concept-boundary-ledger（阶段0.5 + 阶段2）

在写检索策略前，**必须**读取 `concept-boundary-ledger.md`，对每个承重概念提取：

1. **检索式变体**：从 `synonyms` 和 `nearby_concepts` 生成 CNKI/OpenAlex 的多组检索式
2. **排除项**：从 `exclusion_zone` 直接写入策略文件的"排除主题"
3. **跨学科方向**：从 `cross_discipline_mapping` 生成跨库检索任务
4. **检索精度**：`provisional` 概念 → 多术语广撒网；`calibrated` 概念 → 精确检索
5. **已积累的搜索经验**：从 `search_notes` 复用已验证的有效术语，避开已验证的无效术语

### 回写 concept-boundary-ledger（阶段3.5）

每轮检索完成后，**必须**将检索发现回写到 ledger 中对应承重概念的条目：

| 回写内容 | ledger 字段 | 说明 |
|----------|------------|------|
| 学术数据库中实际出现的术语 | `synonyms` | 补充检索中发现的、账本中未记录的术语形式 |
| 有效术语组合 | `search_notes` | 标注哪些术语组合在哪个数据库中 yield 好 |
| 确认的无效方向 | `search_notes` | 标注已尝试但无产出的术语组合，避免后续重复 |
| 频繁出现的近邻概念 | `nearby_concepts` | 确认或调整已有近邻概念 |
| 概念状态推进 | `status` | `provisional` → `search-informed`（检索消歧完成） |

回写是 search-planner 完成检索后的**必须步骤**（快速检索除外），不是可选操作。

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
| `exploration/concept-boundary-ledger.md` | - | **必须** | **必须** |
| `exploration/research-proposal.md` | - | 推荐 | 推荐 |
| `planning/foundational-resources.md` | - | - | 必须 |
| `planning/search-summary-v*.md` | - | 推荐 | 必须 |
| 用户指定的检索需求 | 必须 | 必须 | - |

### 为什么检索必须消费 concept-boundary-ledger

concept-boundary-ledger 是 topic-explorer 和 search-planner 之间的**双向接口**：

| 账本字段 | 检索用途 |
|----------|----------|
| `synonyms`（每个承重概念） | 生成 CNKI/OpenAlex 检索式变体 |
| `nearby_concepts` | 构造排除项，防止检索结果被近邻概念污染 |
| `exclusion_zone` | 直接写入策略文件的"排除主题" |
| `cross_discipline_mapping` | 生成跨学科检索方向 |
| `status`（provisional/calibrated/finalized） | provisional → 广撒网多术语试探；calibrated → 精确检索 |
| `grey_zone` | 标记检索时需要试探不同术语组合的区域 |
| `search_notes` | 上一轮积累的有效/无效术语映射（如果选题已迭代） |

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

## 降级策略

### concept-boundary-ledger 不存在时

如果选题的 `exploration/concept-boundary-ledger.md` 不存在（旧版选题或未完成阶段1）：

| 模式 | 处理 |
|------|------|
| 快速检索 | 不受影响（快速检索不依赖 ledger） |
| 定向检索 | 发出明确告知："该选题缺少 concept-boundary-ledger.md，检索将无法消费概念边界信息。建议先通过 topic-explorer 的阶段1补充账本。" → 用户确认后继续（按旧行为运行，从 research-proposal/idea-log 推导检索式） |
| 系统检索 | 同定向检索的告知逻辑。但在首轮（epoch-1）运行时，阶段1的探索刚完成、账本未建立是合理的 → 检测到 `archive/epoch-*` 存在而账本缺失时，警告级别提高："选题已迭代但缺少概念边界账本，检索策略将缺少搜索经验继承。" |

### ledger 存在但 search_notes 为空

这是正常情况——说明该选题尚未经历过检索（首轮阶段2），或之前的检索未回写。按首轮检索行为执行，不警告。

## 已有项目迁移

本次优化不改变任何文件格式或目录结构。已有项目的迁移是**行为层面的自动过渡**：

### 场景 A：对已有项目做新检索（定向或系统）

下次 search-planner 被调用时，自动按新规则执行——读 ledger、回写 ledger。如果 ledger 的概念条目缺少 search_notes（因为此前未回写过），按首轮检索处理——从概念定义推导检索式，检索完成后正常回写。**用户无需做任何事。**

### 场景 B：对已有项目做迭代选题（topic-explorer 触发）

`迭代选题` 压缩阶段会从旧的 `planning/` 中提取搜索经验 → 写入 `iteration-brief.md` 的"检索经验"部分 → 阶段1 写新 ledger 时强制注入（按 09-iteration.md 的 ⚠️ 指令）。**搜索经验不会丢失，且在新一轮中自动继承。** 详见 topic-explorer 的 `references/09-iteration.md`。

### 场景 C：旧项目缺少 concept-boundary-ledger

按上方"降级策略"处理。用户可选择先补充账本（通过 topic-explorer 的阶段1），或跳过警告继续检索。

### 不需要的操作

- ❌ 不需要重建 `merged-papers.yaml`
- ❌ 不需要手动迁移 `planning/` 中的旧文件
- ❌ 不需要运行任何迁移脚本
- ✅ 唯一可能需要的：如果选题缺少 `concept-boundary-ledger.md`，建议先运行 topic-explorer 的阶段1补充

## 运行规则

- 英文检索源对接 OpenAlex，中间文件可能保留 `semanticscholar_*.yaml` 历史命名
- 一般检索自动过滤 P2/P3，仅保留 P0/P1
- 合并阶段增量更新 `merged-papers.yaml`，按 DOI/arXiv/标题去重
- 环境变量：`.env` 中需配置 `DEEPSEEK_API_KEY`

## 评级输出格式

每篇论文经 AI 评级后输出以下字段（存储在 YAML 中）：

| 字段 | 必填 | 说明 |
|------|------|------|
| `grade` | 全部 | P0(核心)/P1(重要)/P2(边缘-过滤)/P3(无贡献-过滤) |
| `relevance` | 全部 | high/medium/low/none |
| `contribution_type` | 全部 | theory/method/empirical/review/other |
| `core_insight` | 全部 | 一句话核心洞见（具体概念/机制/方法/发现） |
| `connection_point` | P0/P1 | 连接类型+具体描述："[理论支撑/方法借鉴/实证对照/批判对象/类比桥接] 论文的[洞见]→框架的[部分]" |
| `challenge` | P0/P1 | 论文对项目假设的潜在挑战或反驳方向（无可为空） |
| `reason` | 全部 | 评估理由（80-150字） |

P0/P1 论文保留全部字段；P2/P3 论文被过滤删除，不进入 merged-papers.yaml。
