---
name: search-planner
description: 智能检索执行系统 - Claude 直接调用 CNKI 和 Semantic Scholar 检索工具，智能分析论文质量并自动删除低质量论文。触发命令：「检索执行 @topics/xxx」
---

# Search Planner - 智能检索执行系统

## 核心功能

- **阶段0**：奠基性资源识别（从已知引用提取）
- **阶段1**：奠基性论文元数据检索（获取完整元数据）
- **阶段2-4**：一般论文检索 + 分析 + 总结
- **阶段5**：覆盖度评估与优化决策
- **阶段6-7**：合并与下载

## 触发命令

```bash
检索执行 @topics/选题名称
```

## 工作流程

```
阶段0. 奠基性资源识别（从已知引用提取）→ foundational-resources.md
   ↓
阶段1. 奠基性论文元数据检索 → foundational-papers.yaml + foundational-summary.md
   ↓
阶段2. 检索策略生成 → search-strategy-v{N}.md
   ↓
阶段3-4. 检索+分析
   ↓
阶段5. 覆盖度评估 → 继续迭代或合并
   ↓
阶段6-7. 合并 + 下载
```

**详细文档**：[00-workflow-overview.md](references/steps/00-workflow-overview.md)

## 奠基性 vs 一般资源

| 维度 | 奠基性资源（阶段0-1） | 一般资源（阶段2-5） |
|------|----------------------|---------------------|
| **识别方式** | AI 基于领域知识直接给出 | 通过检索发现 |
| **检索目的** | 获取完整元数据（DOI、摘要） | 发现新论文 |
| **检索策略** | 基于已知标题精准检索 | 主题词组合（系统化） |
| **时间范围** | 不限制 | 2010-至今 |
| **评级方式** | 无需评级（AI已知） | DeepSeek 分析 |

## 论文等级标准

| 等级 | 定义 | 处理方式 |
|------|------|----------|
| **P0** | 奠基性文献、开创性理论/方法 | 保留，精读 |
| **P1** | 重要理论补充、论证扎实 | 保留，阅读 |
| **P2** | 主题相关但贡献有限 | 自动删除 |
| **P3** | 主题偏离、质量不足 | 自动删除 |

## 输出文件

- `planning/foundational-resources.md` - 奠基性书籍和论文候选
- `planning/temp/foundational/*.yaml` - 奠基性论文
- `planning/temp/iter-{N}/*.yaml` - 第N轮检索结果（仅P0/P1）
- `planning/search-summary-v{N}.md` - 检索总结
- `planning/merged-papers.yaml` - 最终合并

## 整合脚本

> **所有脚本位于 `shared/scripts/` 目录**，详见 [shared/CLAUDE.md](../shared/CLAUDE.md)

### 超时配置

> **⚠️ 重要**：知网检索可能因网络或反爬检测导致长时间等待。所有检索脚本默认使用 **20 分钟超时**。
>
> - 如遇超时，可使用 `--timeout` 参数延长（如 `--timeout 1800` 设为 30 分钟）
> - 知网页面加载和结果等待默认 **60 秒**超时

### 阶段1（奠基性论文检索）
```bash
cd /home/shan/Humans_Mechines_Evolution
PYTHONPATH=/home/shan/Humans_Mechines_Evolution/.claude/skills \
uv run python -m shared.scripts.foundational_search_pipeline \
    --topic-dir topics/<选题名称>
```

### 阶段3-4（一般论文检索）
```bash
cd /home/shan/Humans_Mechines_Evolution
PYTHONPATH=/home/shan/Humans_Mechines_Evolution/.claude/skills \
uv run python -m shared.scripts.search_pipeline \
    --topic-dir topics/<选题名称> \
    --iteration <N>
```

## 阶段详细文档

| 阶段 | 任务 | 参考文档 |
|------|------|----------|
| 阶段0 | 奠基性资源识别 | [00-foundational-resources.md](references/steps/00-foundational-resources.md) |
| 阶段1 | 奠基性论文检索 | [01-foundational-search.md](references/steps/01-foundational-search.md) |
| 阶段2 | 检索策略生成 | [02-retrieval-strategy.md](references/steps/02-retrieval-strategy.md) |
| 阶段3-4 | 检索+分析 | [03-search-pipeline.md](references/steps/03-search-pipeline.md) |
| 阶段5 | 覆盖度评估 | [06-optimization-decision.md](references/steps/06-optimization-decision.md) |
| 阶段6-7 | 合并与下载 | [07-merge-download.md](references/steps/07-merge-download.md) |

## 停止条件

1. 覆盖度达标：所有预设方向都有充分覆盖
2. 质量饱和：连续 2 轮高质量论文增长 < 10%
3. 检索策略穷尽：所有预设方向都已尝试
4. 总量未超限：累计高质量论文 ≤ 300 篇

## 用户确认环节

1. **阶段6**：审查 `planning/merged-papers.yaml`
2. **阶段7**：浏览器下载论文
