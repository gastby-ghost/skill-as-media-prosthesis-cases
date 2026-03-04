# 阶段3-4: 检索、分析与总结（整合执行）

## 概述

阶段3-4 使用整合脚本 `run_search_pipeline.py` 一键执行，无需分别调用三个脚本。

**前置条件**：
- 阶段0：奠基性资源识别（已完成）
- 阶段1：奠基性论文定向检索（已完成）
- 阶段2：一般论文检索策略生成（已完成）

## 整合脚本

```bash
uv run python .claude/skills/search-planner/scripts/run_search_pipeline.py \
    --topic-dir topics/<选题名称> \
    --iteration <N>
```

### 参数说明

| 参数 | 必需 | 说明 |
|------|------|------|
| `--topic-dir` | 是 | 选题目录路径 |
| `--iteration` | 是 | 迭代轮次 |
| `--concurrency` | 否 | DeepSeek API 并发数（默认 20） |
| `--skip-search` | 否 | 跳过检索（已有检索结果） |
| `--skip-analysis` | 否 | 跳过智能分析 |
| `--skip-summary` | 否 | 跳过检索总结生成 |

### 常用场景

```bash
# 场景1: 完整执行（检索 + 分析 + 总结）
uv run python .claude/skills/search-planner/scripts/run_search_pipeline.py \
    --topic-dir topics/选题名称 \
    --iteration 1

# 场景2: 已有检索结果，只执行分析+总结
uv run python .claude/skills/search-planner/scripts/run_search_pipeline.py \
    --topic-dir topics/选题名称 \
    --iteration 1 \
    --skip-search

# 场景3: 只执行论文分析
uv run python .claude/skills/search-planner/scripts/run_search_pipeline.py \
    --topic-dir topics/选题名称 \
    --iteration 1 \
    --skip-search --skip-summary
```

## 输入输出

| 步骤 | 输入 | 输出 |
|------|------|------|
| 检索 | `search_tasks.json` | `*.yaml`（检索结果） |
| 分析 | `*.yaml` | `*.yaml`（添加 grade/reason，删除 P2/P3） |
| 总结 | `*.yaml` + `search-strategy-v{N}.md` | `search-summary-v{N}.md` |

## 执行流程

```
检索: 执行检索（CNKI + S2）
    ↓
分析: 智能分析（DeepSeek API，20并发）
    ├─ 添加 grade 和 reason 字段
    └─ 删除 P2/P3 论文
    ↓
总结: 生成检索总结
    └─ search-summary-v{N}.md
```

## 执行方式

直接运行整合脚本即可。

## 执行时间

- **预期时间**：5-15分钟（取决于检索结果数量）
