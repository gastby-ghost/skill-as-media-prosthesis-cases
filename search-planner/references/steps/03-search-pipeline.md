# 阶段2-4: 检索、分析与总结（整合执行）

## 概述

阶段2-4 使用整合脚本 `run_search_pipeline.py` 一键执行，无需分别调用三个脚本。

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
| `--skip-search` | 否 | 跳过阶段2（已有检索结果） |
| `--skip-analysis` | 否 | 跳过阶段3 |
| `--skip-summary` | 否 | 跳过阶段4 |

### 常用场景

```bash
# 场景1: 完整执行（阶段2-4）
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

| 阶段 | 输入 | 输出 |
|------|------|------|
| 阶段2 | `search_tasks.json` | `*.yaml`（检索结果） |
| 阶段3 | `*.yaml` | `*.yaml`（添加 grade/reason，删除 P2/P3） |
| 阶段4 | `*.yaml` + `search-strategy-v{N}.md` | `search-summary-v{N}.md` |

## 执行流程

```
阶段2: 执行检索（CNKI + S2）
    ↓
阶段3: 智能分析（DeepSeek API，20并发）
    ├─ 添加 grade 和 reason 字段
    └─ 删除 P2/P3 论文
    ↓
阶段4: 生成检索总结
    └─ search-summary-v{N}.md
```

## 执行方式

- **是否使用 subagent**: 是（必须）
- **原因**: 检索+分析+生成是完整流程，不应占用主任务上下文

## 执行时间

- **预期时间**：5-15分钟（取决于检索结果数量）
- **建议超时**：**30分钟**（1800000ms）

## 正确用法

```python
Task(
    subagent_type="Bash",
    prompt="""执行查找并分析任务（阶段2-4）：

**当前状态**：
- 选题目录：{topic_dir}
- 迭代轮次：{iteration}

**执行命令**：
uv run python /home/shan/Humans_Mechines_Evolution/.claude/skills/search-planner/scripts/run_search_pipeline.py \\
    --topic-dir {topic_dir} \\
    --iteration {iteration}
""",
    description="执行检索+分析+总结流程"
)
```

**注意**：
- 使用**绝对路径**调用脚本，避免路径解析问题
- `topic_dir` 使用完整路径（如 `/home/shan/Humans_Mechines_Evolution/topics/选题名称`）
- 无需在 Task 中设置超时，subagent 会自动处理长时间任务
```
