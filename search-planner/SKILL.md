---
name: search-planner
description: 智能检索执行系统 - Claude 直接调用 CNKI 和 Semantic Scholar 检索工具，智能分析论文质量并标注等级，自动过滤低质量文献，生成高质量论文汇总报告。**包含两大模式**：1) 检索执行（交互式）：`检索执行 [选题]` - Claude 动态生成检索策略并调用工具；2) 检索方向（半自动）：`检索方向 [选题]` - 生成检索计划文档。
---

# Search Planner - 智能检索执行系统

## 核心功能

智能检索执行系统，包含两大工作模式：

1. **检索执行模式**（交互式）：Claude 直接调用检索工具并智能分析
   - 基于项目上下文动态生成检索策略
   - 直接调用 CNKI 和 Semantic Scholar 检索工具
   - 智能评估论文相关性并标注等级（P0/P1/P2/P3）
   - **自动移除 P3 论文**（不相关），保留 P0/P1/P2
   - 基于分析结果决定优化策略并判断是否继续迭代

2. **检索方向模式**（半自动）：生成系统性检索方向文档
   - 基于项目完整上下文生成检索策略
   - 支持多次迭代优化
   - 输出包含高级检索式和必读书目的文档

## 触发命令

### 模式1：检索执行（交互式）

- `检索执行 [选题]` - 执行检索后由 Claude 智能分析
- `检索执行 @topics/xxx` - 基于 topic 目录执行检索
- `检索执行 [选题] --dimension 理论` - 只检索指定维度
- `检索执行 [选题] --iteration 2` - 执行第 N 轮迭代

### 模式2：检索方向（半自动）

- `检索方向 [选题]` - 为指定选题生成或更新检索方向文档
- `检索方向 @topics/xxx` - 基于 topic 目录生成检索方向
- `检索方向 @论文.pdf` - 基于单篇论文生成检索方向

## 快速开始

### 检索执行工作流程

```
用户请求 → Claude生成策略 → 调用检索工具 → 智能分析 → 优化决策 → 继续迭代/完成
```

**详细工作流程**：见 [workflow.md](references/workflow.md)

### 工具使用方法

- **CNKI 检索工具**：见 [cnki-tool.md](references/cnki-tool.md)
- **Semantic Scholar 检索工具**：见 [s2-tool.md](references/s2-tool.md)

### 检索策略示例

常见研究领域的检索策略：见 [retrieval-strategies.md](references/retrieval-strategies.md)

## 输入输出说明

### 输入：项目上下文（按优先级自动加载）

**优先级 1: 历史检索记录**（最高优先级）
- 自动检测并读取最新的 `planning/search-plan-v{N}.md`
- 首次调用：无历史记录
- 后续调用：读取所有历史版本，基于最新版本迭代

**优先级 2-10: 项目状态文件**
1. `exploration/research-proposal.md` - 现有研究方案
2. `exploration/idea-log.md` - 选题想法记录
3. `planning/literature-matrix.md` - 文献整理矩阵
4. `planning/research-gap.md` - 研究空白分析
5. `design/research-plan.md` - 研究设计
6. `execution/iteration-history.md` - 迭代历史
7. `.growth/timeline.md` - 项目时间线
8. `assets/material_cards/*.md` - 素材卡片
9. `project.json` - 项目元数据

### 输出文件

| 文件路径 | 内容 | 保留论文 |
|---------|------|----------|
| `planning/search-results-v{N}-iter{M}-{维度}.yaml` | 原始检索结果 | 全部 |
| `planning/search-analysis-v{N}-iter{M}-{维度}.yaml` | 智能分析报告 | P0/P1/P2 |
| `planning/search-decision-v{N}-iter{M}-{维度}.md` | 优化决策报告 | - |
| `planning/search-summary-v{N}.md` | 最终汇总报告 | P0/P1/P2 |

**重要**：自动移除 P3（不相关）论文，保留 P0/P1/P2 论文用于后续分析。

