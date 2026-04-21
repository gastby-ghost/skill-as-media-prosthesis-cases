# Paper Pipeline 流水线化重构实施计划

## 1. 背景与目标

当前 `paper-pipeline` 已经覆盖完整的论文处理链路，但实际执行模型仍以阶段批处理为主：

```text
阶段A: PDF 全部扫描/复制 -> PDF 全部转换 -> 元数据批量提取 -> 统一匹配重命名 -> 结构验证 -> 摘要批量生成
阶段B: 卡片批量生成 -> 筛选批量清理 -> 翻译批量处理 -> 文献对话批量窗口 -> 最终整合
```

主要问题是 MinerU PDF 解析会排队且耗时不稳定。虽然底层 `PDFConverter.check_task_status()` 已经支持单篇转换完成后的增量下载回调，但上层 `process.py` 仍等待整个 batch/sub-batch 结束后才进入后续阶段。这会造成：

- 已经转换完成的论文长时间空等。
- 元数据提取、摘要、卡片生成、筛选、翻译等下游能力无法与 PDF 解析并行。
- 大批量 PDF 中少数慢任务拖住整轮处理。
- 中断恢复只能依赖产物文件扫描，缺少明确的单篇状态。

本次重构目标是将当前阶段式管道改造成真正的流水线处理模型：PDF 文件进入流水线后，每篇论文按自身状态向前推进，不等待其他论文完成当前阶段；只有涉及全局一致性的环节保留必要屏障或临界区。

目标执行模型：

```text
scan/copy
  -> MinerU submit/poll
  -> content.md ready
  -> YAML pre-match or metadata extraction
  -> match/rename/yaml sync
  -> validate + qa init
  -> summary.md
  -> reference.md
  -> curation
  -> content_zh.md
  -> dialogue window accumulator
  -> final integration
```

## 2. 保留现有能力的硬性约束

重构必须保留当前所有入口、参数、产物、增量逻辑和错误隔离语义。新流水线应是执行模型升级，不应改变使用者对现有功能的预期。

### 2.1 阶段A现有能力必须保留

当前阶段A包含以下能力，重构后必须保持：

| 当前能力 | 保留要求 |
|---|---|
| 独立模式 | 继续支持任意 `--pdf-folder` + `--output`，无需选题目录和 YAML。 |
| 选题模式 | 继续支持 `--yaml topics/{topic}/planning/merged-papers.yaml` 自动推断 `--output topics/{topic}/materials/`。 |
| Stage 0 扫描复制 | 继续将 PDF 复制到 `materials/` 下编号目录，保留现有编号规则和 `get_max_existing_index()` 增量编号逻辑。 |
| Stage 0.5 arXiv 去重 | 继续根据文件名中的 arXiv ID/version 保留最新版，旧版本移动到 `deprecated/`。 |
| Stage 1 MinerU 转换 | 继续生成 `content.md`，继续支持 `MINERU_*` 环境变量、`--max-concurrent`、轮询超时、部分成功保留。必须使用 MinerU 批量上传能力，将本轮所有可处理 PDF 按服务端批次上限分批提交，然后通过批量结果轮询接口持续获取已转换文件。 |
| MinerU 文件限制预处理 | MinerU 单个上传文件必须满足 `<200MB` 且 `<200页`。超限 PDF 不能直接失败，必须先预检并分片/截断成合规 PDF chunk 上传；多个 chunk 转换完成后按原页码顺序合并为同一篇论文的 `content.md`。 |
| Stage 2 YAML 预匹配 | 继续先用 YAML 已知元数据与 `content.md` 匹配，能匹配的论文不额外调用元数据提取 API。 |
| Stage 2 未匹配元数据提取 | 继续从 Markdown 提取标题/DOI/arXiv，并按语言走 CNKI、Crossref、OpenAlex。 |
| Stage 3 匹配重命名 | 继续支持 YAML 匹配、元数据匹配、`assess_paper_match` 回退、重复归并、失败移至 `failed/`。 |
| YAML 回写 | 继续字段级融合、去重追加新增论文，不把失败论文写入 YAML。 |
| BibTeX 补全 | 继续调用 `ensure_paper_bibtex()` 并输出 `reference.bib`。 |
| Stage 4 结构验证 | 继续验证 `content.md`，初始化 `qa/` 目录。 |
| Stage 5 摘要生成 | 继续生成 `summary.md`，使用共享 LLMClient、保留并发和超时配置。 |
| 增量模式 | 默认跳过已有产物；`--force` 继续强制重跑相关阶段。 |
| 低评级控制 | `--keep-low-grade` 继续传入 `PaperOrganizer` 并保留现有语义。 |
| 未匹配控制 | `--skip-unmatched` 继续跳过 YAML 未预匹配论文的外部元数据提取。 |
| 研究上下文 | `--research-context` 继续传入处理链路。 |
| 日志 | 继续写入 `materials/logs/process_{timestamp}.log`，新增流水线日志不能替代原有关键摘要。 |
| 索引 | 继续生成或更新现有 HTML/index 相关产物。 |

### 2.2 阶段B现有能力必须保留

当前阶段B包含以下能力，重构后必须保持：

| 当前能力 | 保留要求 |
|---|---|
| `reference_library` 统一入口 | 继续支持 `topics/{topic}` 作为入口。 |
| `--cards-only` | 只生成 `reference.md`，不触发文献对话。 |
| `--dialogue-only` | 只基于已有卡片生成文献对话。 |
| `--full` | 强制全量重生成卡片和/或对话。 |
| `--no-curate` | 保留文档中承诺的跳过筛选能力；实现时需补齐 CLI 暴露，因为 service 已支持但当前脚本参数未暴露。 |
| proposal 变更检测 | `research-proposal.md` 变更后，卡片和对话仍应全量重生成。 |
| 素材卡片 | 继续从 `content.md` 生成 `reference.md`，包括研究价值判定和 curation frontmatter。 |
| 筛选清理 | `curation=remove` 时继续删除材料目录、移出 `merged-papers.yaml`、写入 `rejected-papers.yaml`、更新 `materials-index.json`、尝试重建 HTML 下载页。 |
| 黑名单机制 | `rejected-papers.yaml` 继续被上游合并和 materials 同步脚本识别，防止移除论文回流。 |
| 翻译 | 继续只翻译保留的非中文论文，生成 `content_zh.md`，保留 `translate_content` 独立入口。 |
| 文献对话窗口 | 继续按 token/context window 切分窗口，窗口内生成 6 类文档。 |
| 增量对话 | 继续用 state 识别已处理素材，只为新增素材创建新窗口。 |
| 旧窗口清理 | 全量模式继续清除旧 `literature/windows/`。 |
| 不完整窗口清理 | 增量模式继续清理不完整窗口并恢复 last window。 |
| 最终整合 | 继续为 6 类文档分别整合生成最终 Markdown。 |
| 引用格式 | 所有文献对话输出必须继续使用 `[编号] @citekey`，不能退化为自然语言引用。 |
| token 使用记录 | 继续保存 token usage CSV。 |
| 读取导航 | 继续生成 `reading-guide.md`。 |

