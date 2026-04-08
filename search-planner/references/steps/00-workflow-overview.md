# 工作流总览

## 当前可验证的阶段

| 阶段 | 目标 | 主要执行者 | 主要产物 |
|------|------|------------|----------|
| 0 | 识别奠基性资源 | 模型 | `planning/foundational-resources.md` |
| 1 | 奠基性检索 | `shared.scripts.foundational_search_pipeline` | `planning/foundational-summary.md` |
| 2 | 生成一般检索策略 | 模型 | `planning/search-strategy-v{N}.md` |
| 3 | 执行一般检索与总结 | `shared.scripts.search_pipeline` | `planning/search-summary-v{N}.md` |
| 4 | 读取总结并决定是否继续 | 模型 | 继续 / 停止 |
| 5 | 合并结果并生成下载页 | `scripts/merge_search_results.py` + `scripts/paper_downloader.py` | `merged-papers.yaml` + `merged-papers-download.html` |

## 主流程

```text
idea-log.md (+ research-proposal.md 如可用)
  -> 阶段0: foundational-resources.md
  -> 阶段1: foundational-summary.md + temp/foundational/*.yaml
  -> 阶段2: search-strategy-vN.md
  -> 阶段3: temp/iter-N/*.yaml + search-summary-vN.md
  -> 阶段4: 继续 or 停止
  -> 阶段5: merged-papers.yaml + merged-papers-download.html
```

## 标准命令

在仓库根目录执行：

```bash
export PYTHONPATH=.claude/skills
```

### 奠基性检索

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.foundational_search_pipeline \
  --topic-dir topics/<选题名称>
```

### 一般检索

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题名称> \
  --iteration <N>
```

### 合并与下载

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题名称>/planning

PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
  -i topics/<选题名称>/planning/merged-papers.yaml
```

## 决策点

### 什么时候回到阶段2

满足任一条件即可继续迭代：

- `search-summary-v{N}.md` 判定存在 2 个以上薄弱维度
- Theory 或 Object 维度仍明显不足
- 当前轮次只补到了局部主题，未形成完整覆盖

### 什么时候停止并进入阶段5

通常同时满足以下条件才停止：

- TOMT 四个维度基本达到充分覆盖
- 新增高质量论文增速明显下降
- 剩余缺口属于新兴议题或检索范围外边角问题

## 默认读取顺序

1. `00-foundational-resources.md`
2. `01-foundational-search.md`
3. `02-retrieval-strategy.md`
4. `03-search-pipeline.md`
5. `06-optimization-decision.md`
6. `07-merge-download.md`
7. `08-iteration-management.md`
