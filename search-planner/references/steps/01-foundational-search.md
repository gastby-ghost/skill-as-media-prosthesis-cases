# 阶段1: 奠基性论文定向检索（v0 版检索）

## 核心概念

**奠基性论文检索 = v0 版检索**：

| 维度 | 说明 |
|------|------|
| **目的** | 找到奠基性论文 + DeepSeek 验证 + 生成总结 |
| **检索策略** | 核心概念/关键词（**不限制作者和年份**） |
| **评级标准** | **P1 以上保留**（相关性足够即可） |
| **输出** | 论文列表 + v0 总结（指导后续检索） |

## 输入输出

**输入**：`planning/foundational-resources.md`（阶段0输出）

**输出**：
- `planning/foundational-summary.md` - v0 版总结
- `planning/temp/foundational/*.yaml` - 检索结果（中间文件）

## 整合脚本

```bash
uv run python .claude/skills/search-planner/scripts/run_foundational_search.py \
    --topic-dir topics/<选题名称>
```

### 参数

| 参数 | 说明 |
|------|------|
| `--skip-generate` | 跳过检索任务生成（已有 search_tasks.json） |
| `--skip-search` | 跳过检索（已有结果） |
| `--skip-analysis` | 跳过智能分析 |
| `--skip-summary` | 跳过总结生成 |

## 执行流程

```
阶段0: 生成检索任务（DeepSeek API）
   └─ 输出: temp/foundational/search_tasks.json
   ↓
阶段1a: 执行检索（CNKI + S2）
   └─ 输出: temp/foundational/*.yaml
   ↓
阶段1b: 智能分析（DeepSeek API，P1 以上保留）
   └─ 更新: *.yaml（含 grade/reason）
   ↓
阶段1c: 合并论文
   └─ 输出: foundational-papers.yaml
   ↓
阶段1d: 生成 v0 版总结
   └─ 输出: foundational-summary.md
```

## 执行方式

- **是否使用 subagent**: **是（必须）**
- **原因**: 检索任务生成 + 检索 + 分析 + 总结是完整流程

## 检索式生成（自动）

脚本 `generate_foundational_tasks.py` 自动根据 `foundational-resources.md` 生成检索式。

**原则**：
- 用核心概念/关键词组合
- 不限制作者、年份、关键词数量

**CNKI**: `(TI=概念1 OR KY=概念1) AND (TI=概念2 OR KY=概念2)`
**S2**: `"概念1" AND "概念2"`

## 与一般论文检索的区别

| 维度 | v0 版（阶段1） | 一般论文（阶段2） |
|------|----------------|-------------------|
| 检索策略 | 核心概念（宽泛） | 主题词组合（系统化） |
| 时间范围 | 不限制 | 2010-至今 |
| 结果数量 | 10-50 篇 | 50-200 篇/轮 |
| 整合脚本 | `run_foundational_search.py` | `run_search_pipeline.py` |
| 迭代 | 不迭代 | 可能多次 |

## 关键设计

1. **为什么不限制作者/年份？** - 信息不准确会导致检索失败，不如放宽后用 DeepSeek 筛选
2. **为什么是 P1 以上？** - 只要相关性足够即可，不必精确
3. **为什么需要总结？** - 指导后续一般论文检索策略

## 下一步

进入 **[阶段2: 一般论文检索策略生成](02-retrieval-strategy.md)**。
