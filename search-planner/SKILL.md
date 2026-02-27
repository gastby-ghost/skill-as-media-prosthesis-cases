---
name: search-planner
description: 智能检索执行系统 - Claude 直接调用 CNKI 和 Semantic Scholar 检索工具，智能分析论文质量并自动删除低质量论文。核心改进：(1) 阶段0-1 分离奠基性资源识别与检索；(2) 奠基性论文作为 v0 版检索，需 DeepSeek 验证（P1 以上保留）并生成总结；(3) 覆盖度评估替代数量限制；(4) 上限提高到 300 篇。触发命令：「检索执行 @topics/xxx」
---

# Search Planner - 智能检索执行系统

## 核心功能

智能文献检索系统，执行**5阶段流程**：
- **阶段0**：奠基性资源识别（AI 直接给出，不检索）
- **阶段1**：奠基性论文定向检索（v0 版检索：精准检索 + DeepSeek 验证 + 生成总结）
- **阶段2-4**：一般论文检索 + 分析 + 总结
- **阶段5**：覆盖度评估与优化决策
- **阶段6-7**：合并与下载

**关键改进**：
- 奠基性书籍/论文与一般论文分离检索
- **奠基性论文作为 v0 版检索**：精准检索 + DeepSeek 验证（P1 以上保留）+ 生成总结指导后续检索
- 覆盖度评估替代简单数量限制
- 总量上限提高到 **300 篇**

## 触发命令

```bash
检索执行 @topics/选题名称
```

## 快速开始

1. **阶段0**：识别奠基性书籍和论文候选（AI 直接给出）
2. **阶段1**：奠基性论文定向检索（v0 版：检索 + DeepSeek 验证 + 总结）
3. **阶段2-4**：一般论文检索 + 分析 + 总结（subagent）
4. **阶段5**：覆盖度评估 → 继续迭代或合并
5. **阶段6-7**：合并 + 用户审查 + 下载

## 工作流程

```
阶段0. 奠基性资源识别（Claude 直接给出）
   └─ 输出: foundational-resources.md
   ↓
阶段1. 奠基性论文定向检索 v0 版（subagent）
   ├─ 检索策略：核心概念/关键词组合（不限制作者、年份、关键词数量）
   ├─ DeepSeek 验证：P1 以上保留
   └─ 输出: foundational-papers.yaml + foundational-summary.md
   ↓
阶段2. 一般论文检索策略生成（基于 v0 总结优化）
   └─ 输出: search-strategy-v{N}.md
   ↓
阶段3-4. 查找并分析（⚠️ 必须使用 subagent）
   └─ 一键执行: run_search_pipeline.py
   ↓
阶段5. 覆盖度评估与优化决策（Claude 自动判断）
   ├─ ✅ 达标 → 进入阶段6
   └─ ⚠️ 未达标 → 返回阶段2（循环）
   ↓
阶段6-7. 合并 + 用户审查 + 下载
```

**详细工作流程图**：见 [00-workflow-overview.md](references/steps/00-workflow-overview.md)

## 奠基性资源 vs 一般资源

| 维度 | 奠基性资源（阶段0-1） | 一般资源（阶段2-5） |
|------|----------------------|---------------------|
| 识别方式 | AI 直接知道 | 通过检索发现 |
| 检索策略 | 核心概念/关键词组合（不限制作者/年份/数量） | 主题词组合（系统化） |
| 时间范围 | 不限制 | 2010-至今 |
| 评级方式 | **DeepSeek 验证（P1 以上保留）** | DeepSeek 分析 |
| 输出 | 论文列表 **+ 总结** | 论文列表 + 总结 |

## 论文等级标准

| 等级 | 定义 | 处理方式 |
|------|------|----------|
| **P0 核心必读** | 奠基性文献、开创性理论/方法 | **保留**，必须下载并精读 |
| **P1 重要参考** | 重要理论补充、论证扎实 | **保留**，建议下载并阅读 |
| **P2 相关文献** | 主题相关但贡献有限 | **自动删除** |
| **P3 不相关** | 主题偏离、质量不足 | **自动删除** |

