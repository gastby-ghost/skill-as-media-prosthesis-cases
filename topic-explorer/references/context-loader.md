# 上下文加载规则

## 九级优先级加载

| 优先级 | 文件 | 用途 |
|--------|------|------|
| 1 | `exploration/research-proposal.md` | 现有研究方案 |
| 2 | `exploration/idea-log.md` | 原始想法 |
| 3 | `planning/literature-matrix.md` | 文献基础 |
| 4 | `planning/research-gap.md` | 研究价值 |
| 5 | `design/research-plan.md` | 研究方法 |
| 6 | `execution/iteration-history.md` | 演化路径 |
| 7 | `.growth/timeline.md` | 项目历史 |
| 8 | `assets/material_cards/*.md` | 具体文献 |
| 9 | `project.json` | 项目状态 |

## 阶段感知策略

| 阶段 | 重点加载 | 优化方向 |
|------|----------|----------|
| exploration | idea-log, proposal | 选题聚焦 |
| planning | literature-matrix, gap | 基于文献优化 |
| design | research-plan | 可行性验证 |
| execution | iteration-history | 基于结果调整 |
| output | 所有产物 | 整合输出 |

## 项目状态检测

```python
state = detect_project_state(topic_path)
# 返回: is_new, current_stage, existing_files, missing_files
```

详见: `history-manager.md`
