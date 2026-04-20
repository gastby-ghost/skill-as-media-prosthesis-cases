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

## 常见问题

### 路径错误导致 YAML 未更新
在项目根目录运行命令时，相对路径指向错误位置。使用完整路径或 cd 到正确目录。

### 材料被放到非选题目录
`--output` 指向了错误目录。使用 `--yaml` 自动推断 `--output`，无需手动指定。
