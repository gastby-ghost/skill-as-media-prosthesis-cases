# 阶段5: 合并与下载

## 目标

在停止迭代后，把 `planning/temp/` 下保留的高质量论文合并为单一 `merged-papers.yaml`，并生成交互式下载页面 `merged-papers-download.html`。

## 步骤1: 合并检索结果

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题名称>/planning
```

### 默认行为

- 扫描 `planning/temp/foundational/*.yaml`
- 扫描 `planning/temp/iter-*/*.yaml`
- 只合并 P0/P1 论文
- 如果已有 `planning/merged-papers.yaml`，先读取它，再做增量更新
- 使用 DOI / arXiv ID / 标题去重
- 冲突时保留更高等级或信息更完整的记录
- 输出统一为列表格式的 `planning/merged-papers.yaml`

### 常用参数

| 参数 | 作用 |
|------|------|
| `--output <path>` | 指定输出文件 |
| `--no-existing` | 忽略已有 `merged-papers.yaml`，只根据 `temp/` 重建 |
| `--include-low-grade` | 同时保留 P2/P3 |

## 步骤2: 审查合并结果

建议人工检查：

- 总论文数是否合理
- P0/P1 分布是否符合预期
- 是否仍有明显重复标题
- 是否保留了手工补充的 richer metadata 条目

## 步骤3: 生成下载 HTML

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
  -i topics/<选题名称>/planning/merged-papers.yaml
```

默认输出：

- `topics/<选题名称>/planning/merged-papers-download.html`

### 常用参数

| 参数 | 作用 |
|------|------|
| `-i, --input` | 输入 YAML 文件 |
| `-o, --output` | 指定 HTML 输出路径 |

## HTML 页面能力

- 实时显示总论文数、已下载数、下载进度
- 按等级筛选论文
- 点击下载后自动记录已下载状态
- 一键标记全部已下载
- 一键重置状态
- 导出已下载论文列表

## 链接规则

- CNKI 论文使用原始详情页链接
- `semanticscholar.org/paper/...` 自动补 `?format=pdf`
- 无链接条目会显示为不可点击状态