## 论文等级标准

**详细标准**：见 [paper-grading.md](references/paper-grading.md)

### 快速参考

| 等级 | 定义 | 阅读建议 |
|------|------|----------|
| **P0 核心必读** | 奠基性文献、顶级期刊高被引 | 必须下载并精读 |
| **P1 重要参考** | 重要理论补充、Q1/Q2期刊 | 建议下载并阅读 |
| **P2 相关文献** | 背景知识、相关领域 | 保留，需要时参考 |
| **P3 不相关** | 主题偏离、质量不足 | 自动移除 |

## 高级检索输出规范

### search-plan-v{N}.md 格式

**版本管理**：
- `v{N}` 为版本号，自动递增（v1, v2, v3...）
- 自动检测现有版本号：扫描 `planning/` 目录中的 `search-plan-v*.md` 文件
- 新版本号 = 最新版本号 + 1
- 保留所有历史版本，便于追溯和对比

### 高级检索语法指南

**完整语法**：见 [retrieval-strategies.md](references/retrieval-strategies.md)

### 快速参考

**知网（CNKI）**：
```
( 关键词A + 关键词B ) * ( 关键词C + 关键词D )
SU=('媒介物质性'+'media materiality') * ('考古学'+'archaeology')
```

**Semantic Scholar**：
```
"exact phrase" OR (keyword1 AND keyword2)
"media materiality" OR ("media" AND "archaeology")
```

## 工作流程

### 模式1：检索执行（交互式）

**详细流程**：见 [workflow.md](references/workflow.md)

**概览**：

1. **生成检索策略**（Claude）
   - 读取项目上下文
   - 分析研究问题和关键词
   - 生成中英文检索式

2. **执行检索**（Claude 调用工具）
   - 调用 CNKI 工具检索中文文献
   - 调用 Semantic Scholar 工具检索英文文献
   - 合并结果并保存

3. **智能分析**（Claude）
   - 评估每篇论文的相关性和质量
   - 标注等级（P0/P1/P2/P3）
   - **移除 P3 论文**（不相关）
   - 生成分析报告（包含 P0/P1/P2）

4. **优化决策**（Claude）
   - 评估检索质量是否达标
   - 识别研究空白和覆盖不足
   - 决定：停止 OR 继续迭代

5. **继续迭代**（如需要）
   - 基于分析结果调整检索策略
   - 重复步骤 2-4

### 模式2：检索方向（半自动）

#### 第1步：读取项目上下文

支持两种输入模式：

**模式 A：轻量模式**（用户只提供 @topic 或 @论文）
```
检索方向 @人机物共进化传播史
检索方向 @topics/xxx/exploration/research-proposal.md
检索方向 @某篇论文.pdf
```

**模式 B：完整模式**（有完整项目上下文）

按优先级顺序加载项目状态文件（同"检索执行模式"）。

#### 第2步：生成或优化检索方向

**首次生成（v1）**：
- 基于研究问题生成初始检索方向
- 规划三个维度的检索策略（理论/方法/实证）
- 包含高级检索式和必读书目清单

**迭代优化（v{N+1}）**：
- 分析最新版本 search-plan-v{N}.md
- 识别尚未覆盖的研究空白
- 基于项目进展调整检索策略

#### 第3步：生成版本化的检索计划

输出 `planning/search-plan-v{N}.md`，包含：

**YAML Front Matter**：
```yaml
---
title: "检索方向规划 v{N}"
version: {N}
created: "2026-02-01T10:00:00Z"
modified: "2026-02-01T10:00:00Z"
author: "search-planner"
depends_on:
  - "../exploration/research-proposal.md"
changelog:
  - version: {N}
    date: "2026-02-01"
    description: "生成初始检索方向"
lineage:
  - epoch-001
  - current
---
```

