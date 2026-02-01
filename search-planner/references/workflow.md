# 工作流程

## 三步流程

1. 读取上下文 → 2. 生成/优化 → 3. 输出计划

## 第1步：读取上下文

### 优先级加载

| 优先级 | 文件 | 说明 |
|--------|------|------|
| 1 | `planning/search-plan-v*.md` | 历史检索记录 |
| 2 | `exploration/research-proposal.md` | 研究方案 |
| 3 | `exploration/idea-log.md` | 选题想法 |
| 4 | `planning/literature-matrix.md` | 文献矩阵 |
| 5 | `planning/research-gap.md` | 研究空白 |
| 6 | `design/research-plan.md` | 研究设计 |
| 7 | `execution/iteration-history.md` | 迭代历史 |
| 8 | `.growth/timeline.md` | 项目时间线 |
| 9 | `assets/material_cards/*.md` | 素材卡片 |

### 版本检测

```bash
ls topics/{选题}/planning/search-plan-v*.md
```

- 存在：读取所有历史版本，从 v{N+1} 开始
- 不存在：首次生成，从 v1 开始

## 第2步：生成或优化

### 首次生成（v1）

基于 `research-proposal.md` 生成三维度检索策略：

| 维度 | 目标 |
|------|------|
| 理论维度 | 理论框架、核心概念、关键学者 |
| 方法维度 | 研究方法、数据来源、分析工具 |
| 实证维度 | 案例研究、实证证据、最新进展 |

### 迭代优化（v{N+1}）

基于项目进展调整：
- 从 `literature-matrix.md` 识别文献缺口
- 从 `research-gap.md` 调整检索重点
- 从 `research-plan.md` 调整方法检索

## 第3步：输出计划

生成 `planning/search-plan-v{N}.md`：
- 版本号自动递增
- 保留所有历史版本
- 记录变更说明
