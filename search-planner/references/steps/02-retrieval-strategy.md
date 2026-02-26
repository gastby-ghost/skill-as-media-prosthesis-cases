# 阶段2: 一般论文检索策略生成

## 前置条件

**本阶段在阶段0和阶段1完成后执行**：
- 阶段0：奠基性资源识别（已生成 `foundational-resources.md`）
- 阶段1：奠基性论文定向检索（已完成）

## 两种模式

本阶段支持两种模式，**只有输入上下文不同，其他流程完全一致**：

### 一般模式
- **输入**: 选题目录（`@topics/选题名称`）
- **输入上下文**: 研究问题 + 奠基性资源清单
- **输出**: `search_tasks.json`

### 深化模式
- **输入**: 深化提案文件（`@topics/选题/exploration/deepening-proposal-v{N}.md`）
- **输入上下文**: 深化提案 + 过去检索策略（`search-strategy-v{N}.md`）
- **输出**: `search_tasks.json`

**模式自动识别**：
- 输入路径以 `exploration/deepening-proposal-v{N}.md` 结尾 → 深化模式
- 输入路径是选题目录 → 一般模式

---

## 核心定位

**本阶段生成一般论文的检索任务配置**。

与阶段1的区别：
| 维度 | 阶段1（奠基性论文） | 阶段2（一般论文） |
|------|---------------------|-------------------|
| 检索策略 | 作者名 + 核心概念 | 主题词组合 |
| 时间范围 | 1980-2010（更早） | 2010-至今（较近） |
| 评级方式 | 自动 P0 | DeepSeek 分析 |

## 输入

### 一般模式输入

**动态加载**（根据选题目录实际存在的文件）：

**优先级1（必须加载）**：
- `exploration/research-proposal.md` - 研究方案
- `exploration/idea-log.md` - 选题想法
- `planning/foundational-resources.md` - 奠基性资源清单（阶段0输出）

**优先级2（高优先级，存在则加载）**：
- `exploration/literature-matrix.md` - 文献整理矩阵
- `exploration/research-gap.md` - 研究空白识别
- `exploration/conversation-position.md` - 学术对话定位

**优先级3（中优先级，存在则加载）**：
- `output/arguments.yaml` - 结构化论证（如果已经生成）
- `planning/search-summary-v*.md` - 之前的检索总结

### 深化模式输入

**固定加载**（必须存在）：
- 深化提案文件：`exploration/deepening-proposal-v{N}.md`
- 过去检索策略：`planning/search-strategy-v{N}.md`（自动查找最新版本）

## 输出

### 一般模式输出
- **文件**: `planning/search-strategy-v{N}.md`（检索策略文档）
- **最终**: `planning/temp/iter-{N}/search_tasks.json`（检索任务配置）

### 深化模式输出
- **文件**: `planning/search-strategy-v{N}.md`（迭代后的检索策略文档）
- **最终**: `planning/temp/iter-{N}/search_tasks.json`（检索任务配置）

## 执行方式

- **是否使用 subagent**: 否
- **原因**: 需要理解研究背景，生成检索方向
- **策略生成**: Claude 直接分析并生成 `search-strategy-v{N}.md`
- **JSON 转换**: 使用 `generate_search_tasks.py` 从 strategy 生成 search_tasks.json

---

## 工作流程

```
┌─────────────────────────────────────────────┐
│ 阶段2: 一般论文检索策略生成（Claude）          │
│ ├─ 步骤1: 扫描选题目录结构                    │
│ ├─ 步骤2: 智能加载上下文（按优先级）           │
│ ├─ 步骤3: 分析研究问题的核心维度              │
│ ├─ 步骤4: 设定宏观检索方向（7个维度）          │
│ ├─ 步骤5: 生成检索策略文档                    │
│ └─ 步骤6: 生成 search_tasks.json             │
└─────────────────────────────────────────────┘
```

---

## 步骤详解

### 步骤1: 扫描选题目录结构

**目的**：了解选题目录下已有哪些文件，避免遗漏重要上下文。

**操作**：
```bash
# 列出 exploration 目录下的所有文件
Glob: topics/<选题名称>/exploration/*.md

# 列出 planning 目录下的已有文件
Glob: topics/<选题名称>/planning/*.md
```

### 步骤2: 智能加载上下文

**加载优先级**：

#### 优先级1（必须加载）
- `exploration/research-proposal.md` - 研究方案（核心上下文）
- `exploration/idea-log.md` - 选题想法（背景上下文）
- `planning/foundational-resources.md` - 奠基性资源清单（阶段0输出）

#### 优先级2（高优先级，存在则加载）
- `exploration/literature-matrix.md` - 文献整理矩阵
- `exploration/research-gap.md` - 研究空白识别
- `exploration/conversation-position.md` - 学术对话定位

