---
name: search-planner
description: 智能检索执行系统 - Claude 直接调用 CNKI 和 Semantic Scholar 检索工具，智能分析论文质量并自动删除低质量论文。两种模式：(1) 一般模式 - 基于研究问题生成检索策略；(2) 深化模式 - 基于深化提案在已有文献基础上补充检索。使用场景：执行文献检索并生成必读书目清单、迭代优化检索策略直到达到质量目标、合并多轮检索结果并去重、批量下载高质量论文。触发命令：「检索执行 @topics/xxx」（一般模式）、「检索执行 @topics/xxx/exploration/deepening-proposal-v1.md」（深化模式）
---

# Search Planner - 智能检索执行系统

## 核心功能

智能文献检索系统，自动执行检索→分析→迭代→合并→下载全流程：
- 动态生成中英文检索策略
- 直接调用 CNKI 和 Semantic Scholar API
- DeepSeek API 并发分析论文质量（20并发）
- **自动删除 P2/P3 论文**，只保留 P0/P1
- **自动判断是否继续迭代**（无需用户确认）
- 最终合并后生成 HTML 下载文件，用户在浏览器中一键下载

## 触发命令

### 一般模式（基于研究问题）
```bash
检索执行 @topics/选题名称
```

### 深化模式（基于深化提案）
```bash
检索执行 @topics/选题/exploration/deepening-proposal-v1.md
```

**两种模式区别**：
| 特性 | 一般模式 | 深化模式 |
|------|---------|---------|
| 输入 | `@topics/选题名称` | `@topics/选题/exploration/deepening-proposal-v{N}.md` |
| 阶段1输入上下文 | 研究问题 | 深化提案 + 过去检索策略 |
| 策略文档 | 从零开始生成 | 在过去策略基础上迭代 |
| 适用场景 | 首次检索、迭代优化 | 深化研究、补充特定领域 |

**其他流程完全一致**：阶段2-7在两种模式下完全相同

## 快速开始

### 3步完成文献检索（两种模式共享）
1. **生成检索任务配置** - 根据输入自动选择模式 → 生成检索式
2. **查找并分析** - 执行检索（CNKI + S2）→ 智能分析（DeepSeek）→ 补充书籍清单 + 生成检索总结
3. **自动迭代 + 下载** - 自动判断是否继续 → 达标后合并 → 用户审查 → 生成 HTML 下载文件

**唯一差异**：步骤1中，一般模式基于研究问题，深化模式基于深化提案+过去检索策略

**无需手动干预**：迭代过程全自动，只需最终审查和打开 HTML 文件下载

## 工作流程

```
阶段1. 生成检索策略文档 + 检索任务配置
   ├─ 一般模式: 分析研究问题 → search-strategy-v{N}.md → search_tasks.json
   └─ 深化模式: 分析深化提案 + 过去策略 → search-strategy-v{N}.md → search_tasks.json
   ↓
阶段2-4. 查找并分析（⚠️ 必须使用 subagent + 整合脚本）
   └─ 一键执行: run_search_pipeline.py
       ├─ 阶段2: 执行检索（CNKI + S2）
       ├─ 阶段3: 智能分析（DeepSeek API，自动删除P2/P3）
       └─ 阶段4: 生成检索总结（search-summary-v{N}.md）
   ↓
阶段5. 自动优化决策（Claude 自动判断，无需用户确认）
   ├─ ✅ 达标 → 进入阶段6
   └─ ⚠️ 未达标 → 返回阶段1（循环）
   ↓ (达标后)
阶段6. 最终合并所有迭代 → merged-papers.yaml
   ↓
阶段7. 用户审查 + 生成 HTML 下载文件
   ├─ 用户审查与确认（⚠️ 必须执行）
   └─ 生成 HTML 下载文件（在浏览器中打开并下载）
```

**详细工作流程图**：见 [00-workflow-overview.md](references/steps/00-workflow-overview.md)

## 论文等级标准

| 等级 | 定义 | 处理方式 |
|------|------|----------|
| **P0 核心必读** | 奠基性文献、开创性理论/方法 | **保留**，必须下载并精读 |
| **P1 重要参考** | 重要理论补充、论证扎实 | **保留**，建议下载并阅读 |
| **P2 相关文献** | 主题相关但贡献有限 | **自动删除** |
| **P3 不相关** | 主题偏离、质量不足 | **自动删除** |

**详细评估标准**：见 [paper-grading.md](references/paper-grading.md)

## 输出文件

### 迭代文件（每轮独立）
- `planning/temp/iter-{N}/*.yaml` - 第N轮检索结果（**仅P0/P1**，含 grade 和 reason 字段）
- `planning/search-summary-v{N}.md` - 检索信息总结

### 增量更新文件（单一文件）
- `planning/books-reading-list.md` - 必读书籍清单（**唯一文件，每次迭代增量更新**）
- `planning/merged-papers.yaml` - 合并后的论文列表（**唯一文件，每次迭代增量更新**）

**论文合并逻辑**：
- **阶段6**：执行 `merge_search_results.py`，读取所有迭代并合并
- **路径规范化**：自动转换为 `merged-papers.yaml`（移除 -iter1、-all 等后缀）
- **增量更新**：如果已存在 `merged-papers.yaml`，读取并合并新迭代，保留最高等级

## 阶段详细文档

### 首次使用
**环境准备**：[01-environment-setup.md](references/steps/01-environment-setup.md)

