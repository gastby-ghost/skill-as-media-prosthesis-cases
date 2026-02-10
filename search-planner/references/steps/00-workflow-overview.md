# 工作流程详细总览

## 完整工作流程图

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. 生成检索策略（Claude）                                         │
│    参见：[02-retrieval-strategy.md](02-retrieval-strategy.md)   │
│    输入：exploration/*（按优先级动态加载）                        │
│    输出：search-strategy-v{N}.md                                 │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. 查找并分析（⚠️ 必须使用 subagent）                            │
│    参见：[03-execution-phase.md](03-execution-phase.md)         │
│    ├─ Subagent 自主读取检索策略文档并执行完整流程                │
│    ├─ 执行检索（CNKI + Semantic Scholar）                       │
│    ├─ 智能分析（DeepSeek API并发，自动删除P2/P3）                │
│    ├─ 生成必读书籍清单（基于论文引用提取）                       │
│    └─ 生成检索总结（为优化决策提供上下文）                       │
│    输入：search-strategy-v{N}.md                                │
│    输出：books-reading-list.md（增量更新）, search-summary-v{N}.md    │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. 自动优化与迭代（Claude 自动判断，无需用户确认）               │
│    参见：[06-optimization-decision.md](06-optimization-decision.md) │
│    ├─ 评估检索质量（论文数量 + P0/P1比例）                       │
│    ├─ 识别研究空白与覆盖不足                                     │
│    └─ 决定优化策略：                                             │
│       ├─ ✅ 达标 → 停止迭代，进入下一步                          │
│       └─ ⚠️ 未达标 → 回到步骤1，生成优化后的检索策略（循环）     │
│    输入：search-summary-v{N}.md                                 │
│    输出：决策（继续/停止）                                       │
└────────────────────────────┬────────────────────────────────────┘
                             ↓ (达标后)
┌─────────────────────────────────────────────────────────────────┐
│ 4. 最终合并（所有迭代）                                          │
│    参见：[07-merge-download.md](07-merge-download.md)           │
│    ├─ 合并所有迭代的 P0/P1 论文                                  │
│    └─ 去重并输出 merged-papers.yaml                             │
│    输入：temp/iter-*/analysis_summary.json                      │
│    输出：merged-papers.yaml                                     │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. 用户审查与确认（⚠️ 必须执行）                                  │
│    参见：[07-merge-download.md](07-merge-download.md)           │
│    └─ 用户审查 merged-papers.yaml 并确认                        │
└────────────────────────────┬────────────────────────────────────┘
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│ 6. 生成 HTML 下载文件                                            │
│    参见：[07-merge-download.md](07-merge-download.md)           │
│    └─ 生成交互式 HTML 文件，用户在浏览器中下载                  │
│    输入：merged-papers.yaml                                     │
│    输出：merged-papers-download.html                            │
└─────────────────────────────────────────────────────────────────┘
```

**迭代循环**：步骤1 → 步骤2-4 → 步骤5 → （如需继续）→ 步骤1

## 阶段详细说明

### 阶段1: 生成检索策略 + 初始书籍清单（Claude 主任务）

**输入（动态加载）**：

**优先级1（必须加载）**：
- `topics/<选题名称>/exploration/research-proposal.md` - 研究方案
- `topics/<选题名称>/exploration/idea-log.md` - 选题想法

**优先级2（高优先级，存在则加载）**：
- `topics/<选题名称>/exploration/literature-matrix.md` - 文献整理矩阵
- `topics/<选题名称>/exploration/research-gap.md` - 研究空白识别
- `topics/<选题名称>/exploration/conversation-position.md` - 学术对话定位

**优先级3（中优先级，存在则加载）**：
- `topics/<选题名称>/output/arguments.yaml` - 结构化论证
- `topics/<选题名称>/planning/books-reading-list.md` - 书籍清单（单一文件，增量更新）
- `topics/<选题名称>/planning/search-summary-v*.md` - 之前的检索总结

**输出**：
- `topics/<选题名称>/planning/search-strategy-v{N}.md` - 检索策略文档
- `topics/<选题名称>/planning/books-reading-list.md` - 初始书籍清单（单一文件）

**执行方式**：
- 使用 Claude 主任务（不使用 subagent）
- 原因：需要理解研究背景，生成检索方向和初始书籍清单

**任务**：
- **扫描选题目录结构**：
  - 列出 exploration/ 下的所有文件
  - 列出 output/ 下的所有文件（如果有）
  - 列出 planning/ 下的已有文件（如果有）
- **智能加载上下文（按优先级）**：
  - 优先级1（必须）：research-proposal.md + idea-log.md
  - 优先级2（高优先级）：literature-matrix.md, research-gap.md, conversation-position.md
  - 优先级3（中优先级）：arguments.yaml, 之前的书籍清单和检索总结
- 分析研究问题的核心维度
- 设定宏观检索方向（7个维度）
- 生成中英文检索策略
- **生成初始书籍清单**：
  - 基于研究问题的核心理论识别奠基性著作
  - 基于研究方法识别方法论著作
  - 识别领域经典著作

---

### 阶段2-4: 查找并分析（⚠️ 必须使用 subagent）

**输入**：
- `topics/<选题名称>/planning/search-strategy-v{N}.md` - 检索策略文档
- `topics/<选题名称>/exploration/research-proposal.md` - 研究方案

**输出**：
- `topics/<选题名称>/planning/temp/iter-{N}/analysis_summary.json` - 分析摘要
- `topics/<选题名称>/planning/books-reading-list.md` - 补充后的书籍清单（增量更新）
- `topics/<选题名称>/planning/search-summary-v{N}.md` - 检索信息总结

**执行方式**：
- **必须使用 subagent**
- 原因：
  - 主任务需要维护长对话上下文
  - 检索+分析+生成清单是完整流程，不应占用主上下文
  - subagent 可自主读取检索策略文档并执行全流程

**任务**：
1. **阶段2: 执行检索**
   - 读取检索策略文档
   - 生成检索任务配置 JSON
   - 调用批量检索执行器脚本
   - 输出：检索结果 YAML 文件 + execution_summary.json

2. **阶段3: 智能分析**
   - 读取所有检索结果 YAML 文件
   - 调用 DeepSeek API 并发分析论文质量（20并发）
   - 自动删除 P2/P3 论文，只保留 P0/P1
   - 输出：analysis_summary.json（含完整信息）

3. **阶段4: 补充书籍清单 + 生成检索总结**
   - 读取 analysis_summary.json
   - 读取现有书籍清单 books-reading-list.md（如果有）
   - **基于论文中有意思的信息补充书籍清单**：
     - 论文中提到的经典理论
     - 论文引用的核心著作（如果摘要中提到了）
     - 基于论文内容推断的必读书籍
     - 在现有清单末尾追加新书籍，更新"更新历史"
   - 生成检索信息总结（为优化决策提供上下文）
   - 输出：books-reading-list.md（增量更新）+ search-summary-v{N}.md

---

### 阶段5: 优化决策（Claude 主任务）

**输入**：
- `topics/<选题名称>/planning/search-summary-v{N}.md` - 检索信息总结

**输出**：
- 决策：继续迭代 或 停止迭代
- 如果继续：`search-strategy-v{N+1}.md`（优化后的检索策略）

**执行方式**：
- 使用 Claude 主任务（不使用 subagent）
- 原因：
  - 主任务已有完整上下文，无需额外隔离
  - 只需读取检索总结，轻量级操作
  - 主任务直接决策，便于协调迭代流程

**任务**：
- 读取检索总结
- 评估检索质量（论文数量 + P0/P1比例）
- 识别研究空白与覆盖不足
- 决定是否继续迭代：
  - ✅ 达标 → 进入合并阶段
  - ⚠️ 未达标 → 生成优化后的检索策略，继续迭代

**迭代停止条件（满足任一即可）**：
1. 数量达标：高质量论文（P0+P1）≥ 预期目标的 80%
2. 质量饱和：连续 2 轮高质量论文增长 < 10%
3. 检索耗尽：连续 2 轮新增高质量论文 < 3 篇

---

### 阶段6-7: 合并与下载

**输入**：
- `topics/<选题名称>/planning/temp/iter-*/analysis_summary.json` - 所有迭代的分析摘要

**输出**：
- `topics/<选题名称>/planning/merged-papers.yaml` - 合并后的论文列表（已去重）
- `topics/<选题名称>/planning/merged-papers-download.html` - 交互式下载页面

**执行方式**：
- 阶段6（合并）：使用脚本自动合并
- 阶段7（下载）：需要用户确认

**任务**：

**阶段6: 合并所有迭代**
- 扫描 temp/iter-*/ 中所有迭代的检索结果
- 提取所有 P0/P1 论文（含 grade 和 reason）
- 去重（基于论文标题）
- 输出：merged-papers.yaml

**阶段7: 用户审查与生成下载文件**
1. **用户审查与确认**（⚠️ 必须执行）
   - 查看统计信息
   - 可选：手动修改 merged-papers.yaml
   - 确认后继续

2. **生成 HTML 下载文件**
   - 运行 paper_downloader.py 脚本
   - 生成包含所有论文信息的 HTML 文件
   - 在浏览器中打开，点击下载链接即可下载论文
   - 已下载的论文会自动标记（绿色）
   - 支持按等级筛选、导出已下载列表

## 数据流图

```
exploration/*（动态加载上下文）
├─ research-proposal.md（必须）
├─ idea-log.md（必须）
├─ literature-matrix.md（高优先级）
├─ research-gap.md（高优先级）
└─ conversation-position.md（高优先级）
    ↓
[阶段1] 扫描目录 → 智能加载上下文 → 生成检索策略
    ↓
search-strategy-v1.md
    ↓
[阶段2-4] 查找并分析（subagent）
    ├─→ search_tasks.json
    ├─→ 检索结果 YAML 文件
    ├─→ analysis_summary.json
    ├─→ books-reading-list.md（增量更新）
    └─→ search-summary-v1.md
    ↓
[阶段5] 优化决策
    ↓
    ├─ 达标 → 进入合并
    └─ 未达标 → search-strategy-v2.md → 回到阶段2-4
    ↓
[阶段6] 合并所有迭代
    ↓
merged-papers.yaml
    ↓
[阶段7] 用户审查与下载
    ↓
material/*.pdf
```

## 目录结构示例

```
topics/媒介物质性研究/
├── exploration/
│   ├── research-proposal.md
│   └── idea-log.md
│
├── planning/
│   ├── search-strategy-v1.md          # 阶段1生成
│   ├── search-strategy-v2.md          # 第2轮迭代生成
│   │
│   ├── books-reading-list.md          # 阶段4生成，每次迭代增量更新
│   │
│   ├── search-summary-v1.md           # 阶段4生成
│   ├── search-summary-v2.md           # 第2轮迭代生成
│   │
│   ├── merged-papers.yaml             # 阶段6生成
│   │
│   └── temp/
│       ├── iter-1/                    # 第1轮迭代
│       │   ├── search_tasks.json
│       │   ├── execution_summary.json
│       │   ├── cnki_01.yaml
│       │   ├── cnki_02.yaml
│       │   ├── s2_01.yaml
│       │   └── analysis_summary.json  # 阶段3生成
│       │
│       └── iter-2/                    # 第2轮迭代
│           ├── search_tasks.json
│           ├── execution_summary.json
│           ├── cnki_03.yaml
│           ├── s2_02.yaml
│           └── analysis_summary.json
│
└── material/
    ├── 论文1.pdf
    ├── 论文2.pdf
    └── ...
```

## 使用场景

### 场景1: 首次检索（单轮）

```bash
# 用户触发
检索执行 媒介物质性研究

# 执行流程
1. 生成检索策略 → search-strategy-v1.md
2. 查找并分析（subagent）→ books-reading-list.md + search-summary-v1.md
3. 优化决策 → 达标
4. 合并 → merged-papers.yaml
5. 用户审查与下载
```

### 场景2: 迭代优化检索

```bash
# 用户触发
检索执行 媒介物质性研究

# 第1轮迭代
1. 生成检索策略 → search-strategy-v1.md
2. 查找并分析（subagent）→ books-reading-list.md + search-summary-v1.md
3. 优化决策 → 未达标（需要补充本土化研究）

# 第2轮迭代
4. 生成优化后的检索策略 → search-strategy-v2.md
5. 查找并分析（subagent）→ books-reading-list.md（增量更新）+ search-summary-v2.md
6. 优化决策 → 达标
7. 合并 → merged-papers.yaml
8. 用户审查与下载
```

### 场景3: 指定迭代轮次

```bash
# 用户触发
检索执行 媒介物质性研究 --iteration 2

# 直接从第2轮开始
1. 生成检索策略 → search-strategy-v2.md
2. 查找并分析（subagent）→ books-reading-list.md（增量更新）+ search-summary-v2.md
3. 优化决策 → 达标
4. 合并 → merged-papers.yaml
5. 用户审查与下载
```

## 关键特性

### ✅ 自动化特性

- **自动质量过滤**：DeepSeek API 分析，自动删除 P2/P3 论文
- **自动迭代决策**：无需用户确认，系统自动判断是否继续
- **自动去重**：合并时基于论文标题自动去重

### ⚠️ 必须人工确认的环节

只有两个环节需要用户确认：
1. **最终合并后**：审查 `merged-papers.yaml` 并确认
2. **下载前**：确认是否开始批量下载

### 🔒 关键约束

- **阶段2-4 必须使用 subagent**：不能在主任务中执行
- **迭代目录完全隔离**：每轮独立的 `temp/iter-{N}/` 目录
- **不修改脚本**：只优化文档结构，不改变功能