**正文结构**：
- 研究问题（从 research-proposal.md 提取）
- 检索维度（理论/方法/实证）
  - 检索目标
  - 核心必读书目（优先级 P0/P1/P2）
  - 高级检索式（CNKI + Semantic Scholar）
  - 预期产出
- 基于历史的优化（仅 v{N>1}）

## 必读书目分级标准

| 级别 | 符号 | 定义 | 下载建议 |
|------|------|------|----------|
| 核心必读 | ⭐⭐⭐ | 奠基之作，不读无法理解该领域 | 必须下载 |
| 重要参考 | ⭐⭐ | 关键补充，理解深化 | 建议下载 |
| 一般参考 | ⭐ | 背景知识，可选阅读 | 可选下载 |

**z-lib 下载建议**：
1. ⭐⭐⭐ 必读书目全部下载
2. ⭐⭐ 按需下载核心章节
3. ⭐ 仅下载无法通过其他渠道获取的

## 设计理念

### 1. Claude 智能优先

充分利用 Claude 的智能能力，无需硬编码规则或中间脚本：
- **检索策略生成**：Claude 基于项目上下文动态思考
- **质量评估**：Claude 智能判断论文相关性
- **优化决策**：Claude 基于分析结果推理
- **工具调用**：Claude 直接调用检索工具的命令行接口

### 2. 最小化 Scripts

遵循 skill-creator 原则，scripts/ 只包含真正需要的代码：
- **保留**：检索工具（cnki-search-tool、paper-search-tool）- 实际 API 调用
- **删除**：intelligent_search.py - 不必要的包装器
- **原则**：能用 Claude 直接做的就不要写脚本

### 3. 直接工具调用

Claude 直接调用现有工具，而非通过中间层：
```
❌ 错误：用户 → 脚本 → 检索工具
✅ 正确：用户 → Claude → 检索工具
```

### 4. 上下文优化

**自动移除不相关论文**：
- 移除 P3 论文（主题偏离、质量不足）
- 保留 P0/P1/P2 论文用于后续分析
- 原始检索结果保留所有论文（用于追溯）

### 5. 完整上下文感知

基于整个项目状态进行检索和分析：
- 从研究方案了解核心问题
- 从文献矩阵识别已有文献
- 从研究空白调整检索重点
- 从研究设计匹配方法需求

### 6. 历史意识与增量优化

每次迭代都基于历史结果：
- 避免重复检索相同内容
- 追溯检索策略的演化
- 对比不同版本的效果
- 持续改进检索方向

## 与其他 Skills 的关系

### 调用者
- **topic-explorer** - 在选题探索后调用 search-planner 生成初始检索方向

### 协作者
- **literature-dialogue** - 基于检索结果进行文献对话
- **reference-library** - 将检索到的文献导入素材库

### 消费者
- **research-designer** - 基于检索结果和研究空白进行研究设计
- **research-iterator** - 在迭代过程中可能需要补充检索

## 质量保证

生成检索和分析时，确保：

1. **覆盖全面**：三个维度（理论/方法/实证）全面覆盖研究领域
2. **关键词准确**：基于研究主题和学术规范生成关键词
3. **工具正确使用**：按照工具文档正确调用 CNKI 和 Semantic Scholar
4. **智能过滤**：准确识别并移除 P3 不相关论文
5. **增量优化**：基于历史版本持续改进，而非重复生成
6. **版本管理**：保留所有历史版本，便于追溯和对比

## 相关文档

- [详细工作流程](references/workflow.md) - 完整的检索执行流程
- [CNKI 工具使用指南](references/cnki-tool.md) - CNKI 检索工具详细说明
- [Semantic Scholar 工具使用指南](references/s2-tool.md) - Semantic Scholar 检索工具详细说明
- [检索策略示例](references/retrieval-strategies.md) - 常见领域的检索策略
- [论文等级标准](references/paper-grading.md) - 详细的论文评估标准
- [共享接口格式定义](../shared/interfaces.md)
- [项目总体架构](../../../structure.md)
