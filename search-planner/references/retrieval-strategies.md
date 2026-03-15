# 检索策略示例

本文件只提供写 `search-strategy-v{N}.md` 时可复用的方向模板。
英文源按 OpenAlex 组织，中文源按 CNKI 组织。

## 理论维度

### CNKI

```yaml
- "SU=('媒介物质性'+'技术哲学')"
- "KY=('行动者网络'+'媒介')"
- "TI=('后人类主义'+'媒介')"
```

### OpenAlex

```yaml
- "media materiality"
- "actor-network theory media"
- "posthumanism media"
```

## 对象维度

### CNKI

```yaml
- "SU=('社交媒体'+'平台治理')"
- "SU=('人工智能'+'新闻传播')"
- "TI=('算法推荐'+'用户行为')"
```

### OpenAlex

```yaml
- "social media platform governance"
- "artificial intelligence journalism"
- "algorithmic recommendation user behavior"
```

## 方法维度

### CNKI

```yaml
- "SU=('媒介考古学'+'方法论')"
- "KY=('话语分析'+'传播研究')"
- "SU=('历史分析'+'技术变迁')"
```

### OpenAlex

```yaml
- "media archaeology methodology"
- "discourse analysis communication research"
- "historical method technology studies"
```

## 工具维度

### CNKI

```yaml
- "SU=('大语言模型'+'传播')"
- "SU=('推荐算法'+'平台')"
- "TI=('生成式人工智能'+'媒体')"
```

### OpenAlex

```yaml
- "large language models communication"
- "recommender systems platform studies"
- "generative ai media"
```

## 迭代写法建议

- 第 1 轮先覆盖 Theory / Object 主干
- 第 2 轮针对 `search-summary-v1.md` 的薄弱维度补洞
- 第 3 轮以后优先缩小范围，不要继续堆宽泛关键词
