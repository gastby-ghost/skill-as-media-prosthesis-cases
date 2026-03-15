---
name: search-planner
description: 为 `topics/<选题>` 执行迭代式学术检索规划与检索执行：识别奠基性资源、生成 `search-strategy-v{N}.md`，调用 `shared.scripts.foundational_search_pipeline` / `shared.scripts.search_pipeline` 产出检索结果，并用 `scripts/merge_search_results.py` / `scripts/paper_downloader.py` 生成 `merged-papers.yaml` 与下载页面。适用于 `检索执行 @topics/<选题>` 或基于 `deepening-proposal-v{N}.md` 的深化检索。
---

# Search Planner

用于研究选题的系统性文献检索，覆盖五个可验证阶段：

1. 识别奠基性资源
2. 运行奠基性检索
3. 生成一般检索策略
4. 运行迭代检索并读取覆盖度总结
5. 合并保留论文并生成下载页面

## 触发方式

```text
检索执行 @topics/<选题名称>
检索执行 @topics/<选题名称>/exploration/deepening-proposal-vN.md
```

## 快速开始

假设在仓库根目录执行，统一使用：

```bash
export PYTHONPATH=.claude/skills
```

### 阶段0: 生成 `foundational-resources.md`

如果 `topics/<选题>/planning/foundational-resources.md` 不存在，先根据研究方案和想法日志手动生成。
具体格式见 `references/steps/00-foundational-resources.md`。

### 阶段1: 运行奠基性检索

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.foundational_search_pipeline \
  --topic-dir topics/<选题名称>
```

### 阶段2: 编写 `search-strategy-v{N}.md`

由模型直接生成或更新：

- 一般模式：围绕 `research-proposal.md` 和 `foundational-resources.md`
- 深化模式：额外读取最新的 `deepening-proposal-v{N}.md` 与历史 `search-summary-v*.md`

具体格式见 `references/steps/02-retrieval-strategy.md`。

### 阶段3: 运行一般检索

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题名称> \
  --iteration <N>
```

这一步会自动生成 `planning/temp/iter-<N>/search_tasks.json`，不需要在阶段2手动产出任务 JSON。

### 阶段4: 读取 `search-summary-v{N}.md` 决策

`search-summary-v{N}.md` 的当前标准结构是：

1. 检索结果统计
2. TOMT 维度分析
3. 薄弱维度与补充建议
4. 决策建议

如果建议继续迭代，生成 `search-strategy-v{N+1}.md` 并回到阶段3；如果建议停止，则进入阶段5。

### 阶段5: 生成 `merged-papers.yaml` 与下载页面

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题名称>/planning

PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
  -i topics/<选题名称>/planning/merged-papers.yaml
```

## 输入与输出

### 核心输入

- `topics/<选题>/exploration/research-proposal.md`
- `topics/<选题>/exploration/idea-log.md`
- `topics/<选题>/planning/foundational-resources.md`
- `topics/<选题>/planning/search-strategy-v{N}.md`
- 可选：`topics/<选题>/exploration/deepening-proposal-v{N}.md`

### 核心输出

- `topics/<选题>/planning/foundational-resources.md`
- `topics/<选题>/planning/foundational-summary.md`
- `topics/<选题>/planning/temp/foundational/*.yaml`
- `topics/<选题>/planning/search-strategy-v{N}.md`
- `topics/<选题>/planning/temp/iter-{N}/*.yaml`
- `topics/<选题>/planning/temp/iter-{N}/search_tasks.json`
- `topics/<选题>/planning/search-summary-v{N}.md`
- `topics/<选题>/planning/merged-papers.yaml`
- `topics/<选题>/planning/merged-papers-download.html`

## 运行规则

- 英文检索源当前实现对接 OpenAlex，但中间结果文件名仍可能保留 `semanticscholar_*.yaml` 的历史命名。
- 一般检索阶段会自动过滤掉 P2/P3，仅保留 P0/P1 到 YAML 输出。
- 覆盖度评估以 TOMT 为准；旧的“主要发现 / 研究空白”结构只属于历史产物。
- 阶段5会先读取已有 `merged-papers.yaml` 做增量合并，并按 DOI / arXiv / 标题去重，冲突时保留更高等级或信息更完整的记录。
- `paper_downloader.py` 会基于 `merged-papers.yaml` 生成可筛选、可标记、可导出的下载 HTML 页面。

## 按需加载的参考文档

- 全流程总览：`references/steps/00-workflow-overview.md`
- 阶段0 输出格式：`references/steps/00-foundational-resources.md`
- 环境准备：`references/steps/01-environment-setup.md`
- 奠基性检索：`references/steps/01-foundational-search.md`
- 检索策略写法：`references/steps/02-retrieval-strategy.md`
- 一般检索执行：`references/steps/03-search-pipeline.md`
- 迭代与停止判断：`references/steps/06-optimization-decision.md`
- 合并与下载：`references/steps/07-merge-download.md`
- 总结文件结构：`references/summary-structure.md`
- 迭代目录约定：`references/steps/08-iteration-management.md`
- 补充说明：`references/paper-management.md`

## 历史文档

以下目录仍然只作为历史参考：

- `references/old/*`
