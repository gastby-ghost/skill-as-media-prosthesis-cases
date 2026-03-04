# 阶段1: 奠基性论文元数据检索

## 核心概念

**奠基性论文检索 = 基于已知标题精准获取元数据**：

| 维度 | 说明 |
|------|------|
| **目的** | 基于已知标题精准检索，获取完整元数据 |
| **检索策略** | 基于标题 + 作者精准检索 |
| **输出** | 完整元数据（DOI、摘要、引用数） |

## 输入输出

**输入**：`planning/foundational-resources.md`（阶段0输出）

**输出**：
- `planning/foundational-summary.md` - 元数据检索总结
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
阶段0: 从 foundational-resources.md 提取论文列表
   └─ 输出: 待检索论文列表（标题+作者）
   ↓
阶段1a: 精准检索（基于标题+作者）
   └─ 输出: temp/foundational/*.yaml
   ↓
阶段1b: 合并元数据
   └─ 输出: foundational-papers.yaml
   ↓
阶段1c: 生成元数据检索总结
   └─ 输出: foundational-summary.md
```

## 执行方式

直接运行整合脚本即可。

## 检索策略

### 核心原则

1. **基于已知信息**：AI 已经知道论文的标题和作者
2. **精准检索**：使用标题 + 作者进行精准匹配
3. **多源获取**：同时从 CNKI 和 Semantic Scholar 获取元数据

### 检索式格式

**CNKI**：
- 使用 `(TI=标题 OR TI=标题中的关键词)` 格式
- 可选添加作者限制：`AU=作者名`
- 示例：`TI="News framing" OR TI=新闻框架`

**Semantic Scholar**：
- 使用标题或 DOI 进行精准检索
- 示例：`"News framing: Theory and typology"` 或 DOI

### 目标元数据

| 字段 | 说明 | 用途 |
|------|------|------|
| DOI | 数字对象标识符 | 论文唯一标识 |
| abstract | 完整摘要 | 文献矩阵填充 |
| citationCount | 引用数 | 评估论文影响力 |
| keywords | 关键词 | 主题分类 |

## 与一般论文检索的区别

| 维度 | 奠基性论文（阶段1） | 一般论文（阶段2） |
|------|---------------------|-------------------|
| 检索策略 | 基于已知标题精准检索 | 主题词组合广泛检索 |
| 目的 | 获取完整元数据 | 发现新论文 |
| 检索方式 | 标题/作者精准匹配 | 关键词组合 |
| 结果数量 | 已知论文数量 | 50-200 篇/轮 |
| 迭代 | 不迭代 | 可能多次 |

## 关键设计

1. **为什么基于标题检索？** - AI 已经知道论文标题，检索目的是获取完整元数据
2. **为什么不需要 DeepSeek 筛选？** - 论文已经是奠基性论文，无需再次筛选
3. **为什么需要多源获取？** - CNKI 和 S2 互补，获取更完整的信息

## 下一步

进入 **[阶段2: 一般论文检索策略生成](02-retrieval-strategy.md)**。