### 2.3 输出结构必须保持兼容

重构不得破坏当前输出结构：

```text
topics/{topic}/
├── materials/{NNN}_Author_Year_Title/
│   ├── content.md
│   ├── content_zh.md
│   ├── summary.md
│   ├── metadata.md
│   ├── reference.bib
│   ├── reference.md
│   └── qa/
├── materials/deprecated/
├── materials/failed/
├── planning/
│   ├── merged-papers.yaml
│   ├── rejected-papers.yaml
│   └── materials-index.json
├── literature/
│   ├── windows/
│   ├── literature-matrix.md
│   ├── research-gap.md
│   ├── conversation-position.md
│   ├── methodology-landscape.md
│   ├── theoretical-framework.md
│   └── reading-guide.md
└── logs/
```

新增状态文件应放在不影响既有消费者的位置，建议：

```text
topics/{topic}/logs/paper-pipeline-state.sqlite
```

独立模式没有 `topics/{topic}` 时，状态文件放在：

```text
{output}/logs/paper-pipeline-state.sqlite
```

## 3. 总体设计

### 3.1 单篇论文状态机

为每篇 PDF 建立稳定状态，状态只向前推进，失败进入可恢复或终止状态。

建议状态：

| 状态 | 含义 | 主要产物 |
|---|---|---|
| `DISCOVERED` | 在 `pdf_folder` 中发现 PDF。 | 原始 PDF 路径 |
| `COPIED` | PDF 已复制到临时编号目录。 | `materials/{NNN}/xxx.pdf` |
| `PDF_PREPARED` | 已完成 MinerU 上传前预检；必要时已拆分为 `<200MB` 且 `<200页` 的 chunk。 | 原 PDF 或 `chunks/*.pdf` |
| `DEPRECATED` | arXiv 旧版本或重复版本被废弃。 | `deprecated/` |
| `CONVERTING` | 已提交 MinerU，等待转换。 | MinerU batch/data id |
| `CONTENT_PART_READY` | 单个 PDF chunk 的 Markdown 已下载。 | `chunks/*.md` |
| `CONTENT_READY` | 单 chunk 或多 chunk Markdown 已按页码顺序合并。 | `content.md` |
| `YAML_MATCHED` | 已通过 YAML 预匹配。 | 内存/状态中的 paper index |
| `METADATA_READY` | 已提取或补全元数据。 | metadata object |
| `MATCHED` | 已完成匹配、重命名、BibTeX、YAML 同步。 | 规范材料目录、`metadata.md`、`reference.bib` |
| `FAILED_MATCH` | YAML 和元数据均无法匹配。 | `failed/` |
| `MATERIAL_READY` | 结构验证通过，`qa/` 已初始化。 | `qa/` |
| `SUMMARY_READY` | 摘要生成完成或被配置跳过。 | `summary.md` |
| `CARD_READY` | 素材卡片生成完成。 | `reference.md` |
| `CURATION_KEEP` | 筛选判定保留。 | reference curation 字段 |
| `CURATION_REMOVE` | 筛选判定移除并完成清理。 | `rejected-papers.yaml` |
| `TRANSLATED` | 非中文论文已翻译；中文论文可标记 skipped。 | `content_zh.md` 或 skipped reason |
| `DIALOGUE_QUEUED` | 已进入文献对话窗口累积器。 | window buffer |
| `DIALOGUE_WINDOWED` | 所属窗口已生成。 | `literature/windows/*` |
| `DONE` | 本轮单篇可完成工作结束。 | 所有可用产物 |
| `FAILED` | 不可恢复失败。 | error detail |

状态表需要记录：

- `paper_id`: 稳定内部 ID，建议由原始 PDF path + size + mtime hash 生成。
- `original_pdf_path`
- `current_material_dir`
- `temp_material_dir`
- `normalized_material_number`
- `paper_key`
- `doi`
- `arxiv_id`
- `title`
- `yaml_index`
- `status`
- `last_error`
- `attempt_count`
- `mineru_batch_id`
- `mineru_data_id`
- `pdf_size_bytes`
- `pdf_page_count`
- `chunk_count`
- `chunk_ranges`
- `chunk_statuses`
- `created_at`
- `updated_at`
- `force_generation`

### 3.2 队列与 worker

流水线用 `asyncio.Queue` 组织，队列之间传递单篇论文事件：

```text
content_queue
  -> metadata_queue
  -> match_queue
  -> material_queue
  -> summary_queue
  -> card_queue
  -> curation_queue
  -> translation_queue
  -> dialogue_queue
```

建议 worker：

| Worker | 并发 | 说明 |
---|---:|---|
| `mineru_submitter` | 1-N | 分 batch 提交 PDF，避免一次提交过大。 |
| `mineru_poller` | batch 数 | 轮询 MinerU，单篇完成即投递 `content_queue`。 |
| `pdf_preflight_worker` | 小并发 | 上传前检测 PDF 大小和页数；超限时生成合规 chunk，并记录 chunk range。 |
| `content_merge_worker` | 小并发 | 多 chunk 论文等待所有 chunk 完成后合并为单个 `content.md`。 |
| `metadata_worker` | 可配置 | YAML 预匹配优先；未匹配再调用 AI/CNKI/Crossref/OpenAlex。 |
| `match_worker` | 1 或带全局锁 | 修改目录、分配编号、更新 YAML，必须串行或强锁保护。 |
| `validate_worker` | 小并发 | 结构验证和 `qa/` 初始化。 |
| `summary_worker` | LLM 并发限制 | 生成 `summary.md`。 |
| `card_worker` | LLM 并发限制 | 生成 `reference.md`。 |
| `curation_worker` | 1 或小并发 | 涉及删除目录、YAML/index/blacklist 修改，建议串行。 |
| `translation_worker` | LLM 并发限制 | 翻译非中文论文。 |
| `dialogue_accumulator` | 1 | 维护顺序窗口和 token window。 |
| `dialogue_window_worker` | RPM 限制 | 生成窗口 6 类文档。 |
| `integration_worker` | 6 | 上游结束后整合最终文档。 |

