---
name: paper-pipeline
description: 论文处理与文献分析统一流水线。统一入口 shared.scripts.paper_pipeline 一站式运行 A+B：PDF→结构化素材(content.md/summary.md/metadata.md)→参考卡片(reference.md)+文献对话(6种文档)。支持选题模式和独立模式，A 完成后自动进入 B。旧入口 process/reference_library 仍可用于单独调试。触发：整理论文 [yaml] [pdf]、@topics/{topic}/materials、@articles/xxx、@reference-library {topic_path}。依赖 shared/scripts/paper_pipeline。输出供 knowledge-river、materials-organizer、arguments-generator 使用。
---

# 论文处理与文献分析流水线

## 统一入口（推荐）

```bash
# 选题模式：自动推断路径，A+B 一站式
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"

# 仅阶段 A（论文处理）
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml" --stage-a-only

# 仅阶段 B（文献分析）
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --topic-path topics/{选题} --stage-b-only

# 独立模式（无需选题）
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --pdf-folder ./articles/ --output ./materials/ --stage-a-only
```

## 流水线概览

```
阶段 A: PDF → 结构化素材（stream 引擎，单篇推进）
  Stage 0:   扫描 PDF → materials/{NNN}/
  Stage 0.5: arXiv 去重
  Stage 1:   PDF → content.md（MinerU）
  Stage 2:   元数据提取（YAML + Markdown）
  Stage 3:   匹配 + 统一重命名
  Stage 4:   结构验证
  Stage 5:   DeepSeek 生成 summary.md
      │
      ▼ （A 完成后自动进入 B）
      │
阶段 B: 素材 → 参考卡片 + 文献对话
  步骤 1:   content.md → reference.md（素材卡片）
  步骤 2:   筛选清理（curation=remove → 删除 + 黑名单）
  步骤 2.5: 翻译非中文论文（→ content_zh.md）
  步骤 3:   reference.md × N → 窗口并行 → 6种文献对话文档
```

**注意**：A 的 `stream` 是阶段 A 内部单篇推进，A 和 B 之间仍是串行（A 完整结束后 B 开始）。

## CLI 参数速查

| 参数 | 归属 | 说明 |
|------|------|------|
| `--pdf-folder` | A | PDF 文件夹路径 |
| `--yaml` | A | merged-papers.yaml 路径（自动推断 --output 和 --topic-path） |
| `--output` | A | 输出 materials/ 目录（可从 --yaml 自动推断） |
| `--force` | A | 强制重新处理 |
| `--keep-low-grade` | A | 保留低评级论文（P2/P3） |
| `--research-context` | A | 研究背景描述 |
| `--skip-unmatched` | A | 跳过未匹配论文 |
| `--engine stream\|batch` | A | 执行引擎（默认 stream） |
| `--stage-a-only` | 通用 | 仅运行阶段 A |
| `--stage-b-only` | 通用 | 仅运行阶段 B |
| `--topic-path` | B | 选题目录路径（可从 --yaml/--output 推断） |
| `--cards-only` | B | 仅生成素材卡片 |
| `--dialogue-only` | B | 仅生成文献对话（需已有卡片） |
| `--full` | B | 强制全量生成 |
| `--no-curate` | B | 跳过筛选清理（翻译仍正常执行） |

## 中断恢复

默认启用断点恢复。运行到一半被中断后，重新执行同一条命令即可：

- 已有 `content.md` 且 marker 匹配 → 跳过 MinerU
- 已有 `summary.md` 且 marker 匹配 → 跳过摘要生成
- 已有 `.source-pdf.json` → 复用材料目录

```bash
# ⚠️ 不要加 --force（会重做所有阶段）
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"
```

## 辅助命令

| 命令 | 用途 |
|------|------|
| `uv run python -m shared.scripts.process_repair --materials X --pdf-folder Y` | 审计/修复 materials 目录 |
| `uv run python -m shared.scripts.regenerate_summaries --materials X` | 补充生成摘要 |
| `uv run python -m shared.scripts.curate_papers topics/X --dry-run` | 预览筛选报告 |
| `uv run python -m shared.scripts.curate_papers topics/X --restore <key>` | 恢复被移除论文 |
| `uv run python -m shared.scripts.translate_content topics/X --dry-run` | 预览翻译报告 |
| `uv run python -m shared.scripts.reintegrate_dialogue topics/X --dry-run` | 检测窗口文件 |
| `uv run python -m shared.scripts.sync_materials_to_yaml --materials X --yaml Y` | 同步 materials 到 YAML |

## 兼容/调试入口（旧）

旧入口仍可用于单独调试阶段 A 或 B：

```bash
# 单独阶段 A
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"

# 单独阶段 B
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.reference_library topics/{选题}
```

阶段 A/B 内部机制详见 [references/paper-processing.md](references/paper-processing.md) 和 [references/reference-library.md](references/reference-library.md)。

## 输出结构

```
topics/{topic}/
├── materials/{NNN}_Author_Year_Title/
│   ├── content.md       # [A→B]
│   ├── content_zh.md    # [B: 非中文论文翻译]
│   ├── summary.md       # [A]
│   ├── metadata.md      # [A]
│   ├── reference.bib    # [A]
│   └── reference.md     # [B: 素材卡片]
├── planning/
│   └── rejected-papers.yaml  # [B: 黑名单]
├── literature/
│   ├── windows/                  # 中间结果
│   ├── literature-matrix.md      # [B: 文献矩阵]
│   ├── research-gap.md           # [B: 研究空白]
│   ├── conversation-position.md  # [B: 对话定位]
│   ├── methodology-landscape.md  # [B: 方法论全景]
│   ├── theoretical-framework.md  # [B: 理论框架]
│   └── reading-guide.md          # [B: 阅读导航]
```

## 环境配置

| 变量 | 用途 | 必填 |
|------|------|------|
| `DEEPSEEK_API_KEY` | DeepSeek API | 是 |
| `DEEPSEEK_API_BASE` | API 地址 | 否 (默认 https://api.deepseek.com/v1) |
| `DEEPSEEK_MODEL` | 模型名 | 否 (默认 deepseek-reasoner) |

## 相关 Skills

- **上游**: search-planner (提供 merged-papers.yaml)
- **下游**: knowledge-river, materials-organizer, arguments-generator

## Troubleshooting

| 问题 | 解决方案 |
|------|----------|
| stream 引擎报错 | 使用 `--engine batch` 回退 |
| 中断后恢复 | 重新执行同一条命令（默认开启恢复） |
| 编号错配/目录异常 | 运行 `process_repair` 审计，再 `--apply` |
| 状态文件损坏 | 删除 `{output}/logs/paper-pipeline-state.sqlite` |
| 单篇论文失败 | 不影响其他论文，查看 `{output}/logs/` |
