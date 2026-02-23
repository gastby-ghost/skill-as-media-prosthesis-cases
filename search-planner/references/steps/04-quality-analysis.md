# 阶段3: 智能分析

## 输入
- `topics/<选题名称>/planning/temp/iter-{N}/*.yaml` - 检索结果
- `topics/<选题名称>/exploration/*` - 研究背景（动态加载）

**研究背景加载优先级**：
- **优先级1（必须）**：research-proposal.md + idea-log.md
- **优先级2（高优先级）**：literature-matrix.md, research-gap.md, conversation-position.md
- **优先级3（中优先级）**：arguments.yaml

## 输出
- `topics/<选题名称>/planning/temp/iter-{N}/*.yaml` - 更新后的检索结果（只保留 P0/P1，添加 grade/reason 字段）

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
│ ├─ 读取项目上下文（按优先级动态加载）          │
│ ├─ 20并发调用 DeepSeek API 评估论文          │
│ ├─ 过滤 P2/P3，保留 P0/P1                    │
│ └─ In-place 更新 YAML（添加 grade/reason）    │
└─────────────────────────────────────────────┘
```

## 步骤详解

### 步骤1: 调用分析脚本

**输入**: `planning/temp/iter-{N}/*.yaml`
**处理**: 调用 DeepSeek API 分析论文质量
**输出**: 更新后的 YAML 文件（只保留 P0/P1）

**执行命令**:
```bash
# ⚠️ 从项目根目录执行（符合项目 Python 环境规范）
uv run python .claude/skills/search-planner/scripts/paper_analysis_deepseek.py \
    --temp-dir topics/<选题名称>/planning/temp/iter-${iteration} \
    --project-dir topics/<选题名称> \
    --concurrency 20
```

**参数说明**:
- `--temp-dir` - 检索结果目录（读取并更新 YAML 文件）
- `--project-dir` - 项目目录（读取研究背景）
- `--concurrency` - 并发数（默认 20）

**脚本会自动**:
1. 读取 `temp/iter-N/*.yaml` 中的所有论文
2. 调用 DeepSeek API 分析
3. **In-place 更新 YAML**：添加 `grade` 和 `reason` 字段
4. **删除 P2/P3 论文**：只保留 P0/P1

**为什么这么做**:
- DeepSeek API 提供智能评估，避免人工筛选
- 20 并发提高分析效率
- 自动删除低质量论文，减少后续处理

---

### 步骤2: 脚本执行流程

**脚本内部自动执行**:

#### 2.1 读取项目上下文
- **优先级1（必须）**：
  - 读取 `exploration/research-proposal.md`（研究方案）
  - 读取 `exploration/idea-log.md`（选题想法）
- **优先级2（高优先级，存在则读取）**：
  - 读取 `exploration/literature-matrix.md`（文献整理矩阵）
  - 读取 `exploration/research-gap.md`（研究空白）
  - 读取 `exploration/conversation-position.md`（学术对话定位）
- **优先级3（中优先级，存在则读取）**：
  - 读取 `output/arguments.yaml`（结构化论证）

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
- YAML 文件即包含完整信息，阶段4可直接读取

---

### 步骤3: 控制台输出统计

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
- temp/iter-1/*.yaml (已更新，仅 P0/P1，含 grade/reason)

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
└── s2_01.yaml                     # 只保留 P0/P1（阶段3过滤）
```

## 数据流

```
*.yaml (检索结果) + exploration/* (研究背景，动态加载)
    ↓
paper_analysis_deepseek.py (DeepSeek 分析)
    ↓
*.yaml (In-place 更新，添加 grade/reason，删除 P2/P3)
    ↓
阶段4直接读取 YAML 文件
```

## 完整示例

```bash
# ===== 阶段3: 智能分析 =====
# 从项目根目录执行（符合项目 Python 环境规范）
uv run python .claude/skills/search-planner/scripts/paper_analysis_deepseek.py \
    --temp-dir topics/媒介物质性研究/planning/temp/iter-1 \
    --project-dir topics/媒介物质性研究 \
    --concurrency 20

# 查看分析结果（YAML 文件已包含 grade 和 reason）
ls topics/媒介物质性研究/planning/temp/iter-1/
```

## 设计优势

### 1. In-place 更新的优势
- 分析结果直接覆盖原始文件
- 最终 YAML 文件只包含 P0/P1 高质量论文
- 文件数量少，易于管理
- YAML 文件包含完整信息（含 grade/reason），下一阶段可直接读取

### 2. 直接读取 YAML 的优势
- 无需生成中间的 JSON 文件
- 减少文件冗余和维护成本
- 阶段4脚本可直接读取 YAML 并生成总结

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

### 分析结果验证

```bash
# 检查 YAML 文件是否包含 grade/reason 字段
yq '.[].articles[] | select(.grade == "P0") | .title' topics/选题/planning/temp/iter-1/*.yaml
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

进入 **[阶段4: 补充书籍清单 + 生成检索总结](05-output-generation.md)**，直接读取 YAML 文件生成必读书籍清单和检索信息总结。
