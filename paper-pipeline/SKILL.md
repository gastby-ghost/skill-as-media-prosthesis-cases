---
name: paper-pipeline
description: 论文处理与文献分析统一流水线。阶段A: PDF→结构化素材(content.md/summary.md/metadata.md)。阶段B: 素材→参考卡片(reference.md)+文献对话(文献矩阵/研究空白/对话定位/方法论全景/理论框架)。支持选题模式和独立模式。触发：整理论文 [yaml] [pdf]、@topics/{topic}/materials、@articles/xxx、@reference-library {topic_path}。依赖 shared/scripts/{process,reference_library,reintegrate_dialogue,sync_materials_to_yaml}。输出供 knowledge-river、materials-organizer、arguments-generator 使用。
---

# 论文处理与文献分析流水线

## 两阶段概览

| 阶段 | 入口 | 输入 → 输出 | 详情 |
|------|------|-------------|------|
| A: 论文处理 | `shared.scripts.process` | PDF → content.md, summary.md, metadata.md | [references/paper-processing.md](references/paper-processing.md) |
| B: 文献分析 | `shared.scripts.reference_library` | content.md → reference.md, literature/* | [references/reference-library.md](references/reference-library.md) |

## 阶段A: 论文处理

**默认引擎**: `stream`（流水线模式，单篇完成后立即进入下游阶段）
**回退引擎**: `--engine batch`（阶段式批处理，保留兼容）

### 独立模式（无需选题）
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder ./articles/某文件夹/ --output ./articles/某文件夹/materials/
# --engine batch   使用旧批处理引擎（如遇问题可回退）
# --resume         从中断处恢复
# --state-file     指定状态文件路径
```

### 选题模式（自动推断 --output）
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"
# --output 自动推断为 topics/{选题}/materials/
```

### 补充生成摘要
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.regenerate_summaries \
  --materials "topics/{选题}/materials/" --dry-run  # 检查
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.regenerate_summaries \
  --materials "topics/{选题}/materials/" --force     # 强制重新生成
```

## 阶段B: 文献分析

### 素材卡片 + 筛选 + 文献对话（推荐）
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.reference_library topics/{选题}
# --cards-only     只生成素材卡片（跳过筛选和对话）
# --dialogue-only  只生成文献对话（前提：卡片已存在）
# --full           强制全量重新生成
# --no-curate      跳过筛选清理步骤
# 注：筛选后自动翻译保留的非中文论文（Step 2.5）
```

### 独立筛选（重评估/恢复）
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.curate_papers topics/{选题}
# --dry-run         只输出评估报告，不实际清理
# --force           重新评估所有论文（包括已评估的）
# --restore <key>   从黑名单恢复指定论文
# --list-rejected   显示当前黑名单
```

### 翻译非中文论文
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.translate_content topics/{选题}
# --material <path>   翻译指定单篇论文
# --force             强制重新翻译（即使 content_zh.md 已存在）
# --dry-run           预览哪些论文会被翻译
```

### 重新整合（复用已有窗口文件）
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.reintegrate_dialogue topics/{选题}
# --doc-type literature_matrix  只整合指定文档类型
# --dry-run                     只检测窗口文件
```

## 辅助命令

| 命令 | 用途 |
|------|------|
| `PYTHONPATH=".claude/skills" uv run python -m shared.scripts.sync_materials_to_yaml --materials X --yaml Y` | 同步 materials/ 回 merged-papers.yaml |
| `PYTHONPATH=".claude/skills" uv run python -m shared.scripts.curate_papers topics/{选题} --dry-run` | 预览筛选报告 |
| `PYTHONPATH=".claude/skills" uv run python -m shared.scripts.curate_papers topics/{选题} --restore <key>` | 恢复被移除论文 |
| `PYTHONPATH=".claude/skills" uv run python -m shared.scripts.translate_content topics/{选题} --dry-run` | 预览翻译报告 |
| `PYTHONPATH=".claude/skills" uv run python -m shared.scripts.translate_content topics/{选题} --material <path>` | 翻译指定论文 |

## 输出结构

```
topics/{topic}/
├── materials/{NNN}_Author_Year_Title/
│   ├── content.md       # [A输出→B输入]
│   ├── content_zh.md    # [B输出: 非中文论文翻译（仅非中文论文）]
│   ├── summary.md       # [A输出]
│   ├── metadata.md      # [A输出]
│   ├── reference.bib    # [A输出]
│   └── reference.md     # [B输出: 素材卡片（含研究价值判定）]
├── planning/
│   └── rejected-papers.yaml  # [B输出: 被移除论文黑名单]
├── literature/
│   ├── windows/                  # 中间结果
│   ├── literature-matrix.md      # [B输出: 文献矩阵]
│   ├── research-gap.md           # [B输出: 研究空白]
│   ├── conversation-position.md  # [B输出: 对话定位]
│   ├── methodology-landscape.md  # [B输出: 方法论全景]
│   ├── theoretical-framework.md  # [B输出: 理论框架]
│   └── reading-guide.md          # [B输出: 阅读导航]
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
| stream 引擎报错 | 使用 `--engine batch` 回退到批处理模式 |
| 中断后恢复 | 使用 `--resume` 参数，以文件产物为准修复状态 |
| 状态文件损坏 | 删除 `{output}/logs/paper-pipeline-state.sqlite`，重新运行 |
| 单篇论文失败 | 不影响其他论文，查看 `{output}/logs/` 下的日志 |
| 想查看进度 | 查看状态文件：`sqlite3 {output}/logs/paper-pipeline-state.sqlite "SELECT paper_id, status FROM papers"` |