### 3.3 必须保留的屏障与临界区

真正的流水线不等于所有操作都并发。以下位置必须保留顺序一致性：

1. **arXiv 版本去重屏障**
   - 发生在扫描复制后、提交 MinerU 前。
   - 需要看到同一批输入中的所有 arXiv 版本，才能移动旧版本到 `deprecated/`。

2. **MinerU 上传前 PDF 预检屏障**
   - 每篇论文在提交 MinerU 前必须完成文件大小和页数检测。
   - 原 PDF 满足 `<200MB` 且 `<200页` 时直接上传。
   - 原 PDF 超限时，必须先生成多个合规 chunk；chunk 可以批量上传，但该论文只有在所有 chunk Markdown 合并后才能进入 `CONTENT_READY`。

3. **YAML 上下文加载**
   - 启动时加载一次。
   - 每次新增或融合后更新内存索引。

4. **匹配/重命名/YAML 写入临界区**
   - 包括 `matched_yaml_indices`、`new_papers_by_identity`、`next_new_index`、`reserved_yaml_folders`。
   - 必须由 `asyncio.Lock` 或单 worker 保护。

5. **筛选清理临界区**
   - 删除 material 目录、移除 YAML 条目、写 rejected blacklist、更新 materials index。
   - 必须避免 translation/dialogue 同时消费即将删除的论文。

6. **文献对话窗口缓存屏障**
   - 文献对话不等待全部 PDF 完成，但也不能每完成一篇就立即生成窗口。
   - 必须先将已保留的 `reference.md` 放入窗口缓存，达到数量阈值、token 阈值或上游结束条件后再封口窗口。

7. **文献对话最终整合屏障**
   - 窗口可以滚动生成。
   - 最终 6 类文档整合必须等待本轮所有可封口窗口完成。

## 4. 模块拆分计划

### 4.1 新增模块

建议新增：

```text
.claude/skills/shared/services/pipeline/
├── __init__.py
├── events.py
├── state.py
├── checkpoint.py
├── orchestrator.py
├── pdf_preflight.py
├── content_merge.py
├── paper_tasks.py
├── dialogue_accumulator.py
└── reporting.py
```

职责：

| 模块 | 职责 |
|---|---|
| `events.py` | 定义 `PaperEvent`、`ConversionEvent`、`PipelineResult`。 |
| `state.py` | 定义状态枚举、状态转换校验、状态快照模型。 |
| `checkpoint.py` | SQLite/JSON 状态读写，支持恢复、查询、原子更新。 |
| `orchestrator.py` | 启动队列、worker、上下游关闭、错误传播、最终汇总。 |
| `pdf_preflight.py` | 检测 PDF 大小/页数；按 `<200MB`、`<200页` 生成上传 chunk。 |
| `content_merge.py` | 将同一论文多个 chunk 的 Markdown 按页码顺序合并成一个 `content.md`。 |
| `paper_tasks.py` | 包装现有 Stage 0-5 单篇处理函数。 |
| `dialogue_accumulator.py` | 滚动窗口、顺序 buffer、seal window、flush。 |
| `reporting.py` | 保留现有 phase summary，并新增流水线吞吐统计。 |

### 4.2 修改现有模块

| 文件 | 修改内容 |
|---|---|
| `shared/services/conversion/pdf_converter.py` | 增加 streaming conversion API；保留现有 `convert_batch()` 行为。 |
| `shared/scripts/process.py` | 保留旧入口；新增 `--engine batch/stream`，默认初期为 `batch`，稳定后切到 `stream`。 |
| `shared/scripts/reference_library.py` | 补齐 `--no-curate` 参数；保留 cards/dialogue/full。 |
| `shared/services/reference/card_generator.py` | 抽出 `generate_one()`；`generate_all()` 改为调用它以保持兼容。 |
| `shared/services/reference/reference_library.py` | 抽出 `curate_one()`；`curate_cards()` 改为循环调用它。 |
| `shared/services/paper_processing/translator.py` | 确认或补齐 `translate_one()`，`translate_all()` 保持兼容。 |
| `shared/services/reference/dialogue_generator.py` | 保留现有 `generate_all()`；新增 rolling window API 供 orchestrator 调用。 |
| `paper-pipeline/SKILL.md` | 实现完成后更新新入口、保留旧入口 fallback。 |

## 5. 详细实施阶段

### Phase 0: 基线保护与行为盘点

目标：在改执行模型之前锁住当前行为。

任务：

1. 为当前 `process.py` 批处理路径补充 smoke/integration 测试。
2. 为 `reference_library` 的 cards-only、dialogue-only、full、no-curate 行为补测试。
3. 记录当前典型输出目录结构作为 fixture。
4. 标注当前文档与实现不一致处：
   - `SKILL.md` 记录了 `reference_library --no-curate`，service 支持 `no_curate`，但 CLI parser 尚未暴露。

验收：

- 旧命令全部仍可运行。
- 新测试可在没有真实 MinerU/LLM 的 mock 环境下跑通。

### Phase 1: 状态存储与恢复框架

目标：先引入状态层，但不改变执行顺序。

任务：

1. 新增状态模型和 checkpoint。
2. 在旧 batch 流程关键阶段写入状态：
   - copied
   - content ready
   - metadata ready
   - matched
   - material ready
   - summary ready
   - card ready
   - curation keep/remove
   - translated
   - dialogue windowed
3. 增加 `--resume` 语义：
   - 默认即可恢复已有产物。
   - 显式 `--resume` 可输出恢复报告。
4. 增加 `--state-file` 用于调试和独立模式。

验收：

- 不改变旧流程的运行结果。
- 中断后重跑可读取状态并跳过已有产物。
- 状态与文件产物不一致时，以文件产物为可信来源修复状态。

### Phase 2: MinerU streaming conversion

目标：让单篇 `content.md` 完成后立即发出事件。

任务：

