# Skill as Media Prosthesis: Case Repository

This repository contains three academic research workflow skills used as the case study in the paper "Skill作为媒介义体：Agent+Skill系统中的媒介中介结构" (Skill as Media Prosthesis: Media Mediation Structure in Agent+Skill Systems).

## 论文案例对应

| Skill | 论文章节 | 角色 |
|-------|---------|------|
| `topic-explorer` | §4.6-§4.9 主案例 | 选题打磨 skill，展示阻抗-适应螺旋的持续展开（99 commits） |
| `search-planner` | §4.9 外接层案例 | 文献检索 skill，通过概念边界账本与 topic-explorer 协调 |
| `paper-pipeline` | §4.9 外接层案例 | 文献处理 skill，通过文献摘要与 topic-explorer 协调 |

## Git 历史

本仓库保留了三个 skill 在原始研究项目中的完整 commit 历史（共 171 个 commit），可追溯每次阻抗-适应螺旋的展开过程：

- `topic-explorer`: 99 commits——展示"建模选题认知过程 + 约束激发 agent"这一预期捕获（intended capture）在持续使用中的反复精确化
- `search-planner`: 66 commits
- `paper-pipeline`: 19 commits（部分历史因 filter 丢失，核心演化保留）

约 42% 的变更是重构（refactor），显示螺旋中的适应不只是对技术阻力的被动回应——其中相当部分是创作者对预期捕获本身的重新理解。

## 三个 skill 简介

### topic-explorer
学术研究选题打磨 skill——从模糊想法协作探索到结构化研究方案。核心机制：
- **概念边界账本**（`concept-boundary-ledger`）：承重概念状态追踪（暂定→检索校准→已校准→已定稿），把概念漂移纳入可管理的状态序列
- **状态检测脚本**（`detect_state.py`）：三层检测模型（第 0 层阻断检查 / 第 1 层阶段判定 / 第 2 层上下文修饰），把模糊的阶段判断编码为结构化逻辑
- **跨 skill 协调**：与 search-planner（通过概念边界账本）和 paper-pipeline（通过文献摘要）的双向接口

### search-planner
学术文献检索 skill，支持快速/定向/系统三种检索模式，执行 CNKI + OpenAlex 检索。

### paper-pipeline
论文处理统一流水线，PDF→结构化素材→参考卡片→摘要→文献对话。

## 论文引用

如果你在研究中使用了本仓库或参考了论文框架，请引用：

```bibtex
@misc{skillAsMediaProsthesis2026,
  title={Skill作为媒介义体：Agent+Skill系统中的媒介中介结构},
  author={Shan},
  year={2026},
  note={Case repository: https://github.com/gastby-ghost/skill-as-media-prosthesis-cases}
}
```

## License

MIT