## 输出文件

### 奠基性资源文件
- `planning/foundational-resources.md` - 奠基性书籍和论文候选
- `planning/temp/foundational/foundational-papers.yaml` - 奠基性论文（P1 以上）
- `planning/temp/foundational/foundational-summary.md` - **v0 版总结**（指导后续检索）

### 迭代文件（每轮独立）
- `planning/temp/iter-{N}/*.yaml` - 第N轮检索结果（**仅P0/P1**）
- `planning/search-summary-v{N}.md` - 检索信息总结

### 最终文件
- `planning/merged-papers.yaml` - 合并后的论文列表

## 整合脚本

### 阶段1（奠基性论文检索）
```bash
uv run python .claude/skills/search-planner/scripts/run_foundational_search.py \
    --topic-dir topics/<选题名称>
```

**参数**：
| 参数 | 说明 |
|------|------|
| `--skip-generate` | 跳过检索任务生成 |
| `--skip-search` | 跳过检索 |
| `--skip-analysis` | 跳过智能分析 |
| `--skip-summary` | 跳过总结生成 |

### 阶段3-4（一般论文检索）
```bash
uv run python .claude/skills/search-planner/scripts/run_search_pipeline.py \
    --topic-dir topics/<选题名称> \
    --iteration <N>
```

## 阶段详细文档

### 首次使用
**环境准备**：[01-environment-setup.md](references/steps/01-environment-setup.md)

### 主流程各阶段
| 阶段 | 任务 | 参考文档 | 是否使用 subagent |
|------|------|----------|-------------------|
| 阶段0 | 奠基性资源识别 | [00-foundational-resources.md](references/steps/00-foundational-resources.md) | 否 |
| 阶段1 | 奠基性论文定向检索 | [01-foundational-search.md](references/steps/01-foundational-search.md) | 是 |
| 阶段2 | 一般论文检索策略生成 | [02-retrieval-strategy.md](references/steps/02-retrieval-strategy.md) | 否 |
| **阶段3-4** | **查找并分析** | [03-search-pipeline.md](references/steps/03-search-pipeline.md) | **是（必须）** |
| 阶段5 | 覆盖度评估与优化决策 | [06-optimization-decision.md](references/steps/06-optimization-decision.md) | 否 |
| 阶段6-7 | 合并与下载 | [07-merge-download.md](references/steps/07-merge-download.md) | 否 |

### 支持文档
- **工作流程总览**：[00-workflow-overview.md](references/steps/00-workflow-overview.md)
- **迭代目录结构**：[08-iteration-management.md](references/steps/08-iteration-management.md)
- **检索总结结构**：[summary-structure.md](references/summary-structure.md)
- **检索策略示例**：[retrieval-strategies.md](references/retrieval-strategies.md)
- **论文评级标准（旧版参考）**：[paper-grading.md](references/old/paper-grading.md)

## 执行配置

### 超时设置

**所有 Python 脚本执行超时时间：30 分钟（1,800,000 ms）**

| 脚本 | 预期执行时间 | 超时设置 |
|------|-------------|----------|
| `run_foundational_search.py` | 5-15 分钟 | 30 分钟 |
| `run_search_pipeline.py` | 5-15 分钟 | 30 分钟 |
| `merge_search_results.py` | 1-5 分钟 | 30 分钟 |
| `s2_searcher.py` | 5-15 分钟 | 30 分钟 |
| CNKI 检索脚本 | 10-20 分钟 | 30 分钟 |

### Bash 调用示例

```python
# 使用 Bash tool 时设置 timeout 参数
Bash(
    command="uv run python .claude/skills/search-planner/scripts/run_search_pipeline.py --topic-dir topics/xxx --iteration 1",
    timeout=1800000  # 30 分钟 = 30 * 60 * 1000 ms
)
```