1. 增加 PDF 上传前预检：

   - 检测每个 PDF 的字节大小。
   - 检测每个 PDF 的页数。
   - 满足 `<200MB` 且 `<200页` 时直接作为一个 upload unit。
   - 超过页数限制时，按页码切为多个 `<200页` chunk。
   - 超过大小限制时，按页码继续细分，保证每个 chunk `<200MB`。
   - 如果单页或不可拆分片段仍超过 200MB，标记为 `FAILED_PREFLIGHT`，并给出明确错误。
   - 所有 chunk 必须保留 `original_paper_id`、`chunk_index`、`page_start`、`page_end`。

2. MinerU 提交必须使用批量上传：

   - 将本轮所有 upload unit 汇总。
   - 按 MinerU 服务端批次上限和本地 `--mineru-batch-size` 分批。
   - 每批调用批量上传 URL 接口。
   - 每批通过批量结果轮询接口查询状态。
   - 不使用单文件上传作为默认路径；单文件也应作为 size=1 的批量上传处理。

3. 在 `PDFConverter` 中新增：

   ```python
   async def convert_batch_stream(
       self,
       upload_units: list[ConversionUploadUnit],
       batch_size: int = 50,
   ) -> AsyncIterator[ConversionEvent]:
       ...
   ```

4. 复用已有 `check_task_status(..., incremental_callback=...)`。
5. callback 中投递：
   - success: `CONTENT_READY`
   - chunk success: `CONTENT_PART_READY`
   - failed: `FAILED_CONVERSION`
   - timeout partial: 已完成的继续推进，未完成的标记 pending/failed。
6. 对多 chunk PDF：
   - chunk Markdown 完成后先写入 `chunks/{chunk_index}.md`。
   - 同一论文所有 chunk 完成后，按 `chunk_index` 和页码顺序合并为根目录 `content.md`。
   - 合并时插入页码范围注释，便于后续排查，但不破坏 Markdown 正文可读性。
7. 保留 `convert_batch()` 原行为，内部可选择消费 stream 后聚合结果。

验收：

- mock MinerU 乱序完成时，stream 按完成顺序产出事件。
- 一个 batch 中慢任务不阻止快任务进入下游。
- 所有 PDF 通过批量上传路径提交，包括单文件场景。
- 超过 200MB 或 200 页的 PDF 会先被拆分为合规 chunk。
- 多 chunk PDF 的多个 Markdown 会被合并为单个 `content.md`，下游仍按一篇论文处理。
- 老的 `convert_batch()` 返回格式仍为 `{'success': [], 'failed': []}`。

### Phase 3: 阶段A单篇任务化

目标：把 `process.py` Stage 2-5 拆成单篇可调用任务。

任务：

1. 抽出 YAML 上下文对象：

   ```python
   class MatchingContext:
       yaml_papers
       matched_yaml_indices
       yaml_matched_folders
       reserved_yaml_folders
       next_new_index
       new_papers_by_identity
       lock
   ```

2. 抽出任务函数：

   - `pre_match_yaml_one(material_dir, content, context)`
   - `extract_metadata_one(content_md, shared_llm_client)`
   - `match_rename_sync_one(material_dir, metadata, context)`
   - `validate_init_one(material_dir)`
   - `summarize_one(material_dir, shared_llm_client)`

3. 保留 `extract_metadata_from_markdown_batch()`，新增 `extract_metadata_from_markdown_one()` 的高效路径。
4. 元数据提取共享 LLMClient，避免每篇论文重复创建 client。
5. `match_rename_sync_one()` 内部保护：
   - YAML index 分配。
   - 重复检测。
   - YAML 更新。
   - 目录移动。

验收：

- 单篇任务输出与原批处理一致。
- 重复论文并发到达时只保留一篇。
- 新增论文编号不冲突。
- `failed/`、`deprecated/` 行为不变。

### Phase 4: A 阶段流水线 orchestrator

目标：实现 `scan -> conversion stream -> metadata/match/summary` 的流水线。

任务：

1. 新增脚本入口：

   ```bash
   PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
     --pdf-folder "topics/{topic}/planning/articles/" \
     --yaml "topics/{topic}/planning/merged-papers.yaml"
   ```

2. 或在旧入口增加：

   ```bash
   python -m shared.scripts.process ... --engine stream
   ```

3. 启动队列：

   ```text
   content_queue -> metadata_queue -> match_queue -> material_queue -> summary_queue
   ```

4. 支持配置：

   - `--engine batch|stream`
   - `--mineru-batch-size`
   - `--metadata-concurrent`
   - `--summary-concurrent`
   - `--queue-size`
   - `--resume`
   - `--dry-run-status`

5. 报告新增指标：

   - 首篇 `content.md` 完成时间。
   - 首篇 `summary.md` 完成时间。
   - MinerU 平均等待时间。
   - 各队列最大积压。
   - 每阶段成功/失败/跳过数量。

验收：

- 第 1 篇 PDF 转换完成后，无需等待最后一篇转换，即可开始 metadata/match/summary。
- `--engine batch` 旧路径仍可用。
- 选题模式自动推断输出路径不变。

### Phase 5: 阶段B单篇消费化

目标：卡片、筛选、翻译按单篇 material 继续向前推进。

任务：

1. `MaterialCardGenerator.generate_single_card()` 已存在，进一步稳定为公开 `generate_one()`。
2. `generate_all()` 保持现有扫描批处理行为，内部调用 `generate_one()`。
3. `ReferenceLibrary.curate_cards()` 拆出 `curate_one(material_dir)`。
4. `ContentTranslator` 补齐或确认 `translate_one(material_dir)`。
5. orchestrator 新增：

   ```text
   summary_queue -> card_queue -> curation_queue -> translation_queue
   ```

6. `cards-only` 模式下：
   - 跑到 `CARD_READY` 后停止。
   - 是否执行 curation 按现有 `reference_library` 语义处理：完整流程执行，cards-only 不触发 dialogue。

7. `no-curate` 模式下：
   - `CARD_READY` 直接视为 keep。
   - 后续 translation/dialogue 正常消费。

验收：

- 单篇 `reference.md` 完成后立即筛选，不等其他卡片。
- `curation=remove` 的论文不会进入 translation/dialogue。
- cards-only、dialogue-only、full、no-curate 行为与旧入口一致。

### Phase 6: 滚动文献对话窗口

目标：保留文献对话现有质量和引用格式，同时让窗口在收集到足够论文后尽早开始，而不是等待所有 PDF 和所有卡片完成。

