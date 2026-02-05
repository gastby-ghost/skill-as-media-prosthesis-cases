# 阶段3: 智能分析

## 路径说明

**所有路径都是基于选题目录的相对路径**：
- **选题目录格式**: `topics/<选题名称>/`
- **完整路径示例**: `topics/人机物共进化传播史/`

## 输入
- **文件**: `planning/temp/iter-{N}/*.yaml`（检索结果）
- **完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/*.yaml`
- **文件**: `exploration/research-proposal.md`（研究方案）
- **完整路径**: `topics/<选题名称>/exploration/research-proposal.md`
- **文件**: `exploration/idea-log.md`（选题想法）
- **完整路径**: `topics/<选题名称>/exploration/idea-log.md`
- **内容**: 所有检索到的论文基本信息，以及研究背景

## 输出
- **文件**: `planning/temp/iter-{N}/analysis_summary.json`（分析摘要）
- **完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/analysis_summary.json`
- **文件**: `planning/temp/iter-{N}/*.yaml`（更新后的检索结果，只保留 P0/P1）
- **完整路径**: `topics/<选题名称>/planning/temp/iter-{N}/*.yaml`
- **格式**: JSON 格式的分析摘要，包含所有 P0/P1 论文的完整信息

## 执行方式
- **是否使用 subagent**: 是（必须）
- **原因**:
  - 智能分析需要读取大量论文文件和研究背景
  - DeepSeek API 并发分析需要独立上下文
  - 分析过程耗时较长，不应占用主任务上下文

## 工作流程

```
┌─────────────────────────────────────────────┐
│ 阶段3: 智能分析                              │
│ ├─ 读取 temp/iter-N/*.yaml 所有论文          │
│ ├─ 读取项目上下文（research-proposal.md）     │
│ ├─ 20并发调用 DeepSeek API 评估论文          │
│ ├─ 过滤 P2/P3，保留 P0/P1                    │
│ ├─ In-place 更新 YAML（添加 grade/reason）    │
│ └─ 生成 analysis_summary.json（关键！）       │
└─────────────────────────────────────────────┘
```

## 步骤详解

### 步骤1: 调用分析脚本

**输入**: `planning/temp/iter-{N}/*.yaml`
**处理**: 调用 DeepSeek API 分析论文质量
**输出**: 更新后的 YAML 文件 + analysis_summary.json

**执行命令**:
```bash
# ⚠️ 从项目根目录执行（符合项目 Python 环境规范）
uv run python .claude/skills/search-planner/scripts/paper_analysis_deepseek.py \
    --temp-dir topics/<选题名称>/planning/temp/iter-${iteration} \
    --project-dir topics/<选题名称> \
    --concurrency 20
```

**参数说明**:
- `--temp-dir`：检索结果目录（直接读取并更新 YAML 文件）
- `--project-dir`：项目目录（用于读取研究背景）
- `--concurrency`：并发数（默认 20）

**脚本会自动**:
1. 读取 `temp/iter-N/*.yaml` 中的所有论文
2. 调用 DeepSeek API 分析
3. **In-place 更新 YAML**：添加 `grade` 和 `reason` 字段
4. **删除 P2/P3 论文**：只保留 P0/P1
5. 生成 `analysis_summary.json`

**为什么这么做**:
- DeepSeek API 提供智能评估，避免人工筛选
- 20 并发提高分析效率
- 自动删除低质量论文，减少后续处理

---

### 步骤2: 脚本执行流程

**脚本内部自动执行**:

#### 2.1 读取项目上下文
- 读取 `exploration/research-proposal.md`（研究方案）
- 读取 `exploration/idea-log.md`（选题想法）

**为什么**: 了解研究背景，提高评估准确性

#### 2.2 加载所有论文
- 读取 `temp/iter-N/*.yaml` 中的所有检索结果
- 加载所有论文到一个列表

**为什么**: 批量处理提高效率

#### 2.3 并发分析论文（20 并发）
- 使用 DeepSeek API 分析每篇论文
- **智能评估模式**：综合五个维度评估论文质量
  - 摘要质量 45% + 方法论 25% + 引用网络 15% + 标题相关性 10% + 期刊声誉 5%
  - **摘要为王**：警惕期刊光环陷阱和关键词匹配陷阱
- 强制 JSON 格式输出（`grade` 和 `reason`）

**为什么**:
- 并发分析大幅提高效率（20 倍）
- 多维度评估确保质量
- 强制 JSON 格式便于程序解析

#### 2.4 过滤并 In-place 更新
- **In-place 修改 YAML**：添加 `grade` 和 `reason` 字段
- **删除 P2/P3 论文**：只保留 P0/P1 在文件中

**为什么**:
- In-place 更新减少文件数量
- 只保留高质量论文，减少后续处理

#### 2.5 生成结构化摘要
- 生成 `analysis_summary.json`，包含所有 P0/P1 的完整信息

**为什么**: 为下一阶段（生成清单和总结）提供结构化输入

---

### 步骤3: 分析摘要文件格式

`analysis_summary.json` 是**阶段5的唯一输入**，包含完整信息：

```json
{
  "topic": "媒介物质性研究",
  "iteration": 1,
  "analysis_time": {
    "start": "2026-02-04T11:00:00",
    "total_seconds": 320.5,
    "formatted": "5.34分钟"
  },
  "statistics": {
    "input_total": 148,
    "p0_count": 12,
    "p1_count": 28,
    "p2_count": 65,
    "p3_count": 43,
    "retained_count": 40
  },
  "papers": [
    {
      "id": "cnki_01_001",
      "title": "按出版形式记忆：媒介物质性研究",
      "authors": ["作者A", "作者B"],
      "journal": "新闻与传播研究",
      "year": 2020,
      "source": "cnki",
      "abstract": "本文从媒介物质性视角出发，提出'按出版形式记忆'这一核心概念，探讨了媒介技术如何通过其物质属性影响社会记忆的建构。通过对报纸、期刊、数字媒体等不同出版形式的深入分析，揭示了媒介物质性与文化记忆之间的复杂关系...",
      "grade": "P0",
      "reason": "媒介物质性领域的奠基性著作，提出'按出版形式记忆'等核心概念，理论贡献突出",
      "url": "https://cnki.net/xxx",
      "doi": "10.xxxx/xxxx",
      "citations": 156
    },
    {
      "id": "s2_01_003",
      "title": "Media Archaeology: Approaches, Applications, and Implications",
      "authors": ["Author C", "Author D"],
      "journal": "New Media & Society",
      "year": 2018,
      "source": "semanticscholar",
      "abstract": "This paper provides a comprehensive overview of media archaeology as a theoretical approach and methodological framework. It examines the key concepts, leading scholars, and major debates within the field, while also exploring practical applications in contemporary media studies...",
      "grade": "P1",
      "reason": "系统梳理媒介考古学的理论源流和核心主张，论证清晰，信息密度高",
      "url": "https://semanticscholar.org/xxx",
      "doi": "10.1177/xxxx",
      "citations": 89
    }
    // ... 更多 P0/P1 论文
  ]
}
```

**关键字段说明**:

- `statistics`: 统计信息（输入总数、各等级数量、保留数量）
- `papers`: 所有 P0/P1 论文的完整信息
  - 每篇论文包含：
    - `id`: 唯一标识
    - `title`: 标题
    - `authors`: 作者列表
    - `journal`: 期刊名称
    - `year`: 发表年份
    - `source`: 数据源（cnki/semanticscholar）
    - `abstract`: **论文摘要**（完整内容）
    - `grade`: 评估等级（P0/P1）
    - `reason`: 评估理由
    - `url`: 下载链接
    - `doi`: DOI
    - `citations`: 引用次数
  - **阶段5只需读取此文件，无需再处理 YAML**

**为什么包含完整信息**:
- 阶段5 可以直接使用此文件，无需重复处理 YAML
- 包含摘要便于生成书籍清单和检索总结
- 结构化格式便于程序解析

---

### 步骤4: 控制台输出统计

**输出示例**:
```
✅ 论文分析完成
- 输入总数: 148 篇
- P0 核心必读: 12 篇
- P1 重要参考: 28 篇
- P2 相关文献: 65 篇 (已过滤)
- P3 不相关: 43 篇 (已过滤)
- 保留论文: 40 篇

📁 分析结果已保存到:
- temp/iter-1/*.yaml (已更新，40 篇)
- analysis_summary.json (结构化摘要)

⏱️  分析耗时: 5.34 分钟
```

**为什么**: 让用户快速了解分析结果，验证是否符合预期

## 论文等级标准

| 等级 | 定义 | 处理方式 |
|------|------|----------|
| **P0 核心必读** | 奠基性文献、开创性理论/方法 | **保留**，必须下载并精读 |
| **P1 重要参考** | 重要理论补充、论证扎实 | **保留**，建议下载并阅读 |
| **P2 相关文献** | 主题相关但贡献有限 | **自动删除** |
| **P3 不相关** | 主题偏离、质量不足 | **自动删除** |

**详细评估标准**：见 [paper-grading.md](../paper-grading.md)

## 目录结构

```
topics/<选题名称>/planning/temp/iter-1/
├── cnki_01.yaml                   # 原始检索结果（阶段2生成）
├── cnki_02.yaml                   # 分析后添加 grade/reason（阶段3更新）
├── s2_01.yaml                     # 只保留 P0/P1（阶段3过滤）
└── analysis_summary.json          # 分析摘要（阶段5读取此文件）⭐
```

## 数据流

```
*.yaml (检索结果) + research-proposal.md (研究背景)
    ↓
paper_analysis_deepseek.py (DeepSeek 分析)
    ↓
*.yaml (更新，添加 grade/reason，删除 P2/P3)
    ↓
analysis_summary.json (结构化摘要)
```

## 完整示例

```bash
# ===== 阶段3: 智能分析 =====
# 从项目根目录执行（符合项目 Python 环境规范）
uv run python .claude/skills/search-planner/scripts/paper_analysis_deepseek.py \
    --temp-dir topics/媒介物质性研究/planning/temp/iter-1 \
    --project-dir topics/媒介物质性研究 \
    --concurrency 20

# 查看分析摘要
cat topics/媒介物质性研究/planning/temp/iter-1/analysis_summary.json | jq .
```

## 设计优势

### 1. In-place 更新的优势
- 分析结果直接覆盖原始文件
- 最终 YAML 文件只包含 P0/P1 高质量论文
- 文件数量少，易于管理

### 2. 结构化摘要的优势
- 阶段5 直接读取摘要，**无需重复处理 YAML**
- 显著减少 I/O 和解析开销
- 包含完整信息（含摘要），支持独立使用

### 3. 并发分析的优势
- 20 并发大幅提高效率（20 倍）
- 充分利用 DeepSeek API 的并发能力
- 大幅缩短分析时间

## 故障排除

### 分析脚本参数错误

```bash
# 查看帮助信息
uv run .claude/skills/search-planner/scripts/paper_analysis_deepseek.py --help
```

### DeepSeek API 调用失败

**可能原因**:
1. API Key 未配置或无效
2. 网络问题
3. API 限流

**解决方法**:
```bash
# 检查 API Key 是否配置
grep DEEPSEEK_API_KEY .env

# 测试 API 连接
curl https://api.deepseek.com/v1/models \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY"
```

### 摘要文件格式错误

```bash
# 验证 JSON 格式
cat topics/选题/planning/temp/iter-1/analysis_summary.json | jq .
```

### 查看被过滤的论文

如果需要查看被过滤的 P2/P3 论文，可以在运行阶段3 之前备份原始数据：

```bash
# 备份原始检索结果
cp topics/选题/planning/temp/iter-1/*.yaml topics/选题/planning/temp/iter-1/backup/

# 运行分析后，对比保留的论文
ls topics/选题/planning/temp/iter-1/*.yaml  # 只含 P0/P1
ls topics/选题/planning/temp/iter-1/backup/*.yaml  # 所有原始论文
```

## 下一步

进入 **[阶段5: 生成清单和总结](05-output-generation.md)**，基于分析摘要生成必读书籍清单和检索信息总结。
