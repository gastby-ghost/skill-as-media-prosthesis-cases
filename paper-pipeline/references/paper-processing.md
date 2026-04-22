# 阶段A: 论文处理详细文档

## 6 阶段流水线

`shared/scripts/process.py` 实现 6 阶段管道：

| 阶段 | 功能 |
|------|------|
| Stage 0 | 扫描 PDF，复制到 materials/ 并编号 (001/, 002/...) |
| Stage 0.5 | arXiv 版本去重（保留最新版，旧版移至 deprecated/） |
| Stage 1 | PDF → content.md（MinerU，可配置并发） |
| Stage 2 | 加载 YAML 元数据，预匹配，提取未匹配论文元数据（API） |
| Stage 3 | 匹配 + 统一重命名（YAML 匹配、元数据匹配、去重、失败移至 failed/） |
| Stage 4 | 结构验证 + qa/ 目录初始化 |
| Stage 5 | DeepSeek API 生成 summary.md |

**默认增量**：跳过已处理论文（除非 `--force`）。

**默认恢复**：断点恢复默认开启。进程被 Ctrl+C、终端关闭、网络错误或 API 超时中断后，重新运行同一条命令即可从已有产物继续。

## 两种模式

### 独立模式
无需选题，任意 PDF 目录即可处理：
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder ./articles/李卫东文献/ --output ./articles/李卫东文献/materials/
```

### 选题模式
当 `--yaml` 指向 `topics/{topic}/planning/merged-papers.yaml` 时，`--output` 自动推断为 `topics/{topic}/materials/`。
```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"
```

## CLI 参数

| 参数 | 说明 |
|------|------|
| `--pdf-folder` | PDF 文件夹路径（必填） |
| `--yaml` | merged-papers.yaml 路径（可选，启用选题模式） |
| `--output` | 输出目录（可由 --yaml 自动推断） |
| `--force` | 强制重新处理所有论文 |
| `--keep-low-grade` | 保留低评级论文 |
| `--research-context` | 研究上下文描述 |
| `--skip-unmatched` | 跳过未匹配论文 |
| `--max-concurrent` | 最大并发数 |
| `--timeout` | 超时时间 |
| `--log-level` | 日志级别 |
| `--no-resume` | 关闭默认断点恢复 |
| `--summary-model` | 摘要模型，默认 `reasoner` |
| `--summary-llm-weight` | 摘要请求占用的全局 LLM 并发槽权重，默认 `1` |

## 中断恢复机制

阶段A会把状态写到 `{output}/logs/paper-pipeline-state.sqlite`，并在材料目录写入 source marker 记录源 PDF。恢复时会同时参考状态库、PDF 指纹和文件产物：

| 已有产物 | 恢复行为 |
|----------|----------|
| `.source-pdf.json` | 复用已有材料目录，不重新复制 PDF |
| `content.md` + `.content-source.json` | marker 与源 PDF 指纹一致时跳过 MinerU 转换 |
| `metadata.md` + `reference.bib` | 视为已匹配/重命名完成 |
| `qa/` | 视为结构初始化完成 |
| `summary.md` + `.summary-source.json` | marker 与源 PDF 指纹一致时跳过摘要生成 |

恢复时的推荐做法：

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process \
  --pdf-folder "topics/{选题}/planning/articles/" \
  --yaml "topics/{选题}/planning/merged-papers.yaml"
```

注意事项：

- 恢复时不要加 `--force`；`--force` 会强制重做已有产物。
- 若要彻底从头处理，使用 `--no-resume`，并根据需要清理旧的 `materials/` 或状态文件。
- 如果中断发生在旧版本运行中，旧材料目录可能没有 source marker；先运行 `process_repair` 审计，避免复用 PDF/content/summary 错配的旧产物。
- 状态库损坏时，可以删除 `{output}/logs/paper-pipeline-state.sqlite` 后重新运行；已有 `content.md`、`summary.md` 等文件仍会被用于修复状态。
- 查看状态汇总：

```bash
sqlite3 {output}/logs/paper-pipeline-state.sqlite \
  "SELECT status, COUNT(*) FROM paper_state GROUP BY status;"
```

## materials 审计和修复

当目录编号超过源 PDF 数量、续跑后出现裸数字目录、或怀疑 `PDF/content.md/metadata.md` 错配时，先运行 dry-run：

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process_repair \
  --materials "topics/{选题}/materials" \
  --pdf-folder "topics/{选题}/planning/articles"
```

报告写入 `{materials}/logs/process-repair-*.md` 和同名 JSON。常见 finding：

| finding | 含义 |
|---------|------|
| `DUPLICATE_SOURCE_DIRECTORY` | 多个材料目录包含同一个源 PDF |
| `SOURCE_MARKER_MISSING` | 目录可通过 PDF 指纹匹配源 PDF，但缺少 `.source-pdf.json` |
| `CONTENT_UNTRUSTED` | `content.md` 缺少或不匹配 `.content-source.json`，不能证明来自当前 PDF |
| `SUMMARY_UNTRUSTED` | `summary.md` 缺少或不匹配 `.summary-source.json` |

确认报告后，可显式执行修复：

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.process_repair \
  --materials "topics/{选题}/materials" \
  --pdf-folder "topics/{选题}/planning/articles" \
  --apply --drop-untrusted-artifacts --quarantine-duplicates
```

`--apply` 会写入/刷新 source marker；`--drop-untrusted-artifacts` 会把无法证明来源的 `content.md`、`summary.md`、`metadata.md` 等移入 `.stale-artifacts/`；`--quarantine-duplicates` 会把重复目录移入 `deprecated/duplicates-*`。

## 常见问题

### 路径错误导致 YAML 未更新
在项目根目录运行命令时，相对路径指向错误位置。使用完整路径或 cd 到正确目录。

### 材料被放到非选题目录
`--output` 指向了错误目录。使用 `--yaml` 自动推断 `--output`，无需手动指定。
