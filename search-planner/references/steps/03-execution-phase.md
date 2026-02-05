# 阶段2: 执行检索

## 路径说明

**所有路径都是基于选题目录的相对路径**：
- **选题目录格式**: `topics/<选题名称>/`
- **完整路径示例**: `topics/人机物共进化传播史/planning/temp/iter-1/`

## 输入
- **文件**: `planning/search-strategy-v{N}.md`
- **完整路径**: `topics/<选题名称>/planning/search-strategy-v{N}.md`
- **内容**: 检索策略文档，包含中英文检索方向和关键词

## 输出
- **文件**: `planning/temp/iter-{N}/*.yaml`（检索结果）
- **完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/*.yaml`
- **文件**: `planning/temp/iter-{N}/execution_summary.json`（执行摘要）
- **完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/execution_summary.json`
- **格式**: YAML 格式的论文列表，包含标题、作者、期刊、摘要等基本信息

## 执行方式
- **是否使用 subagent**: 是（必须）
- **原因**:
  - 检索执行需要读取工具文档和配置文件
  - 主任务需要维护长对话上下文，不应被检索执行占用
  - subagent 可以自主执行完整的检索流程

## 工作流程

```
┌─────────────────────────────────────────────────────────────────┐
│ 阶段2: 执行检索                                                   │
│ ├─ 创建新的 iter-{N}/ 子目录                                      │
│ ├─ 生成检索任务配置 JSON 文件                                     │
│ ├─ 调用批量检索执行器                                             │
│ │  └─ 执行所有检索任务并输出结果                                  │
│ └─ 输出检索结果 YAML 文件                                         │
└─────────────────────────────────────────────────────────────────┘
```

## 步骤详解

### 步骤1: 创建新的迭代目录

**输入**: 无
**处理**: 根据当前迭代轮次创建目录
**输出**: `topics/<选题名称>/planning/temp/iter-{N}/` 目录

**执行方式**:
```bash
# Claude 确定当前迭代轮次
# 如果是第1轮：iteration=1
# 如果是第2轮：iteration=2（基于 temp/ 中已有的 iter-* 目录数量 + 1）

# 创建新的迭代目录
mkdir -p topics/<选题名称>/planning/temp/iter-${iteration}
```

**为什么这么做**:
- 每轮迭代需要完全隔离的目录
- 避免不同轮次的检索结果混淆
- 便于追踪和管理多轮检索

---

### 步骤2: 生成检索任务配置 JSON

**输入**: `planning/search-strategy-v{N}.md`（检索策略文档）
**完整路径**: `topics/<选题名称>/planning/search-strategy-v{N}.md`
**处理**: 根据检索策略生成 JSON 配置
**输出**: `planning/temp/iter-{N}/search_tasks.json`
**完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/search_tasks.json`

**⚠️ 检索策略设计原则**:

1. **避免过度限定**：检索式最多使用 **2 个关键词同时出现**
   - ✅ 正确：`SU='技术哲学'*'媒介'`（两个关键词）
   - ❌ 错误：`SU='技术哲学'*'媒介'*'物质性'`（三个关键词，过于严格）

2. **优先使用字段限制**：
   - `SU=` 主题检索（推荐，覆盖面广）⭐
   - `KY=` 关键词检索（补充使用）
   - `TI=` 篇名检索（精确度高，但覆盖面窄）

3. **拆分复杂检索**：如果需要多个概念组合，拆分为多个检索任务
   - 不要：`SU='媒介物质性'*('中国'+'本土化'+'语境')`（三个词OR组合）
   - 要：
     ```json
     {"source": "cnki", "query": "SU='媒介物质性'*'中国'", "max_results": 20},
     {"source": "cnki", "query": "SU='媒介物质性'*'本土化'", "max_results": 20}
     ```

4. **CNKI 检索式语法**：
   - `*` = AND（逻辑与，两个词同时出现）
   - `+` = OR（逻辑或，任一词出现）
   - `'关键词'` = 精确匹配

5. **Semantic Scholar 检索式语法**：
   - ⚠️ **同样避免过度限定**：最多 2 个关键词 AND 组合
   - 使用自然语言或布尔逻辑
   - `"materiality of media"` = 短语精确匹配
   - `AND` = 逻辑与
   - `OR` = 逻辑或

   **示例**：
   - ✅ 正确：`"materiality of media" AND "digital"`（2个概念）
   - ❌ 错误：`"materiality of media" AND ("digital" OR "algorithm" OR "platform")`（3+个概念，过于严格）

**配置文件示例**:

```json
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "tasks": [
    {
      "source": "cnki",
      "query": "SU='媒介物质性'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "cnki",
      "query": "SU='媒介环境学'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "cnki",
      "query": "SU='技术哲学'*'媒介'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "semanticscholar",
      "query": "media materiality",
      "max_results": 30,
      "delay": 2
    }
  ]
}
```

**配置保存位置**:
```bash
topics/<选题名称>/planning/temp/iter-${iteration}/search_tasks.json
```

**为什么这么做**:
- JSON 格式易于程序解析
- 结构化配置便于批量执行
- 包含所有必要参数（数据源、检索式、结果数量、延迟）

---

### 步骤3: 调用批量检索执行器

**输入**: `planning/temp/iter-{N}/search_tasks.json`
**完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/search_tasks.json`
**处理**: 执行所有检索任务
**输出**: 检索结果 YAML 文件 + execution_summary.json
**输出位置**: `topics/<选题名称>/planning/temp/iter-{N}/`

**执行命令**:
```bash
# ⚠️ 从项目根目录执行（符合项目 Python 环境规范）
uv run python .claude/skills/search-planner/scripts/batch_search_executor.py \
  -c topics/<选题名称>/planning/temp/iter-${iteration}/search_tasks.json \
  -o topics/<选题名称>/planning/temp/iter-${iteration}/
```

**执行器特点**:
1. ✅ **混合并行策略**：CNKI 和 Semantic Scholar 并行，内部串行
2. ✅ **自动添加延迟**：避免触发反爬/API 限流
3. ✅ **实时输出进度**
4. ✅ **自动生成摘要**：`execution_summary.json`
5. ✅ **错误隔离**：某个任务失败不影响后续任务

**为什么这么做**:
- 批量执行提高效率
- 自动延迟避免被封禁
- 错误隔离确保部分失败不影响整体

---

### 步骤4: 查看执行摘要

**输入**: `planning/temp/iter-{N}/execution_summary.json`
**完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/execution_summary.json`
**处理**: 读取并分析执行摘要
**输出**: 控制台输出执行摘要

**执行命令**:
```bash
cat topics/<选题名称>/planning/temp/iter-${iteration}/execution_summary.json
```

**摘要示例**:
```json
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "execution_time": {
    "start": "2026-02-04T10:30:00",
    "total_seconds": 185.5,
    "formatted": "3.09分钟"
  },
  "articles": {
    "total": 148,
    "cnki": 58,
    "semanticscholar": 90
  },
  "results": [
    {
      "source": "cnki",
      "query": "SU='媒介物质性'",
      "status": "success",
      "article_count": 20,
      "output_file": "topics/选题/planning/temp/iter-1/cnki_01.yaml"
    }
  ]
}
```

**为什么这么做**:
- 快速了解检索执行情况
- 验证检索结果是否符合预期
- 为下一步（智能分析）提供上下文

## 目录结构

**⚠️ 重要**: 所有文件都在选题目录的 `planning/temp/iter-{N}/` 下，**不是**在 `temp/` 下！

```
topics/<选题名称>/                     # 选题目录（基准路径）
├── planning/                          # 规划目录
│   └── temp/                          # 临时文件目录
│       └── iter-1/                    # 第1轮迭代目录
│           ├── search_tasks.json      # 检索任务配置
│           ├── execution_summary.json # 执行摘要
│           ├── cnki_01.yaml           # CNKI 检索结果
│           ├── cnki_02.yaml           # CNKI 检索结果
│           ├── s2_01.yaml             # Semantic Scholar 检索结果
│           └── s2_02.yaml             # Semantic Scholar 检索结果
└── temp/                              # ❌ 错误位置！不要放这里
```

**完整路径示例**（以选题"人机物共进化传播史"为例）：
```
topics/人机物共进化传播史/planning/temp/iter-1/
├── search_tasks.json              # 检索任务配置
├── execution_summary.json         # 执行摘要
├── cnki_01.yaml                   # CNKI 检索结果
├── cnki_02.yaml                   # CNKI 检索结果
├── s2_01.yaml                     # Semantic Scholar 检索结果
└── s2_02.yaml                     # Semantic Scholar 检索结果
```

## 数据流

```
search-strategy-v{N}.md (检索策略)
    ↓
search_tasks.json (任务配置)
    ↓
batch_search_executor.py (批量检索执行器)
    ↓
*.yaml (检索结果) + execution_summary.json (执行摘要)
```

## 完整示例

```bash
# ===== 阶段2: 执行检索 =====
mkdir -p topics/媒介物质性研究/planning/temp/iter-1

cat > topics/媒介物质性研究/planning/temp/iter-1/search_tasks.json << 'EOF'
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "tasks": [
    {"source": "cnki", "query": "SU='媒介物质性'", "max_results": 20, "delay": 2},
    {"source": "cnki", "query": "SU='技术哲学'*'媒介'", "max_results": 20, "delay": 2},
    {"source": "semanticscholar", "query": "media materiality", "max_results": 30, "delay": 2}
  ]
}
EOF

# 从项目根目录执行（符合项目 Python 环境规范）
uv run python .claude/skills/search-planner/scripts/batch_search_executor.py \
  -c topics/媒介物质性研究/planning/temp/iter-1/search_tasks.json \
  -o topics/媒介物质性研究/planning/temp/iter-1/

# 查看执行摘要
cat topics/媒介物质性研究/planning/temp/iter-1/execution_summary.json
```

## 故障排除

### 执行器找不到工具

```bash
# 检查工具目录是否存在
ls .claude/skills/search-planner/scripts/cnki-search-tool/main.py
ls .claude/skills/search-planner/scripts/paper-search-tool/search_papers.py
```

### 检索结果为空

**可能原因**:
1. 检索式过于严格
2. 关键词组合过多
3. 数据源问题

**解决方法**:
1. 简化检索式（减少关键词）
2. 检查 CNKI/Semantic Scholar 服务是否正常
3. 查看执行摘要中的错误信息

### 执行超时

**可能原因**:
1. 网络问题
2. CNKI 反爬机制
3. 检索任务过多

**解决方法**:
1. 增加 `delay` 参数值（如从 2 秒增加到 5 秒）
2. 减少单次检索任务数量
3. 分批执行检索任务

## 下一步

进入 **[阶段4: 智能分析](04-quality-analysis.md)**，对检索结果进行质量评估和过滤。