当前 `DialogueGenerator.generate_all()` 会先加载所有可处理卡片，再创建窗口。新设计中增加 `DialogueWindowAccumulator`：

```text
card/curation keep event
  -> ordered buffer
  -> ready reference cache
  -> token-aware window builder
  -> sealed window
  -> existing window generation tasks
  -> final integration after upstream closed
```

缓存机制：

1. `CURATION_KEEP` 的论文进入 `ready reference cache`。
2. cache 持久化到 state store，至少记录 material number、path、tokens、citekey、title、status。
3. cache 按编号维护连续可消费区间；高编号先完成时先缓存，不破坏顺序。
4. 达到以下任一条件即可封口并启动文献对话窗口：
   - 连续 ready 论文数量达到 `--dialogue-min-papers-per-window`。
   - 连续 ready 论文 token 达到窗口预算阈值。
   - 上游已结束，需要 flush 最后不足阈值的论文。
   - 可选 `--dialogue-max-cache-wait` 到期，且不会破坏编号顺序。
5. 窗口一旦 seal，就从 cache 标记为 `windowed`，并投递给现有窗口生成任务。
6. 已 seal 的窗口不因后续 PDF 完成而重开；增量对话通过新增窗口和最终整合吸收新内容。

顺序规则：

1. 文献编号必须保持升序。
2. 如果 `005` 已完成但 `004` 尚未完成，`005` 暂存在 buffer，不提前进入窗口。
3. 如果 `004` 最终 remove/failed，则推进到 `005`。
4. 连续 ready 数量或 token 达到阈值即 seal。
5. 上游全部结束后 flush 最后不足阈值窗口。

复用现有能力：

- `load_context()`
- `create_windows()` 的 token 预算逻辑应抽出为 reusable builder。
- `_execute_task()` 继续生成每窗口 6 类文档。
- `integrate()`、`smart_integrate()`、`save_final_files()` 继续保留。
- `state` 中 processed materials 继续维护。

验收：

- 窗口生成可在所有 PDF 完成前开始。
- 文献对话不需要等全部论文处理完；收集到一批连续 ready reference 后即可启动。
- ready reference cache 可从中断中恢复，不丢失已完成卡片，也不重复窗口。
- 最终 6 类文档与旧流程同等结构。
- 引用格式仍强制 `[编号] @citekey`。
- 增量模式不会重复处理已完成素材。

### Phase 7: 默认切换与旧路径保留

目标：在验证充分后，将默认入口切到 streaming。

步骤：

1. 第一阶段发布：
   - 默认仍是 `batch`。
   - 用户可显式 `--engine stream`。
2. 第二阶段发布：
   - 默认切为 `stream`。
   - `--engine batch` 保留作为 fallback。
3. 更新文档：
   - `paper-pipeline/SKILL.md`
   - `references/paper-processing.md`
   - `references/reference-library.md`
   - 新增 troubleshooting。

## 6. CLI 兼容设计

### 6.1 保留现有命令

以下命令必须继续可用：

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder ./articles/某文件夹/ \
  --output ./articles/某文件夹/materials/
```

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"
```

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.reference_library topics/{选题}
```

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.curate_papers topics/{选题}
```

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.translate_content topics/{选题}
```

### 6.2 新增推荐命令

建议新增统一入口：

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.paper_pipeline \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"
```

常用参数：

```bash
--engine stream
--cards-only
--dialogue-only
--full
--no-curate
--resume
--force
--mineru-batch-size 50
--metadata-concurrent 8
--summary-concurrent 4
--card-concurrent 8
--translation-concurrent 4
--dialogue-window-concurrent 6
--queue-size 100
--dry-run-status
```

兼容策略：

- `shared.scripts.process` 聚焦阶段A。
- `shared.scripts.reference_library` 聚焦阶段B。
- `shared.scripts.paper_pipeline` 作为 A+B 统一 streaming 入口。
- 旧命令不删除。

## 7. 并发与速率限制

### 7.1 默认并发建议

| 环节 | 建议默认 | 说明 |
|---|---:|---|
| MinerU batch size | 50 | 保持当前 sub-batch 上限。 |
| MinerU submit concurrency | 1 | 初期保守，避免服务端排队恶化。 |
| MinerU file limit | `<200MB` 且 `<200页` | 上传前强制预检；超限 PDF 分 chunk 上传并合并 Markdown。 |
| Metadata AI title extract | 现有 `AI_EXTRACT_MAX_CONCURRENT` | 复用现有常量。 |
| CNKI pool | `min(n, 3)` 或参数 | 保持当前 `process.py` 行为。 |
| Summary | `min(config.max_summarize_concurrent, client.max_concurrent)` | 保持现有逻辑。 |
| Card | `Config.MAX_CONCURRENT` | 保持阶段B现有并发。 |
| Translation | 复用 translator 现有并发 | 不新增过高默认值。 |
| Dialogue windows | 受 `RateLimiter` RPM 限制 | 保持引用质量和 API 稳定性。 |
| Dialogue cache minimum | 8-13 篇或 token 阈值 | 达到连续 ready 阈值即可 seal 窗口，不等待全部 PDF。 |
| Integration | 6 | 6 类文档并行整合。 |

### 7.2 背压

需要避免 MinerU 快速完成后下游 LLM 队列无限堆积：

- 每个 queue 设置 `maxsize`。
- `mineru_poller` 向 `content_queue` put 时自然等待。
- LLM worker 使用共享 semaphore 和 rate limiter。
- 状态层记录队列积压峰值。

## 8. 错误处理与恢复

### 8.1 单篇失败不阻断全局

| 失败点 | 处理 |
|---|---|
| PDF 复制失败 | 记录失败，不进入后续队列。 |
| PDF 预检失败 | 记录大小/页数/拆分错误；能拆分则分 chunk 继续，不能拆分才标记失败。 |
| arXiv 旧版本 | 移至 `deprecated/`，标记 `DEPRECATED`。 |
| MinerU chunk 转换失败 | 标记 chunk 失败；同一论文缺 chunk 时不生成最终 `content.md`，可重试失败 chunk。 |
| MinerU 转换失败 | 标记 `FAILED_CONVERSION`，可重试；不阻断其他论文。 |
| `content.md` 空或过小 | 标记失败或进入结构验证 warning，保留当前行为。 |
| 元数据提取失败 | 若 YAML 未匹配则进入 `failed/`。 |
| 匹配重复 | 移至 `deprecated/`。 |
| YAML 写入失败 | 当前论文暂停在 `MATCH_PENDING`，避免目录和 YAML 不一致。 |
| 摘要失败 | 记录 error，允许单独重试；不阻断 card 生成，除非明确要求 summary 必须完成。 |
| 卡片失败 | 不进入 curation/dialogue，允许重试。 |
| curation 删除失败 | 后续清理继续尝试，并记录不一致。 |
| 翻译失败 | 记录失败，不阻断 dialogue。 |
| 窗口生成失败 | 清理不完整窗口，保留增量重试语义。 |

