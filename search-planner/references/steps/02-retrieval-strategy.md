# 阶段2: 一般检索策略生成

## 目标

生成 `planning/search-strategy-v{N}.md`，让阶段3能够据此自动创建 `search_tasks.json` 并执行检索。

阶段2 的职责是写清“检什么、为什么检、下一轮怎么补”，不是手工编排脚本参数。

## 必读输入

- `exploration/research-proposal.md`
- `exploration/idea-log.md`
- `planning/foundational-resources.md`
- 最新一轮 `planning/search-summary-v*.md`（如果是迭代轮）
- `exploration/deepening-proposal-v{N}.md`（如果用户在做深化检索）

## 建议结构

```markdown
# 检索策略 v{N}

## 1. 本轮目标
- 要补哪些理论 / 对象 / 方法 / 工具维度
- 为什么这些维度在上一轮仍不足

## 2. 检索方向
### 方向A
- 中文关键词:
- 英文关键词:
- 预期补充:
- 排除项:

### 方向B
- 中文关键词:
- 英文关键词:
- 预期补充:
- 排除项:

## 3. 质量控制
- 年份范围
- 语言权重
- 文献类型偏好
- 需要避免的低相关主题

## 4. 本轮完成标准
- 哪些缺口补到什么程度就算达标
```

## 生成原则

- 优先围绕上一轮 `search-summary-v{N-1}.md` 中的薄弱维度补洞
- 中文检索式面向 CNKI，英文检索式面向 OpenAlex
- 不要把宽泛关键词堆成清单；每个方向都要对应明确的研究缺口
- 一般阶段默认关注近年的增量文献，奠基性经典已由阶段0/1承担

## 重要约束

- `search_tasks.json` 由阶段3自动生成
- 如果你写的是深化轮，先复用上一轮有效方向，再增加新的补洞方向
