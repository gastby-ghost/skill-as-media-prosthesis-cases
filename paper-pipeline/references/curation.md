# 论文筛选流程（Curation）

## 概述

筛选流程在素材卡片（reference.md）生成后自动执行，移除与本研究方案匹配度低的论文。核心思路：**评估嵌入卡片生成 prompt，零额外 LLM 调用**。

## 流程

```
PDF → content.md → reference.md（含研究价值判定）
                     ↓ 自动清理：移除 "建议移除" 的论文
                     ↓ 保留的 → 文献对话
```

## 评估维度

卡片模板中新增"研究价值判定"部分，LLM 在深入分析全文后做出判定：

| 字段 | 含义 |
|------|------|
| `curation` | `keep`（保留）或 `remove`（建议移除） |
| `curation_reason` | 一句话理由 |
| 对本研究的核心贡献 | 这篇论文能为本研究提供什么独特价值 |
| 保留建议 | 保留 / 建议移除 |
| 判定理由 | 基于论文内容与研究问题的匹配度 |

**判定原则**：锚定在"与**本**研究方案的匹配度"，不是论文自身学术水平。

## 清理范围

当论文被判定为"移除"时，`curate_cards()` 自动执行：

1. 删除 `materials/{NNN}_*/` 目录（shutil.rmtree）
2. 从 `merged-papers.yaml` 移除对应条目
3. 添加到 `planning/rejected-papers.yaml` 黑名单
4. 更新 `materials-index.json` 移除对应条目
5. 重建 HTML 下载页（如 paper_downloader.py 可用）

## 黑名单机制

`planning/rejected-papers.yaml` 记录所有被移除的论文：

```yaml
rejected_papers:
  - paper_key: "doi:10.1234/xxx"
    title: "论文标题"
    rejected_at: "2026-04-20T10:00:00"
    reason: "与核心研究问题仅间接相关"
```

### 防重现

以下脚本加载黑名单并跳过已拒绝论文：
- `merge_search_results.py` — 合并检索结果时
- `sync_materials_to_yaml.py` — 同步 materials 目录时

## 独立筛选脚本

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.curate_papers topics/{选题}

# --dry-run         只输出评估报告
# --force           全量重新评估（重生成卡片 + 筛选）
# --restore <key>   从黑名单恢复指定论文
# --list-rejected   显示当前黑名单
```

### 典型使用场景

| 场景 | 命令 |
|------|------|
| 查看当前筛选报告 | `--dry-run` |
| research-proposal 变更后重评估 | `--force` |
| 恢复误删论文 | `--restore "doi:10.xxx"` |
| 查看黑名单 | `--list-rejected` |

## 跳过筛选

```bash
PYTHONPATH=".claude/skills" uv run python -m shared.scripts.reference_library topics/{选题} --no-curate
```

## 公共模块

`shared.lib.utils.paper_identity` 提供统一函数：

| 函数 | 用途 |
|------|------|
| `paper_key(paper)` | 计算论文唯一标识（DOI > arXiv > title） |
| `load_rejected_papers(planning_dir)` | 加载黑名单为 set |
| `add_to_rejected(...)` | 添加到黑名单 |
| `remove_from_rejected(...)` | 从黑名单移除 |
| `normalize_title(title)` | 标题归一化 |
| `normalize_scalar(value)` | 标量归一化 |
