# 阶段2: 执行检索

## 输入输出

| 类型 | 文件 | 说明 |
|------|------|------|
| **输入** | `planning/search-strategy-v{N}.md` | 检索策略文档 |
| **输出** | `planning/temp/iter-{N}/search_tasks.json` | 检索任务配置 |
| **输出** | `planning/temp/iter-{N}/*.yaml` | 检索结果文件 |
| **输出** | `planning/temp/iter-{N}/execution_summary.json` | 执行摘要 |

## 执行方式
- **是否使用 subagent**: 是（必须）
- **原因**: 检索执行需要独立上下文，主任务不应被长时间占用

## 工作流程

```
创建 iter-{N}/ 目录
  ↓
生成 search_tasks.json（DeepSeek API）
  ↓
执行批量检索
  ↓
查看执行摘要
```

---

## 步骤1: 创建迭代目录

```bash
# 确定迭代轮次（N = 已有 iter-* 目录数 + 1）
mkdir -p topics/<选题名称>/planning/temp/iter-${N}
```

---

## 步骤2: 生成检索任务配置

### 使用 DeepSeek API（推荐）

```bash
uv run python .claude/skills/search-planner/scripts/generate_search_tasks.py \
  --strategy topics/<选题名称>/planning/search-strategy-v1.md \
  --output topics/<选题名称>/planning/temp/iter-1/search_tasks.json \
  --iteration 1
```

**优势**: 自动遵守检索规范、智能拆分复杂检索、自动验证配置

### 检索式规范（供参考）

| 原则 | 说明 | 示例 |
|------|------|------|
| **避免过度限定** | 最多 2 个关键词 | ✅ `SU='技术哲学'*'媒介'`<br>❌ `SU='技术哲学'*'媒介'*'物质性'` |
| **优先主题检索** | CNKI 用 `SU=`，语义覆盖广 | `SU='媒介物质性'` |
| **拆分复杂检索** | 多个概念拆分为多个任务 | `SU='媒介物质性'*'中国'`<br>`SU='媒介物质性'*'本土化'` |
| **CNKI 语法** | `*`=AND, `+`=OR, `'关键词'`=精确 | `SU='技术哲学'*'媒介'` |
| **S2 语法** | 自然语言或布尔逻辑 | `"media materiality" AND "digital"` |

### 配置文件示例

```json
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "tasks": [
    {"source": "cnki", "query": "SU='媒介物质性'", "max_results": 20, "delay": 2},
    {"source": "cnki", "query": "SU='技术哲学'*'媒介'", "max_results": 20, "delay": 2},
    {"source": "semanticscholar", "query": "media materiality", "max_results": 30, "delay": 2}
  ]
}
```

---

## 步骤3: 执行批量检索

```bash
uv run python .claude/skills/search-planner/scripts/batch_search_executor.py \
  -c topics/<选题名称>/planning/temp/iter-1/search_tasks.json \
  -o topics/<选题名称>/planning/temp/iter-1/
```

**执行器特点**:
- 混合并行策略（CNKI 和 Semantic Scholar 并行，内部串行）
- 自动添加延迟，避免触发反爬
- 实时输出进度
- 自动生成 `execution_summary.json`
- 错误隔离，单个任务失败不影响整体

### 执行失败时的修复

1. 读取错误信息：`cat execution_summary.json`
2. 优化 `search_tasks.json`：
   - **检索式问题**：简化检索式、修正语法
   - **API 限流**：增加 `delay` 到 5-10 秒
   - **配置错误**：修正字段名、检查 `source` 值
3. 重新执行检索命令

### 执行成功标志

```
✅ 检索执行完成
总耗时: X.XX 分钟
CNKI: X 篇
Semantic Scholar: X 篇
```

---

## 步骤4: 查看执行摘要

```bash
cat topics/<选题名称>/planning/temp/iter-1/execution_summary.json
```

关键字段：
- `articles.total`: 总检索结果数
- `articles.cnki`: CNKI 检索结果数
- `articles.semanticscholar`: Semantic Scholar 检索结果数
- `results`: 各任务执行详情

---

## 完整示例

```bash
# 创建目录
mkdir -p topics/媒介物质性研究/planning/temp/iter-1

# 生成检索任务配置
uv run python .claude/skills/search-planner/scripts/generate_search_tasks.py \
  --strategy topics/媒介物质性研究/planning/search-strategy-v1.md \
  --output topics/媒介物质性研究/planning/temp/iter-1/search_tasks.json \
  --iteration 1

# 执行检索
uv run python .claude/skills/search-planner/scripts/batch_search_executor.py \
  -c topics/媒介物质性研究/planning/temp/iter-1/search_tasks.json \
  -o topics/媒介物质性研究/planning/temp/iter-1/

# 查看摘要
cat topics/媒介物质性研究/planning/temp/iter-1/execution_summary.json
```

---

## 目录结构

```
topics/<选题名称>/
└── planning/
    └── temp/
        └── iter-1/
            ├── search_tasks.json      # 检索任务配置
            ├── execution_summary.json # 执行摘要
            ├── cnki_01.yaml           # CNKI 检索结果
            ├── cnki_02.yaml
            ├── s2_01.yaml             # Semantic Scholar 检索结果
            └── s2_02.yaml
```

---

## 故障排除

| 问题 | 可能原因 | 解决方法 |
|------|----------|----------|
| **找不到工具** | 工具路径错误 | 检查 `.claude/skills/search-planner/scripts/` 下是否存在对应工具 |
| **JSON 配置错误** | 检索式语法错误、字段拼写错误 | 使用 DeepSeek API 自动生成，或参考配置文件示例 |
| **检索结果为空** | 检索式过于严格、数据源问题 | 简化检索式、减少关键词、检查服务状态 |
| **执行超时** | 网络问题、反爬机制、任务过多 | 增加 `delay` 到 5-10 秒、减少任务数量 |

---

## 下一步

进入 **[阶段3: 智能分析](04-quality-analysis.md)**，对检索结果进行质量评估和过滤。
