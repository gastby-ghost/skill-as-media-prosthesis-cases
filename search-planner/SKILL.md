---
name: search-planner
description: 智能检索执行系统 - Claude 直接调用 CNKI 和 Semantic Scholar 检索工具，智能分析论文质量并自动删除低质量论文。使用场景：(1) 执行文献检索并生成必读书目清单，(2) 迭代优化检索策略直到达到质量目标，(3) 合并多轮检索结果并去重，(4) 批量下载高质量论文。触发命令：「检索执行 [选题名称]」、「检索执行 [选题名称] --iteration [N]」、「检索执行 @topics/xxx」
---

# Search Planner - 智能检索执行系统

## 核心功能

智能检索执行系统，基于项目上下文自动执行文献检索：

- 动态生成中英文检索策略
- 直接调用 CNKI 和 Semantic Scholar 检索工具
- 使用 DeepSeek API 并发分析论文质量（20并发）
- **自动删除 P2/P3 论文**，原文件只保留 P0/P1
- **自动判断是否继续迭代**（无需用户确认）
- 最终合并后由用户审查确认才下载

## 触发命令

```bash
# 执行检索
检索执行 [选题名称]

# 指定迭代轮次
检索执行 [选题名称] --iteration 2

# 基于 topic 目录
检索执行 @topics/xxx
```

## 快速开始

### 3步完成文献检索

1. **生成检索策略**
   ```
   Claude 自动分析研究问题 → 生成中英文检索式
   ```

2. **查找并分析**
   ```
   执行检索（CNKI + S2） → 智能分析（DeepSeek） → 生成书籍清单 + 检索总结
   ```

3. **自动迭代 + 最终下载**
   ```
   基于检索总结自动判断是否继续 → 达标后合并 → 用户审查 → 下载
   ```

**无需手动干预**：迭代过程全自动，只需最终审查和确认下载

## 工作流程概览

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. 生成检索策略（Claude）                                         │
│    参见：[02-retrieval-strategy.md](references/steps/02-retrieval-strategy.md) │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. 查找并分析（⚠️ 必须使用 subagent）                            │
│    参见：[03-execution-quality-analysis.md](references/steps/03-execution-quality-analysis.md) │
│    ├─ Subagent 自主读取检索策略文档并执行完整流程                │
│    ├─ 执行检索（CNKI + Semantic Scholar）                       │
│    ├─ 智能分析（DeepSeek API并发，自动删除P2/P3）                │
│    ├─ 生成必读书籍清单（基于论文引用提取）                       │
│    └─ 生成检索总结（为优化决策提供上下文）                       │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. 自动优化与迭代（Claude 自动判断，无需用户确认）               │
│    参见：[04-optimization-decision.md](references/steps/04-optimization-decision.md) │
│    ├─ 评估检索质量（论文数量 + P0/P1比例）                       │
│    ├─ 识别研究空白与覆盖不足                                     │
│    └─ 决定优化策略：                                             │
│       ├─ ✅ 达标 → 停止迭代，进入下一步                          │
│       └─ ⚠️ 未达标 → 回到步骤1，生成优化后的检索策略（循环）     │
└────────────────────────────┬────────────────────────────────────┘
                             ↓ (达标后)