### 8.2 恢复策略

恢复时按产物优先：

1. 扫描 `materials/`、`deprecated/`、`failed/`。
2. 根据文件存在性修复状态：
   - `content.md` -> 至少 `CONTENT_READY`
   - `metadata.md` + `reference.bib` -> 至少 `MATCHED`
   - `qa/` -> 至少 `MATERIAL_READY`
   - `summary.md` -> `SUMMARY_READY`
   - `reference.md` -> `CARD_READY`
   - `content_zh.md` -> `TRANSLATED`
3. 对状态中存在但文件缺失的记录降级或标记 inconsistent。
4. `--force` 覆盖相应产物并重跑。

## 9. 测试计划

### 9.1 单元测试

新增测试覆盖：

- 状态机合法转换。
- checkpoint 写入、恢复、状态修复。
- MinerU stream 乱序事件。
- PDF preflight: `<200MB/<200页` 直通、超页数拆分、超大小拆分、不可拆分失败。
- 多 chunk Markdown 合并顺序。
- YAML 匹配上下文锁保护。
- duplicate identity 并发归并。
- `curate_one()` keep/remove 解析。
- dialogue accumulator 顺序 buffer。
- window seal 和 flush。

### 9.2 集成测试

使用 fake PDF/MinerU/LLM：

1. 10 篇 PDF，MinerU 完成顺序为 `3,1,2,5,4...`。
2. 验证第 3 篇完成后进入 metadata，但 dialogue 仍按编号顺序窗口。
3. 其中 1 篇转换失败，1 篇元数据失败，1 篇 curation remove。
4. 其中 1 篇 PDF 超过 200 页，被拆分为多个 chunk，chunk 乱序返回后合并为单个 `content.md`。
5. 验证 ready reference cache 在达到阈值后启动窗口生成，而不是等待全部论文。
6. 验证最终：
   - 失败论文进入 `failed/` 或状态失败。
   - 移除论文写入 `rejected-papers.yaml`。
   - 保留论文生成 `reference.md`。
   - 文献对话不引用被移除论文。

### 9.3 回归测试

对同一 fixture 分别运行：

```bash
process --engine batch
process --engine stream
reference_library
paper_pipeline
```

比较：

- materials 目录结构。
- YAML 条目数量和关键字段。
- failed/deprecated 数量。
- reference/card 存在性。
- literature 最终 6 类文档存在性。
- citation 格式验证通过。

## 10. 健壮性与可拓展性增强

本节是对流水线重构的进一步工程化约束。目标不是把第一版做复杂，而是为后续增加新的 PDF 解析服务、元数据源、筛选策略、文献分析文档类型和分布式执行留出稳定扩展点。

### 10.1 显式阶段契约

每个 pipeline stage 必须有明确输入、输出、可重试性和副作用声明。

建议定义统一接口：

```python
class PipelineStage(Protocol):
    name: str
    input_statuses: set[PaperStatus]
    output_statuses: set[PaperStatus]
    idempotent: bool
    side_effects: set[str]

    async def run(self, item: PaperState, context: PipelineContext) -> StageResult:
        ...
```

每个 stage 的 `StageResult` 至少包含：

- `status`: 成功后的新状态。
- `artifacts`: 新增或更新的文件路径。
- `metrics`: 耗时、token、重试次数、服务端 task id。
- `retryable`: 当前错误是否可重试。
- `error_code`: 稳定错误码，不能只保存自由文本。

这样后续新增阶段时，不需要改 orchestrator 主循环，只要注册新 stage。

### 10.2 Stage Registry 与可插拔扩展

应避免把所有流程硬编码在一个大 orchestrator 中。建议增加 stage registry：

```text
pipeline registry
├── pdf_preflight
├── pdf_conversion
├── content_merge
├── metadata_extract
├── match_rename
├── qa_init
├── summary
├── reference_card
├── curation
├── translation
├── dialogue_window
└── dialogue_integration
```

扩展点：

| 扩展点 | 用途 |
|---|---|
| `PdfConverterAdapter` | 支持 MinerU、GROBID、本地 OCR、未来其他解析服务。 |
| `MetadataProvider` | 支持 CNKI、Crossref、OpenAlex、Semantic Scholar、arXiv、用户自定义 YAML。 |
| `LLMProvider` | 支持 DeepSeek、OpenAI、OpenRouter、本地模型。 |
| `CurationPolicy` | 支持当前 prompt 判定、规则判定、人工审核模式。 |
| `DialogueDocType` | 支持新增文献对话文档类型，不改核心窗口调度。 |
| `ArtifactPublisher` | 支持生成 HTML、materials index、外部数据库同步。 |

第一版可以只实现 registry 的最小版本：静态 Python dict 注册，不需要插件系统。但接口要先稳定。

### 10.3 适配器边界

外部服务必须通过 adapter 隔离，避免业务流程直接依赖服务细节。

建议边界：

```text
MinerUAdapter
  submit_batch(upload_units) -> BatchHandle
  poll_batch(handle) -> list[ConversionUnitStatus]
  download_result(unit) -> Path

LLMAdapter
  chat(task_type, prompt, system_prompt, max_tokens, response_format) -> LLMResult

MetadataAdapter
  extract_from_content(content_md) -> ExtractedMetadata
  enrich(metadata) -> ExtractedMetadata
```

好处：

- MinerU API 变化时只改 adapter。
- 测试可直接 fake adapter，不需要真实网络。
- 后续可以做 fallback，例如 MinerU 失败后转本地 OCR。

### 10.4 事务化文件操作

所有会影响一致性的文件写入必须采用事务化策略。

要求：

