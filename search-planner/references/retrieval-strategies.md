# 检索策略示例

检索式模板，覆盖 TOMT 维度和常见非 TOMT 检索场景。

⚠️ **模板为补充，优先从 ledger 推导**：生成检索式时，优先从 `concept-boundary-ledger.md` 中各承重概念的 `synonyms`、`cross_discipline_mapping`、`nearby_concepts` 字段推导。本文件的模板用于补充 ledger 未覆盖的方向，或在 ledger 缺失时作为 fallback。不要跳过 ledger 直接套模板——这会丢失选题特定的术语映射和搜索经验。

## TOMT 维度检索式

### 理论维度 (Theory)

CNKI：
```yaml
- "SU=('媒介物质性'+'技术哲学')"
- "KY=('行动者网络'+'媒介')"
- "TI=('后人类主义'+'媒介')"
```

OpenAlex：
```yaml
- "media materiality"
- "actor-network theory media"
- "posthumanism media"
```

### 对象维度 (Object)

CNKI：
```yaml
- "SU=('社交媒体'+'平台治理')"
- "SU=('人工智能'+'新闻传播')"
- "TI=('算法推荐'+'用户行为')"
```

OpenAlex：
```yaml
- "social media platform governance"
- "artificial intelligence journalism"
- "algorithmic recommendation user behavior"
```

### 方法维度 (Method)

CNKI：
```yaml
- "SU=('媒介考古学'+'方法论')"
- "KY=('话语分析'+'传播研究')"
- "SU=('历史分析'+'技术变迁')"
```

OpenAlex：
```yaml
- "media archaeology methodology"
- "discourse analysis communication research"
- "historical method technology studies"
```

### 工具维度 (Tool)

CNKI：
```yaml
- "SU=('大语言模型'+'传播')"
- "SU=('推荐算法'+'平台')"
- "TI=('生成式人工智能'+'媒体')"
```

OpenAlex：
```yaml
- "large language models communication"
- "recommender systems platform studies"
- "generative ai media"
```

## 非 TOMT 检索场景

以下场景适用于快速检索和定向检索，不按 TOMT 维度组织。

### 按作者检索

CNKI：
```yaml
- "AU=彭兰 社交媒体"
- "AU=卡斯特 网络社会"
```

OpenAlex：
```yaml
- "author.display_name:\"Castells Manuel\" AND network society"
- "author.display_name:\"Peng Lan\" AND social media"
```

### 按研究方法检索

CNKI：
```yaml
- "KY=('系统综述'+'元分析')"
- "KY=('扎根理论'+'质性研究')"
- "KY=('实验法'+'传播效果')"
```

OpenAlex：
```yaml
- "systematic review AND meta-analysis AND communication"
- "grounded theory AND qualitative AND media"
- "experimental AND \"media effects\""
```

### 按具体案例/平台检索

CNKI：
```yaml
- "KY=('微博'+'舆情')"
- "KY=('抖音'+'短视频')"
- "KY=('微信'+'信息传播')"
```

OpenAlex：
```yaml
- "Weibo AND \"public opinion\""
- "TikTok AND \"short video\""
- "WeChat AND \"information diffusion\""
```

### 按时间演变/历史检索

CNKI：
```yaml
- "KY=('技术演进'+'传播史')"
- "KY=('媒介变迁'+'历史分析')"
```

OpenAlex：
```yaml
- "\"technological evolution\" AND \"communication history\""
- "\"media transformation\" AND historical"
```

### 按争议/辩论检索

CNKI：
```yaml
- "KY=('XX'+'争议')"
- "KY=('XX'+'批评')"
```

OpenAlex：
```yaml
- "\"XX\" AND (debate OR controversy)"
- "\"XX\" AND (critique OR criticism)"
```

### 按跨学科交叉检索

CNKI：
```yaml
- "KY=('社会学'+'传播学')"
- "KY=('心理学'+'媒介')"
```

OpenAlex：
```yaml
- "sociology AND \"communication studies\""
- "psychology AND media"
```

### 最新研究追踪

CNKI（通常通过年份筛选）：
```yaml
- "KY=('大语言模型'+'新闻')"
```

OpenAlex（可指定年份范围）：
```yaml
- "\"large language model\" AND journalism"
```

### 综述论文定位

CNKI：
```yaml
- "TI=('综述'+'XX领域')"
- "KY=('文献综述'+'XX')"
```

OpenAlex：
```yaml
- "\"systematic review\" AND \"XX field\""
- "\"literature review\" AND XX"
```

## 跨学科映射检索

当研究主题涉及多个学科时，同一现象可能在不同学科使用完全不同的术语。

### 术语映射示例

| 研究概念 | 传播学 | 社会学/心理学 | 计算机科学 |
|---------|--------|-------------|-----------|
| 信息茧房 | filter bubble / echo chamber | homophily / selective exposure | filter effect / recommender bias |
| 人机协作 | human-AI collaboration | sociotechnical system | human-in-the-loop |
| 算法偏见 | algorithmic bias | digital inequality | fairness / debiasing |
| 协同演化 | reciprocal influence | co-evolution | feedback loop / reinforcement |

### 类比检索

当目标概念在学术文献中可能不存在直接对应时，寻找类似的结构/机制。仍遵循二元限定原则，将复杂概念拆为多个二元检索：

```yaml
# 研究问题: "算法与用户偏见的协同强化"
# 直接检索可能结果少 → 类比检索（每个检索式仍≤2概念）

CNKI:
  - "回音室 选择性接触"         # 类似机制：选择性接触的强化效应
  - "算法推荐 反馈循环"         # 技术视角：推荐系统的反馈机制
  - "信息同质化 社交网络"        # 社会网络视角：同质化机制

OpenAlex:
  - "\"filter bubble\" AND \"confirmation bias\""       # 经典组合
  - "\"recommender system\" AND \"feedback loop\""      # 技术视角
  - "\"homophily\" AND \"algorithm\""                   # 社会学视角
```

### 从综述论文反向检索

当某个方向的直接检索困难时，先找综述论文，从综述的参考文献中找到原始研究：

```yaml
CNKI:
  - "综述 核心概念"
  - "回顾 核心概念"

OpenAlex:
  - "\"systematic review\" AND \"核心概念\""
  - "\"literature review\" AND \"核心概念\""
```

## 迭代写法建议

### 系统检索迭代

- 第 1 轮先覆盖 Theory / Object 主干
- 第 2 轮针对 `search-summary-v1.md` 的薄弱维度补洞
- 第 3 轮以后优先缩小范围，不要继续堆宽泛关键词

### 定向检索

- 聚焦用户指定的方向，不需要全维度覆盖
- 检索式围绕具体需求设计
- 通常一轮即可，除非覆盖不足

### 快速检索

- 2-4 个检索式即可
- 中英各半
- 不需要迭代
