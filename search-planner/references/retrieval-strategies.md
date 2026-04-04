# 检索策略示例

检索式模板，覆盖 TOMT 维度和常见非 TOMT 检索场景。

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
