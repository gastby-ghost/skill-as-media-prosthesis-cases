# 检索维度模块

本目录包含 Search Planner 的三种检索维度模块。

## 维度模块

### 1. 理论维度 (theory.md)

**目的**: 构建理论框架,检索经典理论文献

**关键词类型**:
- 理论框架 (Theoretical Frameworks)
- 核心概念 (Core Concepts)
- 关键学者 (Key Scholars)

**数据库**:
- JSTOR
- Google Scholar
- CNKI (中国知网)

**检索策略**:
1. 优先检索经典理论文献
2. 关注核心学者的代表著作
3. 追踪理论对话和批判

**预期产出**:
- 经典理论著作: 10-15部/篇
- 理论综述: 2-3篇

### 2. 方法维度 (method.md)

**目的**: 寻找研究方法,检索方法论文献

**关键词类型**:
- 研究方法 (Research Methods)
- 数据来源 (Data Sources)
- 分析工具 (Analysis Tools)

**数据库**:
- Google Scholar
- Web of Science
- SAGE Research Methods

**检索策略**:
1. 寻找方法论相关文献
2. 关注质性研究方法
3. 检索方法综述和比较

**预期产出**:
- 方法学论文: 5-8篇
- 方法综述: 2-3篇

### 3. 实证维度 (empirical.md)

**目的**: 获取实证证据,检索最新实证研究

**关键词类型**:
- 案例研究 (Case Studies)
- 实证证据 (Empirical Evidence)
- 最新进展 (Recent Developments)

**数据库**:
- PsycINFO
- ERIC
- Google Scholar

**检索策略**:
1. 检索近5年实证研究
2. 关注核心期刊的最新研究
3. 寻找元分析和系统综述

**预期产出**:
- 实证研究: 15-20篇
- 元分析/系统综述: 2-3篇

## 输出格式

每个维度模块生成符合 `search-plan.md` 接口格式的输出:

```yaml
dimensions:
  - dimension: "理论"
    keywords: ["关键词1", "关键词2"]
    databases: ["数据库1", "数据库2"]
    search_strategy: "检索策略说明"
```

详细格式定义参见 [shared/interfaces.md](../../../shared/interfaces.md)。

## 使用方式

### 在 SKILL.md 中引用

```markdown
## 三种检索维度

详见 [modules/dimensions/](./modules/dimensions/)。
```

### 在交互模式中使用

- **模式 A (AI 建议)**: 自动使用所有三个维度
- **模式 B (基于素材库)**: 基于已有文献生成每个维度的策略
- **模式 C (用户主导)**: 允许用户选择特定维度

## 相关文档

- [Skill 定义](../../SKILL.md)
- [共享接口格式](../../../shared/interfaces.md)