#### 优先级3（中优先级，存在则加载）
- `output/arguments.yaml` - 结构化论证
- `planning/search-summary-v*.md` - 之前的检索总结

### 步骤3: 分析研究问题的核心维度

基于研究方案，识别：
- **核心研究领域**（如：媒介物质性研究、数字劳动）
- **理论视角**（如：行动者网络理论、技术哲学、媒介环境学）
- **研究方法论**（如：民族志、话语分析、案例研究）
- **关键概念**（如：物质性、中介性、技术化）

### 步骤4: 设定宏观检索方向（7个维度）

#### 4.1 研究领域与学科范围

```yaml
示例：
- 核心学科：新闻传播学
- 相关学科：社会学、哲学、科学技术研究（STS）
- 排除学科：工程技术、计算机科学（除非涉及具体技术批判）
```

#### 4.2 理论视角偏好

```yaml
示例：
- 首要理论：媒介物质性、行动者网络理论（ANT）
- 次要理论：媒介环境学、技术哲学
- 对话理论：后现象学、物质文化研究
```

#### 4.3 研究方法论偏好

```yaml
示例：
- 理论思辨：理论框架构建、概念分析
- 实证研究：民族志、案例研究、话语分析
- 历史研究：媒介考古学、思想史
- 跨学科方法：STS研究、科学技术论
```

#### 4.4 时间范围设定

```yaml
示例：
- 核心文献：2010-2020（理论发展期）
- 前沿文献：2020-至今（当前研究动态）

# 注意：奠基性文献（1980-2010）已在阶段1检索
```

#### 4.5 语言偏好

```yaml
示例：
- 中文文献：60%（本土化研究、中国语境）
- 英文文献：40%（国际前沿、理论源头）
```

#### 4.6 文献类型偏好

```yaml
示例：
- 期刊论文：CSSCI、SSCI、核心期刊
- 会议论文：顶级会议（如 AoIR、ICWSM）
- 学位论文：优秀博士论文（方法论参考）
```

#### 4.7 质量标准设定

```yaml
示例：
- 期刊影响力：CSSCI、SSCI、核心期刊
- 引用次数：近期论文 > 20 引用
- 作者声誉：领域内知名学者
- 理论贡献：提出核心概念、理论框架、方法论创新
```

### 步骤5: 生成检索策略文档

生成 `planning/search-strategy-v{N}.md`：

```markdown
# 检索策略 - v1

## 基本信息
- **选题名称**: [选题名称]
- **迭代轮次**: 第 1 轮
- **设定时间**: [时间]

---

## 检索目标

基于研究方案《...》，本轮检索旨在：
1. [目标1]
2. [目标2]
...

---

## 宏观检索方向

### 1. 研究领域与学科范围
...

### 2. 理论视角偏好
...

### 3. 研究方法论偏好
...

### 4. 时间范围设定
- **核心文献**（2010-2020）：理论发展期
- **前沿文献**（2020-至今）：当前研究动态
- **注**：奠基性文献已在阶段1检索

### 5-7. 语言/类型/质量标准
...

---

## 检索范围与优先级

### 高优先级检索方向
1. [方向1]
2. [方向2]

### 中优先级检索方向
3. [方向3]
4. [方向4]

### 低优先级检索方向
5. [方向5]

---

## 预期结果
- **目标数量**: 每轮 50-100 篇（上限 300 篇累计）
- **P0 核心必读**: 10-15 篇
- **P1 重要参考**: 30-50 篇
```

### 步骤6: 生成 search_tasks.json

使用 `generate_search_tasks.py`：

```bash
uv run python /home/shan/Humans_Mechines_Evolution/.claude/skills/search-planner/scripts/generate_search_tasks.py \
    --strategy /home/shan/Humans_Mechines_Evolution/topics/选题名称/planning/search-strategy-v1.md \
    --output /home/shan/Humans_Mechines_Evolution/topics/选题名称/planning/temp/iter-1/search_tasks.json \
    --iteration 1
```

---

## 检索方向的迭代优化原则

**第1轮检索**：
- 范围：宽泛覆盖核心领域
- 目标：识别主要理论源流和研究脉络

**第2轮检索**：
- 范围：针对覆盖不足的方向补充
- 目标：深化特定主题或理论视角

**第3轮检索**：
- 范围：精准定位高价值文献
- 目标：追踪核心学者、补充遗漏

---

## 预期结果调整

**原上限（50-100 篇）已调整**：
- 每轮检索目标：50-100 篇原始论文
- 累计上限：**300 篇**高质量论文（P0+P1）
- 停止条件：基于覆盖度评估（见阶段5）

---

## 下一步

进入 **[阶段3-4: 检索、分析与总结](03-search-pipeline.md)**，使用整合脚本执行完整流程。