┌─────────────────────────────────────────────────────────────────┐
│ 4. 最终合并（所有迭代）                                          │
│    参见：[05-merge-download.md](references/steps/05-merge-download.md) │
│    ├─ 合并所有迭代的 P0/P1 论文                                  │
│    └─ 去重并输出 merged-papers.yaml                             │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. 用户审查与确认（⚠️ 必须执行）                                  │
│    └─ 用户审查 merged-papers.yaml 并确认                        │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 6. 下载论文（需用户确认）                                        │
│    └─ 批量下载 P0/P1 论文到 material/ 目录                      │
└─────────────────────────────────────────────────────────────────┘
```

**迭代循环**：步骤1 → 步骤2 → 步骤3 → （如需继续）→ 步骤1

## 论文等级标准

| 等级 | 定义 | 处理方式 |
|------|------|----------|
| **P0 核心必读** | 奠基性文献、开创性理论/方法 | **保留**，必须下载并精读 |
| **P1 重要参考** | 重要理论补充、论证扎实 | **保留**，建议下载并阅读 |
| **P2 相关文献** | 主题相关但贡献有限 | **自动删除** |
| **P3 不相关** | 主题偏离、质量不足 | **自动删除** |

**详细评估标准**：见 [paper-grading.md](references/paper-grading.md)

## 输出文件

### 迭代目录（每轮独立）
| 路径 | 内容 |
|------|------|
| `planning/temp/iter-{N}/*.yaml` | 第N轮检索结果（**仅P0/P1**） |
| `planning/temp/iter-{N}/analysis_summary.json` | 分析摘要（含完整论文信息） |
| `planning/books-reading-list-v{N}.md` | 必读书籍清单 |
| `planning/search-summary-v{N}.md` | 检索信息总结 |

### 最终文件（用户审查后下载）
| 路径 | 内容 |
|------|------|
| `planning/merged-papers.yaml` | 所有迭代的P0/P1论文（已去重）|

**重要特性**：
- ✅ 每轮独立隔离（`temp/iter-{N}/`）
- ✅ 自动删除低质量论文
- ✅ 生成书籍清单（指导深度阅读）
- ✅ 生成检索总结（为优化决策提供上下文）
- ✅ 自动迭代优化
- ✅ 用户最终审查确认

## 详细文档

### 环境准备（首次使用）
参见：[01-environment-setup.md](references/steps/01-environment-setup.md)

### 各阶段详细流程
1. **生成检索策略**：[02-retrieval-strategy.md](references/steps/02-retrieval-strategy.md)
2. **查找并分析**：[03-execution-quality-analysis.md](references/steps/03-execution-quality-analysis.md)
   - 执行检索（CNKI + Semantic Scholar）
   - 智能分析（DeepSeek API并发，自动删除P2/P3）
   - 生成必读书籍清单
   - 生成检索总结
3. **优化决策**：[04-optimization-decision.md](references/steps/04-optimization-decision.md)
4. **合并与下载**：[05-merge-download.md](references/steps/05-merge-download.md)

### 文件管理
**迭代目录结构**：见 [06-iteration-management.md](references/steps/06-iteration-management.md)

### 工具使用文档
- **CNKI 工具**：[cnki-tool.md](references/cnki-tool.md)
- **Semantic Scholar 工具**：[s2-tool.md](references/s2-tool.md)
- **论文评级标准**：[paper-grading.md](references/paper-grading.md)
- **检索策略模板**：[retrieval-strategies.md](references/retrieval-strategies.md)

## 关键设计原则

### ⚠️ 必须使用 subagent 的场景

**查找并分析（阶段2）**
- 主任务需要维护长对话上下文
- 检索+分析+生成清单是完整流程，不应占用主上下文
- subagent 可自主读取检索策略文档并执行全流程
- 包含：执行检索、智能分析、生成书籍清单、生成检索总结

**正确用法**：
```python
# 查找并分析（阶段2）
Task(
    subagent_type="Bash",
    prompt=f"""
执行查找并分析任务（阶段2）：

**当前状态**：
- 选题名称：{topic_name}
- 迭代轮次：{iteration}
- 检索策略：planning/search-strategy-v{iteration}.md

**任务目标**：
1. 读取检索策略文档
2. 生成检索任务配置 JSON
3. 调用批量检索执行器脚本
4. 执行智能分析（DeepSeek API）
5. 生成必读书籍清单和检索总结
"""
)
```

**说明**：subagent 会自主读取检索策略文档，生成配置 JSON，然后调用批量检索执行器脚本来完成检索。

**错误用法**：
```python
# ❌ 不要在主任务中直接调用检索工具或脚本
# cnki_search_tool.search(...)
# python .claude/skills/search-planner/scripts/cnki-search-tool ...

# ❌ 不要在主任务中逐步执行每个阶段
# 这样会占用主上下文，无法维护长对话历史

# ✅ 应该调用批量检索执行器，让它自主读取配置并执行
```

### 迭代循环流程

**优化决策（阶段3）不使用 subagent**，由 Claude 主任务直接判断：

1. **读取检索总结**：`planning/search-summary-vN.md`
2. **评估检索质量**：
   - 数量充足性（原始检索结果是否 ≥ 50篇）
   - 质量命中率（P0+P1 比例是否 ≥ 30%）
   - 迭代优化效果（连续2轮P0+P1增长情况）
3. **决定是否继续**：
   - ✅ 达标 → 进入下一步（合并）
   - ⚠️ 未达标 → 生成优化后的检索策略，继续迭代

**迭代循环**：步骤1 → 步骤2 → 步骤3 → （如需继续）→ 步骤1

### 串行执行检索

避免同时调用多个工具导致限流：
1. 先执行所有 CNKI 检索（一个接一个）
2. 等 CNKI 全部完成，再执行 Semantic Scholar 检索（一个接一个）
3. ❌ 不要同时执行 CNKI 和 Semantic Scholar
4. ❌ 不要同时执行多个检索式

### 自动迭代优化

系统自动判断是否继续迭代，无需用户确认：
- **数量达标**：高质量论文（P0+P1）≥ 预期目标的 80%
- **质量饱和**：连续 2 轮高质量论文增长 < 10%
- **检索耗尽**：连续 2 轮新增高质量论文 < 3 篇

### 用户确认环节

只有两个环节需要用户确认：
1. **最终合并后**：审查 `merged-papers.yaml` 并确认
2. **下载前**：确认是否开始批量下载