- 写 Markdown/YAML/JSON 时先写 `.tmp`，`fsync` 后原子 rename。
- 修改 YAML 前创建 `.bak` 或状态快照。
- 目录重命名使用同一 filesystem 内的 atomic rename。
- 删除 material 目录前先写入状态 `CURATION_REMOVE_PENDING`。
- 真正删除前确认该论文未在 translation/dialogue 队列中处于 running。
- 删除失败时状态保留为 `REMOVE_INCOMPLETE`，下次恢复继续清理。

建议新增 `FileTransaction` helper：

```python
with FileTransaction(state_store, paper_id, "match_rename") as tx:
    tx.write_text(metadata_path, content)
    tx.write_text(bib_path, bibtex)
    tx.rename_dir(old_dir, new_dir)
    tx.update_yaml(merged_yaml, updater)
    tx.commit()
```

第一版可以不实现完整事务回滚，但必须实现原子写和可恢复 pending 状态。

### 10.5 状态 Schema 版本化

状态库需要可演进，不能把第一版 SQLite schema 固化。

要求：

- `pipeline_meta` 表保存 `schema_version`、`pipeline_version`、`created_by`。
- 每次状态结构变化提供 migration。
- 状态记录中保存 `workflow_version`，用于判断旧窗口、旧卡片是否需要重算。
- prompt 版本、doc type 版本、配置 hash 应进入 state，用于决定是否全量重生成。

建议状态表：

```text
pipeline_meta(key, value)
paper_state(paper_id, status, paths, identity, counters, timestamps, error)
artifact_state(paper_id, artifact_type, path, checksum, version, created_at)
stage_runs(run_id, paper_id, stage, status, started_at, finished_at, metrics, error)
dialogue_cache(material_number, paper_id, reference_path, tokens, cache_status, window_id)
service_tasks(service, external_task_id, paper_id, chunk_id, status, payload)
```

### 10.6 Artifact Manifest

除状态库外，每篇论文目录内建议写一个轻量 manifest：

```text
materials/{NNN}_.../.paper-pipeline.json
```

用途：

- 记录该目录由哪个 pipeline run 生成。
- 记录 `content.md` 是否由多 chunk 合并而来。
- 保存原始 PDF hash、chunk ranges、metadata source、prompt version。
- 当状态库丢失时，可从各 material manifest 重建状态。

manifest 不能替代 SQLite state，但能提升可迁移性和灾难恢复能力。

### 10.7 配置分层与可复现

当前配置来自 CLI、环境变量和代码常量。流水线化后需要明确优先级：

```text
CLI 参数 > topic pipeline config > 环境变量 > 默认值
```

建议支持：

```text
topics/{topic}/planning/paper-pipeline.yaml
```

示例：

```yaml
mineru:
  batch_size: 50
  submit_concurrency: 1
  max_file_mb: 200
  max_pages: 200

workers:
  metadata: 8
  summary: 4
  card: 8
  translation: 4

dialogue:
  min_papers_per_window: 8
  max_papers_per_window: 13
  max_cache_wait_seconds: 900
  flush_on_upstream_closed: true
```

每次运行时将最终合成配置写入：

```text
logs/pipeline-runs/{run_id}/resolved-config.yaml
```

这样后续结果可复现。

### 10.8 可观测性

流水线需要比旧批处理更强的可观测性，否则并发问题很难定位。

要求输出：

- `pipeline-runs/{run_id}/events.jsonl`: 每个状态变化一行。
- `pipeline-runs/{run_id}/metrics.json`: 队列峰值、阶段耗时、吞吐、失败统计。
- `pipeline-runs/{run_id}/errors.md`: 按错误码聚合失败原因和建议重试命令。
- `pipeline-runs/{run_id}/timeline.md`: 关键事件时间线。

日志中必须能回答：

- 哪些 PDF 还卡在 MinerU。
- 哪些 PDF 因 200MB/200页限制被拆分。
- 哪些 chunk 成功、哪些 chunk 失败。
- 哪些论文已进入 dialogue cache。
- 哪些窗口已 seal、哪些窗口待整合。
- 本轮为何触发全量 dialogue 重建。

### 10.9 可重试策略

不同错误需要不同重试策略：

| 错误类型 | 策略 |
|---|---|
| MinerU polling transient error | 指数退避继续轮询。 |
| MinerU chunk failed | 只重试失败 chunk，不重传已完成 chunk。 |
| LLM rate limit | 全局 rate limiter 降速，任务保留 pending。 |
| LLM malformed JSON | 使用现有 repair prompt，再失败才记录。 |
| CNKI 临时失败 | 标记 retryable，不立即移入 failed。 |
| YAML 写入冲突 | 重新加载 YAML，在锁内重试一次。 |
| dialogue window 失败 | 删除不完整窗口文件，窗口回到 sealed-pending。 |

建议实现稳定错误码，例如：

```text
MINERU_UPLOAD_FAILED
MINERU_POLL_TIMEOUT
PDF_PREFLIGHT_TOO_LARGE_SINGLE_PAGE
METADATA_NO_MATCH_SIGNAL
YAML_WRITE_CONFLICT
LLM_RATE_LIMIT
DIALOGUE_WINDOW_INCOMPLETE
```

### 10.10 人工审核与干预点

为了健壮性，流水线不应把所有边界情况都自动删除或失败。建议保留人工干预点：

- `planning/pipeline-review.yaml`: 记录需要人工确认的论文。
- `--pause-on-review`: 遇到高风险不自动继续。
- `--approve-review`: 人工修改 review 文件后继续。

适合进入 review 的情况：

- 元数据只有标题，没有作者/年份，但标题看似重要。
- 多篇论文重复判断置信度低。
- PDF 超限拆分后 chunk 数过多。
- curation 建议移除但论文来自用户手动加入列表。
- reference card 生成成功但无法解析 curation frontmatter。

这能降低自动流水线误删材料的风险。

### 10.11 兼容分布式执行

第一版可以单进程 asyncio，但设计上应避免无法扩展到多进程或远端 worker。

约束：

- worker 之间只通过 state store 和 queue event 传递，不共享不可序列化对象。
- 外部服务 task id 必须持久化。
- 所有任务必须幂等。
- stage 输入输出必须可序列化。
- 文件锁和状态锁要明确边界。

未来如果需要处理几百篇 PDF，可以替换 queue backend：

```text
asyncio.Queue -> SQLite queue -> Redis/RQ/Celery
```

核心 stage 代码不应重写。

### 10.12 文档类型和提示词版本化

