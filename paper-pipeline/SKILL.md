---
name: paper-pipeline
description: 论文处理与文献分析统一流水线。统一入口 shared.scripts.paper_pipeline 一站式运行 4 Phase：PDF→结构化素材(content.md/metadata.md)→参考卡片(reference.md)→自动筛选→摘要(summary.md)+翻译(content_zh.md)→文献对话(6种文档)。支持选题模式和独立模式，自动检测增量。旧入口 process/reference_library 仍可用于单独调试。触发：整理论文 [yaml] [pdf]、@topics/{topic}/materials、@articles/xxx、@reference-library {topic_path}。依赖 shared/scripts/paper_pipeline。输出供 knowledge-river、materials-organizer 使用。
---

# 论文处理与文献分析流水线

## 统一入口（推荐）

```bash
# 选题模式：自动检测增量，全自动执行
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --topic-path topics/{选题}

# 单文件摄入（直入 topic materials/，Phase 1 + Phase 3）
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --topic-path topics/{选题} --pdf /path/to/book.pdf

# 独立模式（无选题上下文，Phase 1 + Phase 3）
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --pdf-folder ./articles/ --output ./materials/

# 提前终止
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --topic-path topics/{选题} --stop-at phase2
```

## 4 Phase 流水线

```
Phase 1: 论文摄入（无 LLM，单篇推进）
  PDF → content.md → metadata → match/rename → validate
  增量: 文件存在性（content.md + metadata.md + reference.bib）

Phase 2: 价值判定 + 素材拆解（per-paper LLM，单次调用）
  content.md + 选题上下文 → reference.md
  提示词: 先判定 curation=keep/remove，remove 立即终止
  增量: content.md hash + context hash

Phase 2.5: 自动筛选
  curation=remove → rejected-papers.yaml + 删除目录 + curation-log.yaml
  --no-curate 可跳过

Phase 3: 人类可读产物（per-paper LLM，parallel）
  3a: content.md → summary.md
  3b: 非中文 content.md → content_zh.md
  仅处理 curation=keep 论文

Phase 4: 跨论文整合（cross-paper LLM，最后执行）
  所有 curation=keep 且已生成 reference.md 的论文统一进入文献对话窗口
  相关性、用途和分析权重由 LLM 基于素材内容与项目上下文自行判断
  reference.md × N → 窗口 → 6 种文献对话文档

  ⚠️ 成本警告: Phase 4 没有增量模式——不论新增多少论文，只要 context_hash 或
  materials_hash 变化，就必须全量重跑。每次全量重跑 = N篇保留论文 × 窗口 × 6文件 =
  最昂贵的 LLM 调用。因此: (1) 调用方必须在全部 PDF 处理完成后才运行 Phase 4，
  (2) 不要在 Phase 4 之后追加新 PDF 再重跑——第一次 Phase 4 的成本就是浪费，
  (3) 如果你在中间插入新论文，Phase 1-3 的增量检测会正确跳过已处理论文(成本低)，
  但 Phase 4 会全量重跑(成本高)。

  ⚠️ Phase 4 重跑会覆盖 literature-citation-verifier 的修正，重跑后应重新验证引用。
```

## CLI 参数速查

| 参数 | Phase | 说明 |
|------|-------|------|
| `--topic-path` | 通用 | 选题目录路径（选题模式入口） |
| `--pdf` | 1 | 单文件 PDF 路径（直入 topic materials/ 或独立 output/） |
| `--pdf-folder` | 1 | PDF 文件夹路径（独立模式入口） |
| `--yaml` | 1 | merged-papers.yaml 路径（可从 topic-path 推断） |
| `--output` | 1 | 输出 materials/ 目录（可从 topic-path 推断） |
| `--force` | 通用 | 忽略 hash/文件存在，全量重跑 |
| `--no-curate` | 2.5 | 跳过自动筛选 |
| `--skip-translation` | 3 | 跳过翻译 |
| `--stop-at phase1\|phase2\|phase3` | 通用 | 提前终止（默认 phase4） |
| `--max-concurrent` | 1 | MinerU 并发数 |
| `--summary-model` | 3 | 摘要模型（默认 reasoner） |
| `--summary-concurrent` | 3 | 摘要并发数 |
| `--translation-model` | 3 | 翻译模型（默认 fast） |
| `--translation-concurrency` | 3 | 翻译并发数 |
| `--log-level` | 通用 | 日志级别 |

