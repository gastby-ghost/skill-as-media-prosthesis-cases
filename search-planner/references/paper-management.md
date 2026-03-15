# 论文整理与下载补充说明

## 1. `merge_search_results.py` 的定位

该脚本负责把搜索阶段保留的高质量论文整理成后续流程可消费的 `merged-papers.yaml`。

它解决三个问题：

- 把 foundational 和多个 `iter-*` 轮次合并到一个文件
- 与已有 `merged-papers.yaml` 做增量合并，保留手工补充内容
- 消除重复论文，避免下游处理和下载重复劳动

## 2. `paper_downloader.py` 的定位

该脚本把 `merged-papers.yaml` 转成一个单文件 HTML 页面，适合手工下载 PDF。

输出页面具备：

- 进度统计
- 等级筛选
- 下载状态持久化
- 已下载列表导出

## 3. 推荐用法

```bash
PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
  --planning-dir topics/<选题名称>/planning

PYTHONPATH=.claude/skills \
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
  -i topics/<选题名称>/planning/merged-papers.yaml
```

## 4. 与下游流程的关系

- `paper-initializer` 优先消费 `planning/merged-papers.yaml`
- 因此阶段5的输出格式应该尽量稳定，优先保持“顶层是论文列表”
- 如果你手工修改了 `merged-papers.yaml`，下次合并时默认会把它当作增量基础继续保留