文献对话部分后续最可能扩展。需要把文档类型配置化：

```yaml
dialogue_doc_types:
  - literature_matrix
  - research_gap
  - conversation_position
  - methodology_landscape
  - theoretical_framework
  - reading_guide
```

每个 doc type 保存：

- prompt template version。
- expected output tokens。
- citation validation rules。
- integration strategy。
- output filename。

新增一个 doc type 时，不应修改窗口调度器，只应注册 doc type spec。

### 10.13 数据质量门禁

建议增加可配置 quality gate，避免脏数据进入下游：

| Gate | 默认动作 |
|---|---|
| `content.md` 小于最小字节数 | 标记 warning，必要时 retry conversion。 |
| `metadata.md` 缺标题 | 不进入 summary/card。 |
| `reference.bib` 缺 citekey | 生成 fallback citekey 或进入 review。 |
| `reference.md` 无 curation | 默认 keep，但记录 warning。 |
| dialogue 输出引用格式不合格 | 自动 repair；仍失败则窗口 pending。 |
| final literature 文档为空 | 不覆盖已有最终文件，保留 failed integration。 |

这比简单“有文件就跳过”更安全。

### 10.14 安全删除与隔离区

当前 curation remove 会删除 material 目录。为降低误删风险，建议改成两阶段删除：

1. 默认移动到：

   ```text
   materials/rejected/{timestamp}_{folder_name}/
   ```

2. 写入 `rejected-papers.yaml` 和删除 YAML/index 映射。
3. 只有显式 `--purge-rejected` 才物理删除 rejected 目录。

如果必须保持当前“删除目录”的外部语义，也应至少在状态库和日志中保存被删目录 manifest，保证可恢复。

### 10.15 API 与内部导入边界

当前很多脚本直接导入 service 内部函数。重构后应定义公共 API 层：

```text
shared/services/pipeline/api.py
shared/services/reference/api.py
shared/services/paper_processing/api.py
```

脚本入口只调用 API 层，不直接调用深层内部模块。这样可以：

- 降低后续重构影响范围。
- 让测试更容易 mock。
- 明确哪些函数是稳定契约，哪些只是内部实现。

### 10.16 建议新增的工程验收

除功能验收外，增加以下工程验收：

- 任意时刻 kill 进程，重跑后不会产生重复 YAML 条目、重复窗口、半成品覆盖最终文件。
- 删除状态库后，可从 material manifests 和现有产物重建到可继续运行状态。
- 替换 fake MinerU adapter 后，所有 pipeline 测试不访问网络。
- 新增一个 dialogue doc type 时，只改配置和 prompt，不改 orchestrator。
- 新增一个 metadata provider 时，不改 match/rename 逻辑。
- 全部外部服务失败时，已完成的本地产物不丢失，失败项有明确重试命令。

## 11. 验收标准

功能验收：

- 当前所有命令仍可用。
- 当前所有输出文件仍生成。
- 当前所有 flags 语义不变。
- streaming 模式下，已完成转换的论文立即进入下游。
- 单篇失败不阻塞其他论文。
- 中断恢复不重复写 YAML、不重复编号、不重复窗口。

性能验收：

- 大批 PDF 时，首篇 `summary.md` 和 `reference.md` 的生成时间明显早于旧批处理。
- 总耗时不劣于旧流程；在 MinerU 排队明显时应显著降低空等。

一致性验收：

- `merged-papers.yaml` 无重复条目。
- `deprecated/` 和 `failed/` 语义不变。
- `rejected-papers.yaml` 防回流机制不变。
- literature 引用格式全部为 `[编号] @citekey`。

## 12. 风险与缓解

| 风险 | 缓解 |
|---|---|
| 并发 YAML 写入导致重复或损坏 | 匹配/重命名/YAML 更新单 worker 或全局 lock；写文件用临时文件原子替换。 |
| 目录重命名后下游仍持有旧路径 | 事件中传递 material id，路径每步从状态 store 重新解析。 |
| curation 删除目录时 translation/dialogue 已开始 | curation 是进入 translation/dialogue 前的强制 gate。 |
| dialogue 顺序被乱序完成破坏 | accumulator 按编号连续推进，高编号先完成只进入 buffer。 |
| dialogue cache 过早封口导致窗口太碎 | 设置 `dialogue-min-papers-per-window`、token 阈值和 max wait；最终不足阈值只在 upstream closed 时 flush。 |
| 超限 PDF 分片后上下文断裂 | chunk Markdown 合并时保留页码范围和原始顺序；下游仍只看到一个 `content.md`。 |
| 状态文件与真实文件不一致 | 恢复时以文件产物为准，自动修复或标记 inconsistent。 |
| LLM client 过多导致连接/限流问题 | 每类 worker 共享 client，统一 semaphore/rate limiter。 |
| 新入口影响旧用户 | 保留 batch engine 和旧脚本，分阶段切换默认值。 |
| orchestrator 变成新的巨型脚本 | 使用 stage registry、adapter、公共 API 层拆分职责。 |
| 状态 schema 以后难以升级 | 第一版就加入 `schema_version` 和 migration 机制。 |
| 自动删除误伤用户材料 | 两阶段 rejected 隔离区；必要时提供人工 review。 |
| 外部服务 API 变化 | 所有服务通过 adapter 隔离，测试使用 fake adapter。 |

## 13. 建议提交顺序

1. `checkpoint/state` 基础设施和测试。
2. `PDFConverter.convert_batch_stream()`，旧 `convert_batch()` 不变。
3. `process.py` 单篇任务函数抽取，旧批处理调用这些函数。
4. A 阶段 streaming orchestrator。
5. `card_generator.generate_one()`、`curate_one()`、`translate_one()`。
6. B 阶段接入 orchestrator。
7. `DialogueWindowAccumulator` 和 rolling window。
8. CLI 和文档更新。
9. 默认 engine 从 batch 切到 stream。
10. 引入 adapter/registry/schema migration 的工程化收口。

## 14. 最小可交付版本

如果要降低第一轮实现风险，建议先交付最小 streaming 版本：

```text
MinerU streaming -> metadata/match/rename -> summary
```

第一版不接 B 阶段，完成后仍调用现有 `reference_library` 批处理。这样可以先解决最大瓶颈，也能验证状态机、恢复、YAML 锁和单篇推进模型。第二版再接入 card/curation/translation，第三版接 rolling dialogue。
