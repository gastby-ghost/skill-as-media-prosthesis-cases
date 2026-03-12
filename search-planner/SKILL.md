---
name: search-planner
description: 智能检索执行系统 - Claude 直接调用 CNKI 和 Semantic Scholar 检索工具，智能分析论文质量并自动删除低质量论文。触发命令：「检索执行 @topics/xxx」
---

# Search Planner

## 核心功能

| 阶段 | 任务 | 执行方式 |
|------|------|----------|
| 0 | 奠基性资源识别 | Claude |
| 1 | 奠基性论文检索 | 脚本 |
| 2 | 检索策略生成 | Claude |
| 3 | 检索+分析 | 脚本 |
| 4 | 覆盖度评估 | Claude |
| 5 | 合并与下载 | 脚本+用户 |

## 触发命令

```bash
检索执行 @topics/选题名称
```

## 工作流程

```
阶段0 → foundational-resources.md
  ↓
阶段1 → temp/foundational/*.yaml
  ↓
阶段2 → search-strategy-v{N}.md
  ↓
阶段3 → temp/iter-{N}/*.yaml + search-summary-v{N}.md
  ↓
阶段4 → 决策（继续/停止）
  ↓ (达标后)
阶段5 → merged-papers.yaml + 下载
```

## 阶段详解

### 阶段0: 奠基性资源识别

| 项目 | 内容 |
|------|------|
| **输入** | `exploration/research-proposal.md`, `exploration/idea-log.md` |
| **执行** | Claude 基于领域知识直接识别奠基性书籍和论文 |
| **输出** | `planning/foundational-resources.md` |

### 阶段1: 奠基性论文检索

| 项目 | 内容 |
|------|------|
| **前置** | 有 `planning/foundational-resources.md` |
| **输入** | `planning/foundational-resources.md` |
| **执行** | `foundational_search_pipeline` 脚本精准检索 |
| **输出** | `planning/temp/foundational/foundational-papers.yaml` |

```bash
PYTHONPATH=/home/shan/Humans_Mechines_Evolution/.claude/skills \
uv run python -m shared.scripts.foundational_search_pipeline \
    --topic-dir topics/<选题名称>
```

### 阶段2: 检索策略生成

| 项目 | 内容 |
|------|------|
| **输入** | `planning/foundational-resources.md`, `exploration/*` |
| **执行** | Claude 生成主题词组合检索策略 |
| **输出** | `planning/search-strategy-v{N}.md` |

### 阶段3: 检索+分析（合并原3-4）

| 项目 | 内容 |
|------|------|
| **输入** | `planning/search-strategy-v{N}.md` |
| **执行** | `search_pipeline` 脚本执行检索+DeepSeek分析 |
| **输出** | `planning/temp/iter-{N}/*.yaml`（仅P0/P1）, `planning/search-summary-v{N}.md` |

```bash
PYTHONPATH=/home/shan/Humans_Mechines_Evolution/.claude/skills \
uv run python -m shared.scripts.search_pipeline \
    --topic-dir topics/<选题名称> \
    --iteration <N>
```

### 阶段4: 覆盖度评估

| 项目 | 内容 |
|------|------|
| **输入** | `planning/search-summary-v{N}.md` |
| **执行** | Claude 评估覆盖度，决定是否继续迭代 |
| **输出** | 决策（继续/停止） |

**停止条件**：
1. 覆盖度达标：所有预设方向都有充分覆盖
2. 质量饱和：连续2轮高质量论文增长<10%
3. 总量未超限：累计P0+P1 ≤300篇

### 阶段5: 合并与下载（合并原6-7）

| 项目 | 内容 |
|------|------|
| **输入** | `temp/foundational/`, `temp/iter-*/` |
| **执行** | 脚本合并+用户浏览器下载 |
| **输出** | `planning/merged-papers.yaml`, `planning/merged-papers-download.html` |

## 论文等级

| 等级 | 定义 | 处理 |
|------|------|------|
| P0 | 奠基性文献 | 保留 |
| P1 | 重要理论补充 | 保留 |
| P2/P3 | 贡献有限/质量不足 | 自动删除 |

## 输出文件

- `planning/foundational-resources.md` - 奠基性资源
- `planning/temp/foundational/foundational-papers.yaml` - 奠基性论文
- `planning/temp/iter-{N}/*.yaml` - 第N轮检索结果
- `planning/search-summary-v{N}.md` - 检索总结
- `planning/merged-papers.yaml` - 最终合并

## 详细文档

| 阶段 | 参考文档 |
|------|----------|
| 0 | [00-foundational-resources.md](references/steps/00-foundational-resources.md) |
| 1 | [01-foundational-search.md](references/steps/01-foundational-search.md) |
| 2 | [02-retrieval-strategy.md](references/steps/02-retrieval-strategy.md) |
| 3 | [03-search-pipeline.md](references/steps/03-search-pipeline.md) |
| 4 | [06-optimization-decision.md](references/steps/06-optimization-decision.md) |
| 5 | [07-merge-download.md](references/steps/07-merge-download.md) |

## ⚠️ 超时配置

知网检索默认 **20分钟超时**，可使用 `--timeout 1800` 延长。
