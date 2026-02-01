# 阶段5: 提案形成

## 阶段目标

整合前四阶段产物，输出结构化研究方案。

**输出**: `exploration/research-proposal.md`

## YAML Front Matter

```yaml
---
title: "选题标题"
version: 1.0
created: "ISO8601时间"
modified: "ISO8601时间"
author: "研究者姓名"
stage: exploration
status: in_progress
depends_on:
  - "../planning/literature-matrix.md"
  - "exploration/idea-log.md"
changelog:
  - version: 1.0
    date: "ISO8601时间"
    description: "初始研究方案"
lineage:
  - epoch-001
  - current
---
```

## 版本规则

| 类型 | 场景 | 递增 |
|------|------|------|
| 小版本 | 内容修订 | 1.0 → 1.1 |
| 大版本 | 重大变更 | 1.0 → 2.0 |

## 方案要素

1. 研究问题（RQ）
2. 假设/论点
3. 研究意义
4. 文献综述
5. 研究设计
6. 可行性与局限

详见: `topic-optimization.md`, `examples.md`
