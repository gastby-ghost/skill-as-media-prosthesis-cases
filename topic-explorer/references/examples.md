# 工作流程示例

## 完整流程概述

```
选题探索 [想法]
  ↓
【阶段1】Idea捕获 → idea-log.md
  ↓
【阶段2】检索规划 → search-planner → search-plan-v{N}.md
  ↓
【阶段3】文献对话 → literature-dialogue → research-gap.md
  ↓
【阶段4】选题优化 → optimization-notes.md
  ↓
【阶段5】提案形成 → research-proposal.md
```

## 新选题流程

1. **初始化**: 检测新选题 → 创建目录结构 → 初始化 .growth/
2. **Idea捕获**: 关键词提炼 → 矛盾识别 → 创建 idea-log.md
3. **检索规划**: 调用 search-planner
4. **文献对话**: 调用 literature-dialogue
5. **优化讨论**: 基于研究空白调整选题
6. **提案形成**: 整合所有产出生成最终方案

## 增量优化流程

已有选题时：
1. **上下文加载**: 按优先级读取现有文件
2. **阶段检测**: 确定当前所处阶段
3. **增量优化**: 基于新想法/发现调整

## 阶段感知优化

| 阶段 | 优化重点 | 推荐模式 |
|------|----------|----------|
| exploration | 选题聚焦 | A 或 B |
| planning | 基于文献空白 | B |
| execution | 基于初步结果 | C |

## .growth/ 历史结构

```
.growth/
├── timeline.md      # 每次调用自动更新
├── epochs/          # 阶段完成时创建
└── mutations/       # 重要变更时创建
```

更多交互模式说明，见 `interaction-patterns.md`
