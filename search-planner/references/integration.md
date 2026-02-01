# 技能集成

## 调用关系

### 调用者

| Skill | 场景 |
|-------|------|
| topic-explorer | 选题探索后生成初始检索方向 |

### 协作者

| Skill | 交互 |
|-------|------|
| literature-dialogue | 基于检索方向进行文献对话 |
| reference-library | 将检索到的文献导入素材库 |

### 消费者

| Skill | 用途 |
|-------|------|
| research-designer | 基于检索结果进行研究设计 |
| research-iterator | 迭代过程中补充检索 |

## 数据流

```
topic-explorer → search-planner → literature-dialogue
                         ↓
                   reference-library
                         ↓
                   research-designer
                         ↓
                   research-iterator
```
