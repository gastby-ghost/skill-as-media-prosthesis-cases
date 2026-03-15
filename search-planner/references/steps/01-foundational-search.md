# 阶段1: 奠基性检索

## 目标

把 `planning/foundational-resources.md` 中列出的奠基性论文，转成带 DOI、摘要、年份等信息的结构化结果。

## 入口脚本

```bash
PYTHONPATH=.claude/skills \
uv run python -m shared.scripts.foundational_search_pipeline \
  --topic-dir topics/<选题名称>
```

## 主要输入

- `topics/<选题>/planning/foundational-resources.md`

## 主要输出

- `topics/<选题>/planning/foundational-summary.md`
- `topics/<选题>/planning/temp/foundational/search_tasks.json`
- `topics/<选题>/planning/temp/foundational/*.yaml`

## 常用参数

| 参数 | 作用 |
|------|------|
| `--skip-generate` | 已有 `search_tasks.json` 时跳过任务生成 |
| `--skip-search` | 已有 YAML 结果时跳过检索 |
| `--skip-analysis` | 跳过分级分析 |
| `--skip-summary` | 跳过 `foundational-summary.md` 生成 |
| `--timeout <秒>` | 拉长检索超时 |

## 检索逻辑

- 中文与英文源并行执行
- 检索策略以“标题/作者的高精度匹配”为主
- 分析阶段仍会做质量判断，但目标是保留可信的奠基性候选，而不是做大规模主题发现

## 与一般检索的区别

| 维度 | 奠基性检索 | 一般检索 |
|------|------------|----------|
| 目的 | 补齐已知经典的元数据 | 发现新的高质量论文 |
| 输入 | `foundational-resources.md` | `search-strategy-v{N}.md` |
| 输出总结 | `foundational-summary.md` | `search-summary-v{N}.md` |
| 迭代性 | 通常只跑一次 | 可多轮 |
