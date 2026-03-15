# 迭代目录管理

## 目录约定

每一轮一般检索都写入独立目录：

```text
planning/
  temp/
    foundational/
      search_tasks.json
      *.yaml
      logs/
    iter-1/
      search_tasks.json
      *.yaml
      logs/
    iter-2/
      search_tasks.json
      *.yaml
      logs/
  merged-papers.yaml
  merged-papers-download.html
```

## 命名约定

- 检索策略：`search-strategy-v{N}.md`
- 检索总结：`search-summary-v{N}.md`
- 中间任务：`temp/iter-{N}/search_tasks.json`
- 奠基性总结：`foundational-summary.md`
- 最终合并：`merged-papers.yaml`
- 下载页面：`merged-papers-download.html`

## 管理原则

- 不覆盖旧轮次结果，始终新建 `iter-{N}`
- 回看历史时优先比较 `search-summary-v{N}.md`，再下钻到对应 `temp/iter-{N}/`
- 只有在明确知道自己在做什么时才使用 `--skip-*` 参数复用旧中间文件
- 合并阶段默认把已有 `merged-papers.yaml` 当作增量基础，因此人工补充条目不会被轻易丢掉

## 什么时候重建而不是增量更新

出现以下情况时，建议在阶段5使用 `--no-existing`：

- 现有 `merged-papers.yaml` 明显积累了大量重复条目
- 你想只基于当前 `temp/` 重新生成一份干净结果
- 旧文件混入了与当前检索主题无关的人工补充内容
