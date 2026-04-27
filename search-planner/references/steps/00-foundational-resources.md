# 阶段0: 奠基性资源识别

## 目标

生成 `topics/<选题>/planning/foundational-resources.md`，为后续奠基性检索提供明确的候选书目与论文。

这一步的重点不是“联网查全”，而是根据研究问题先给出可信的奠基性资源清单，再让阶段1去补元数据。

## 读取输入

必须读取：

- `exploration/idea-log.md`

按需补充读取（如存在）：

- `exploration/concept-boundary-ledger.md`（如果选题已迭代，ledger 中的承重概念边界帮助判断哪些资源是真正的奠基性资源）
- `exploration/research-proposal.md`
- `exploration/literature-matrix.md`
- `exploration/research-gap.md`
- `exploration/conversation-position.md`
- 最新的 `exploration/deepening-proposal-v{N}.md`

## 识别原则

### 书籍

优先列出 3 类：

- 理论源头著作
- 方法论著作
- 领域内公认经典

### 论文

优先列出 3 类：

- 提出核心概念的开创性论文
- 方法论奠基论文
- 高影响力综述或争议性节点论文

## 输出模板

```markdown
# 奠基性资源清单

## 1. 奠基性书籍

### 理论源头
- 书名
  - 作者:
  - 年份:
  - 核心贡献:
  - 与本选题的关系:

### 方法论
- 书名
  - 作者:
  - 年份:
  - 核心贡献:
  - 与本选题的关系:

## 2. 奠基性论文

### 核心理论论文
- 论文标题
  - 作者:
  - 年份:
  - 核心概念:
  - 阶段1目标: 获取 DOI / 摘要 / 引用数

### 方法论论文
- 论文标题
  - 作者:
  - 年份:
  - 核心概念:
  - 阶段1目标: 获取 DOI / 摘要 / 引用数
```

## 质量要求

- 不追求长清单，优先高确定性的代表作
- 每条都要说明“为什么它对该选题是奠基性的”
- 论文条目至少写清标题、作者、年份，方便阶段1精准检索
- 如果某条只具备弱把握，不要伪装成经典，直接标注“待验证”