### Task (subagent) 调用示例

```python
Task(
    subagent_type="Bash",
    prompt="""执行检索脚本...""",
    description="执行检索任务"
    # subagent 会继承超时配置
)
```

## 关键设计原则

### 1. 书籍 vs 论文的根本区别（核心原则）

**书籍直接给出，论文才需要检索**：

| 资源类型 | AI 知道程度 | 处理方式 | 评级方式 | 原因 |
|----------|-------------|----------|----------|------|
| **奠基性书籍** | 完全知道书名、作者 | **直接列出，无需检索** | **无需评级** | 书籍无法通过数据库检索，AI 确定知道 |
| **奠基性论文** | 知道大致是哪些 | **定向检索（v0 版）** | **DeepSeek 验证，P1 以上保留** | 检索可能不准确，需验证 |
| **一般论文** | 不知道 | **广泛检索** | **DeepSeek 分析** | 需要评估质量和相关性 |

**奠基性论文检索 = v0 版检索**：
- 目的：找到奠基性论文 + 验证 + 生成总结
- 检索策略：核心概念/关键词组合（**不限制作者、年份、关键词数量**）
- 评级标准：**P1 以上保留**（相关性足够即可）
- 输出：论文列表 + 总结（指导后续一般论文检索）

**为什么奠基性论文需要评级和总结？**
- 精准检索不能保证一定找到目标论文
- 可能检索到同名作者的其它论文或相关但不精确的论文
- **P1 以上即可**：只要相关性和质量足够，不必是精确的目标论文
- 生成总结用于指导后续一般论文检索策略

**执行流程**：
- 阶段0：AI 直接给出奠基性书籍列表（无需检索，无需评级）
- 阶段1：AI 生成精准检索式，执行检索，**DeepSeek 验证（P1 以上保留）**，生成总结
- 阶段2：基于 v0 总结优化一般论文检索策略
- 阶段3-4：一般论文广泛检索，DeepSeek 评级

### 2. 覆盖度评估原则

**停止条件不再通过简单数量限制，而是基于覆盖度评估**：

| 评估维度 | 说明 |
|----------|------|
| 方向覆盖度 | 每个预设方向是否有充分覆盖 |
| 空白方向识别 | 某方向是否确实没有文章 |
| 检索饱和度 | 连续 2 轮高质量论文增长是否停滞 |
| 总量上限 | 累计高质量论文 ≤ **300 篇** |

**停止条件（满足以下全部条件）**：
1. 覆盖度达标：所有预设方向都有充分覆盖
2. 质量饱和：连续 2 轮高质量论文增长 < 10%
3. 检索策略穷尽：所有预设方向都已尝试检索
4. 总量未超限：累计高质量论文 ≤ 300 篇

### 3. ⚠️ 必须使用 subagent 的场景

**阶段3-4（查找并分析）必须使用 subagent**：
- 主任务需要维护长对话上下文
- 检索+分析+生成总结是完整流程，不应占用主上下文
- **预期时间**：5-15分钟
- **超时配置**：见上方「执行配置」节，统一使用 **30分钟超时**

**正确用法**：
```python
Task(
    subagent_type="Bash",
    prompt=f"""执行查找并分析任务（阶段3-4）：

uv run python /home/shan/Humans_Mechines_Evolution/.claude/skills/search-planner/scripts/run_search_pipeline.py \\
    --topic-dir {topic_dir} \\
    --iteration {iteration}
""",
    description="执行检索+分析+总结流程"
)
```

### 4. 用户确认环节

只有两个环节需要用户确认：
1. **最终合并后（阶段6）**：审查 `planning/merged-papers.yaml` 并确认
2. **生成下载文件（阶段7）**：生成 HTML 文件后在浏览器中打开并下载论文