### 主流程各阶段
| 阶段 | 任务 | 参考文档 | 是否使用 subagent |
|------|------|----------|-------------------|
| 阶段1 | 生成检索任务配置 | [02-retrieval-strategy.md](references/steps/02-retrieval-strategy.md) | 否 |
| 阶段1（深化）| 基于深化提案生成检索策略 | Claude 直接生成 search-strategy-v{N}.md，然后使用 `generate_search_tasks.py` | 否 |
| **阶段2-4** | **查找并分析（整合脚本）** | [03-search-pipeline.md](references/steps/03-search-pipeline.md) | **是（必须）** |
| 阶段5 | 优化决策 | [06-optimization-decision.md](references/steps/06-optimization-decision.md) | 否 |
| 阶段6-7 | 合并与下载 | [07-merge-download.md](references/steps/07-merge-download.md) | 否 |

**整合脚本 `run_search_pipeline.py`** 自动执行阶段2-4：
```bash
uv run python .claude/skills/search-planner/scripts/run_search_pipeline.py \
    --topic-dir topics/选题名称 \
    --iteration 1
```

**可选参数**：
- `--skip-search`：跳过检索（已有结果，只分析）
- `--skip-analysis`：跳过分析
- `--skip-summary`：跳过总结生成

**详细文档**：[03-search-pipeline.md](references/steps/03-search-pipeline.md)

**书籍清单生成逻辑**：
- **阶段1**：基于研究问题识别核心理论著作，生成 `books-reading-list.md`
- **阶段4**：每轮检索后，读取现有 `books-reading-list.md`，在其末尾追加新发现的书籍
- **增量更新**：单一文件持续累积，记录每次迭代的追加内容在"更新历史"中

### 支持文档
- **迭代目录结构**：[08-iteration-management.md](references/steps/08-iteration-management.md)
- **检索总结结构**：[summary-structure.md](references/summary-structure.md)
- **论文评级标准**：[paper-grading.md](references/old/paper-grading.md)
- **CNKI 工具文档**：[cnki-tool.md](references/old/cnki-tool.md)
- **Semantic Scholar 工具文档**：[s2-tool.md](references/old/s2-tool.md)
- **检索策略模板**：[retrieval-strategies.md](references/retrieval-strategies.md)

## 关键设计原则

### 输出路径规范化

**标准格式**：`planning/temp/iter-{N}/search_tasks.json`

**自动规范化规则**（`generate_search_tasks.py` 自动执行）：
- ✅ `planning/temp/iter-3/search_tasks.json` → 保持不变
- ⚠️ `planning/temp/search_tasks_v3.json` → 自动转换为 `planning/temp/iter-3/search_tasks.json`
- ⚠️ `planning/temp/search_tasks.json` → 自动转换为 `planning/temp/iter-1/search_tasks.json`

**重要提示**：
- 脚本会自动检测并转换不规范的路径格式
- 迭代轮次（`--iteration` 参数）决定 `iter-{N}` 中的 N
- 建议直接使用标准格式，避免自动转换提示

### 模式选择原则

**根据输入路径自动识别**：
- 路径以 `exploration/deepening-proposal-v{N}.md` 结尾 → **深化模式**
- 路径是选题目录（`@topics/xxx`）→ **一般模式**

**模式选择建议**：
- 有深化提案文件 → 用深化模式
- 首次检索或无深化提案 → 用一般模式

### ⚠️ 必须使用 subagent 的场景

**阶段2-4（查找并分析）必须使用 subagent**：
- 主任务需要维护长对话上下文
- 检索+分析+生成总结是完整流程，不应占用主上下文
- subagent 可自主读取检索策略文档并执行全流程
- **预期时间**：5-15分钟，建议设置 **30分钟超时**

**正确用法**：
```python
Task(
    subagent_type="Bash",
    prompt=f"""执行查找并分析任务（阶段2-4）：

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
- 使用**绝对路径**调用脚本
- `topic_dir` 使用完整路径（如 `/home/shan/Humans_Mechines_Evolution/topics/选题名称`）

**错误用法**：
- ❌ 不要在主任务中分别调用三个脚本
- ❌ 不要跳过智能分析阶段直接生成总结
- ❌ 不要使用相对路径调用脚本（可能导致找不到文件）

### 迭代循环流程

**阶段5（优化决策）不使用 subagent**，由 Claude 主任务直接判断：
1. 读取检索总结：`planning/search-summary-vN.md`
2. 评估检索质量（论文数量 + P0/P1比例）
3. 决定是否继续：
   - ✅ 达标 → 进入合并阶段
   - ⚠️ 未达标 → 生成优化后的检索策略，继续迭代

**迭代循环**：步骤1 → 步骤2-4 → 步骤5 → （如需继续）→ 步骤1

### 自动迭代优化条件

系统自动判断是否继续迭代，无需用户确认：
- **数量达标**：高质量论文（P0+P1）≥ 预期目标的 80%
- **质量饱和**：连续 2 轮高质量论文增长 < 10%
- **检索耗尽**：连续 2 轮新增高质量论文 < 3 篇

### 用户确认环节

只有两个环节需要用户确认：
1. **最终合并后（阶段6）**：审查 `planning/merged-papers.yaml` 并确认
2. **生成下载文件（阶段7）**：生成 HTML 文件后在浏览器中打开并下载论文
