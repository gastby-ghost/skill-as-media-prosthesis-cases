---
name: search-planner
description: 为研究选题生成系统性检索方向，支持多次迭代优化。读取项目完整上下文，生成 planning/search-plan-v{N}.md。增量优化：基于历史版本迭代，避免重复检索。
---

# Search Planner - 检索方向规划

## 核心理念

基于项目完整上下文生成检索策略，每次调用都能基于现有计划优化。

## 触发命令

`检索方向 [选题]` - 为指定选题生成或更新检索方向

## 输入输出

| 类型 | 文件 |
|------|------|
| 输入 | `planning/search-plan-v*.md`（历史记录）→ `research-proposal.md` → `literature-matrix.md` → 其他 |
| 输出 | `planning/search-plan-v{N}.md`（版本自动递增） |

## 三维度检索

| 维度 | 目标 |
|------|------|
| 理论维度 | 理论框架、核心概念、关键学者 |
| 方法维度 | 研究方法、数据来源、分析工具 |
| 实证维度 | 案例研究、实证证据、最新进展 |

## 迭代优化

- 首次：基于研究方案生成 v1
- 后续：基于最新版本迭代 v{N+1}，避免重复检索

## 详细文档

- [工作流程](references/workflow.md)
- [输出模板](references/output-template.md)
- [设计理念](references/design-principles.md)
- [技能集成](references/integration.md)
- [质量保证](references/quality.md)
