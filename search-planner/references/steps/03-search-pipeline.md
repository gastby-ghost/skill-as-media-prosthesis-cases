# 阶段3: 一般检索执行

## 入口脚本

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题名称> \
  --iteration <N>
```

## 前置条件

- `planning/search-strategy-v{N}.md` 已存在
- `.env` 中已配置 `DEEPSEEK_API_KEY`
- Playwright 与 shared 依赖已安装

## 这一步会做什么

1. 从 `search-strategy-v{N}.md` 自动生成 `search_tasks.json`
2. 并行执行 CNKI + OpenAlex 检索
3. 对结果做分级分析，只保留 P0/P1
4. 生成 `search-summary-v{N}.md`

## 主要输出

- `planning/temp/iter-{N}/search_tasks.json`
- `planning/temp/iter-{N}/*.yaml`
- `planning/temp/iter-{N}/logs/*.log`
- `planning/search-summary-v{N}.md`

## 常用参数

| 参数 | 作用 |
|------|------|
| `--cnki-workers <N>` | CNKI 并发浏览器数，建议 2-4 |
| `--s2-concurrency <N>` | 英文源并发数，参数名沿用旧名，但当前实现对接 OpenAlex |
| `--concurrency <N>` | 分析阶段并发数 |
| `--timeout <秒>` | 整体检索超时 |
| `--skip-tasks-generation` | 跳过任务生成，直接复用现有 `search_tasks.json` |
| `--skip-search` | 跳过检索 |
| `--skip-analysis` | 跳过分级 |
| `--skip-summary` | 跳过总结 |

## 常见场景

### 只重跑总结

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题名称> \
  --iteration <N> \
  --skip-tasks-generation --skip-search --skip-analysis
```

### 延长超时

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.search_pipeline \
  --topic-dir topics/<选题名称> \
  --iteration <N> \
  --timeout 1800
```