| `--stop-at` | 执行 | 等价旧参数 |
|------------|------|-----------|
| phase1 | 1 | `--stage-a-only`（无 summary） |
| phase2 | 1, 2, 2.5 | `--cards-only` |
| phase3 | 1, 2, 2.5, 3 | 新能力 |
| phase4（默认）| 1, 2, 2.5, 3, 4 | 旧默认行为 |

## 语境自动读取

自动加载 `exploration/` 下所有可见 `.md` 文件作为上下文（按文件名排序，排除隐藏文件和下游产物）。
任一文件增删改都会导致 context hash 变化，触发 Phase 2+4 重生成。

⚠️ **所有者边界**: `exploration/literature-digest.md` 由 topic-explorer 拥有，是 `literature/` 的下游产物。
paper-pipeline 的上下文加载和 hash 计算均排除此文件，以防止 literature → digest → context_hash → literature 再生成循环。
新增排除文件须在 `_PIPELINE_EXCLUDED_FILES` 中注册。

## 中断恢复

默认启用断点恢复（内建增量检测）：

- Phase 1: 已有 content.md + marker 匹配 → 跳过 MinerU
- Phase 2: 已有 reference.md + content/context hash 匹配 → 跳过卡片生成；旧卡片缺 frontmatter/hash 时先本地补齐契约，不额外调用 LLM；显式 hash 过期才重生成
- Phase 3: 已有 summary.md + content.md hash 匹配 → 跳过摘要生成；旧摘要缺 marker 时信任并补写 content marker，不额外调用 LLM
- Phase 4: literature/.state.json 版本 3，context_hash + materials_hash 匹配 → 跳过对话

## 辅助命令

| 命令 | 用途 |
|------|------|
| `uv run python -m shared.scripts.process_repair --materials X --pdf-folder Y` | 审计/修复 materials |
| `uv run python -m shared.scripts.curate_papers topics/X --restore <key>` | 恢复被移除论文 |
| `uv run python -m shared.scripts.curate_papers topics/X --dry-run` | 预览筛选报告 |
| `uv run python -m shared.scripts.reintegrate_dialogue topics/X --dry-run` | 检测窗口文件 |

## 兼容/调试入口（旧）

旧入口仍可用于单独调试：

```bash
# 单独 Phase 1（含旧版 summary）
uv run python -m shared.scripts.process --pdf-folder ... --yaml ...

# 单独 Phase 2+4
uv run python -m shared.scripts.reference_library topics/{选题}
```

## 输出结构

```
topics/{topic}/
├── materials/{NNN}_Author_Year_Title/
│   ├── content.md       # [Phase 1]
│   ├── content_zh.md    # [Phase 3b: 非中文论文翻译]
│   ├── summary.md       # [Phase 3a]
│   ├── metadata.md      # [Phase 1]
│   ├── reference.bib    # [Phase 1]
│   └── reference.md     # [Phase 2: 素材卡片 + curation 判定]
├── planning/
│   ├── rejected-papers.yaml    # [Phase 2.5: 黑名单]
│   └── curation-log.yaml       # [Phase 2.5: 审计日志]
├── literature/
│   ├── windows/                  # 中间结果
│   ├── .state.json               # Phase 4 状态
│   ├── literature-matrix.md      # [Phase 4]
│   ├── research-gap.md           # [Phase 4]
│   ├── conversation-position.md  # [Phase 4]
│   ├── methodology-landscape.md  # [Phase 4]
│   ├── theoretical-framework.md  # [Phase 4]
│   └── reading-guide.md          # [Phase 4]
```

## 环境配置

| 变量 | 用途 | 必填 |
|------|------|------|
| `DEEPSEEK_API_KEY` | DeepSeek API | 是 |
| `DEEPSEEK_API_BASE` | API 地址 | 否 |
| `DEEPSEEK_MODEL` | 模型名 | 否 |

## 相关 Skills

- **上游**: search-planner (提供 merged-papers.yaml), cite-manager (提供用户原始来源入口)
- **下游**: knowledge-river, materials-organizer

文献引用格式遵循 [citation-standards.md](../shared/citation-standards.md)。

在证据协调链中，本 skill 负责 [evidence coordination contract](../shared/evidence-coordination-contract.md) 的 `materialized` 和 `synthesized` 状态：把用户或检索得到的来源变成 `materials/*`，再生成带 `[编号] @citekey` 的 `literature/*`。用户提供原始来源时，不应跳过本层直接进入下游 skill。
