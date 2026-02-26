# 检索策略示例

本文件提供常见研究领域的检索策略示例，Claude 将根据具体选题动态调整。

## 理论维度检索策略

### 目标

构建理论框架，识别核心概念和关键学者

### CNKI 检索式

```yaml
# 核心概念检索
- "TI='媒介物质性'"
- "SU='媒介环境学'+'技术哲学'"
- "KY='行动者网络'+'媒介'"
- "TI='媒介' AND KY='物质性'"

# 学者检索
- "AU='麦克卢汉'"
- "AU='尼尔·波兹曼'"
- "AU='拉图尔'"

# 理论组合
- "SU=('媒介环境学'+'技术决定论')"
- "TI=('媒介'+'技术')*('演化'+'进化')"
```

### Semantic Scholar 检索式

```yaml
# 核心概念检索
- "media materiality"
- "media archaeology"
- "actor-network theory media"
- "technical media"
- "distributed agency media"

# 学者检索
- "author:McLuhan"
- "author:Postman"
- "author:Latour"
- "author:Gitelman"

# 理论组合
- "media ecology technology"
- "medium theory"
- "philosophy of technology"
- "science and technology studies"
```

### 奠基性文献追踪

**奠基性著作**（阶段0识别，阶段1检索）：
1. McLuhan, M. (1964). *Understanding Media*
2. Postman, N. (1985). *Amusing Ourselves to Death*
3. Ong, W. (1982). *Orality and Literacy*
4. Latour, B. (1992). *Technology is society made durable*

**检索策略**（阶段1：奠基性论文定向检索）：
```bash
# 使用作者名 + 核心概念精准检索
-s "author:McLuhan AND \"Understanding Media\""
-s "author:Postman AND \"Amusing Ourselves to Death\""

# CNKI 检索式
"AU=麦克卢汉 AND KY=媒介"
"AU=拉图尔 AND KY=行动者网络"
```

**注意**：奠基性文献的检索策略与一般文献不同，详见 [01-foundational-search.md](steps/01-foundational-search.md)。

## 方法维度检索策略

### 目标

寻找合适的研究方法，学习数据收集和分析方法

### CNKI 检索式

```yaml
# 方法检索
- "SU=('媒介考古学'+'研究方法')"
- "TI='媒介考古学' AND KY='方法论'"
- "SU=('技术史'+'历史分析法')"
- "TI=('传播史'+'文献研究')"

# 跨学科方法
- "SU=('跨学科研究'+'方法')"
- "KY=('文本分析'+'话语分析')"
```

### Semantic Scholar 检索式

```yaml
# 方法检索
- "media archaeology methodology"
- "archaeology of knowledge media"
- "historical method technology studies"
- "digital methods media"
- "computational research communication"

# 具体方法
- "discourse analysis methodology"
- "content analysis media"
- "ethnography digital media"
- "mixed methods communication"
```

### 方法论文献优先级

**必读方法论奠基性著作**：
1. Foucault, M. (1972). *The Archaeology of Knowledge*
2. Kittler, F. (1990). *Discourse Networks 1800/1900*
3. Zielinski, S. (2006). *Deep Time of the Media*

**检索策略**：
```bash
# 先检索奠基性方法论著作
-s "archaeology of knowledge"
-s "discourse networks"
```

## 实证维度检索策略

### 目标

获取实证证据，了解最新研究进展

### CNKI 检索式

```yaml
# 核心问题
- "SU=('传播史'+'技术变迁')"
- "TI='数字媒介' AND KY='认知'"
- "SU=('新媒体'+'影响')*('认知'+'行为')"

# 案例
- "KY='案例研究' AND SU=('数字媒介'+'新媒体')"
- "TI='智能媒介' AND KY='应用'"

# 最新研究
- "SU=('人工智能'+'传播')"
- "TI='算法' AND KY='推荐'"
```

### Semantic Scholar 检索式

```yaml
# 核心问题
- "communication history technology"
- "digital media cognitive effect"
- "artificial intelligence communication"
- "algorithm studies media"
- "platform studies"

# 案例研究
- "social media platform ethnography"
- "algorithm case study"
- "digital media usage survey"

# 最新研究（限定年份）
- "digital media effects year:2018-2024"
- "social media cognition year:2020-2024"
```

### 实证研究优先级

**高影响力实证研究**：
- 顶级期刊的实证研究
- 高被引的实证论文
- 近5年的突破性发现

**检索策略**：
```bash
# 限定顶级期刊
-s "digital media source:\"New Media & Society\""
-s "social media source:\"Journal of Communication\""

# 限定高被引
-s "digital media citationCount:>50 year:2018-2024"
```

## 迭代优化策略

### 第1轮：宽泛检索

目标：发现领域概况和核心文献

```yaml
CNKI:
  - "SU='媒介'"  # 宽泛主题
  - "TI='媒介'"  # 宽泛标题

Semantic Scholar:
  - "media"      # 宽泛检索
  - "communication technology"  # 组合概念
```

### 第2轮：精确化

基于第1轮结果，添加限定词：

```yaml
CNKI:
  - "SU='媒介'*'物质性'"  # 添加核心概念
  - "TI='媒介'*'考古学'"  # 添加方法

Semantic Scholar:
  - "media AND materiality"  # 布尔组合
  - "media archaeology methodology"  # 添加方法限定
```

### 第3轮：补充空白

基于前两轮分析，识别未覆盖的领域：

```yaml
# 如果缺少媒介环境学文献
CNKI:
  - "AU='麦克卢汉'"
  - "AU='波兹曼'"
  - "SU='媒介环境学'"

Semantic Scholar:
  - "author:McLuhan"
  - "medium theory"
  - "media ecology"
```

## 同义词扩展策略

### 媒介物质性

```yaml
同义词组:
  - "媒介物质性"
  - "media materiality"
  - "materiality of media"
  - "material turn media"
```

### 媒介考古学

```yaml
同义词组:
  - "媒介考古学"
  - "media archaeology"
  - "archaeology of media"
  - "digital archaeology"
```

### 行动者网络

```yaml
同义词组:
  - "行动者网络"
  - "actor-network"
  - "ANT"
  - "actor-network theory"
```

## 优化技巧

### 1. 从高到低

先检索高质量文献，再扩展到一般文献：

```bash
# 第1步：顶级期刊
-s "media materiality source:\"New Media & Society\""

# 第2步：Q1/Q2 期刊
-s "media materiality source:\"Media, Culture & Society\""

# 第3步：不限定期刊
-s "media materiality"
```

### 2. 从新到旧

先检索最新文献，再追溯奠基性文献：

```bash
# 第1步：近5年
-s "media archaeology year:2019-2024"

# 第2步：近10年
-s "media archaeology year:2014-2024"

# 第3步：不限年份
-s "media archaeology"
```

### 3. 学者追踪

发现重要学者后，检索其全部著作：

```bash
# 作者检索
-s "author:Gitelman media"
-s "author:Peters media"

# 组合检索
-s "author:Gitelman (media OR materiality)"
```

## 特殊情况处理

### 中文检索不足

如果 CNKI 结果不足：

1. **扩大检索范围**：
   - 从精确匹配到模糊匹配
   - 从主题检索到全文检索
   - 添加相关学科

2. **补充英文检索**：
   - 在 Semantic Scholar 检索对应英文学术
   - 检索华裔学者的英文论文

### 英文检索结果过多

如果 Semantic Scholar 结果过多（>1000）：

1. **添加限定词**：
   - 限定年份：`year:2018-2024`
   - 限定期刊：`source:\"New Media & Society\"`
   - 限定字段：`title:\"media materiality\"`

2. **提高引用阈值**：
   - `citationCount:>10`
   - `influentialCitationCount:>5`

### 找不到相关文献

如果检索结果不相关：

1. **调整检索词**：
   - 尝试同义词
   - 尝试更宽泛的概念
   - 尝试跨学科检索

2. **检查领域差异**：
   - 该概念在其他领域的名称
   - 相关理论的其他表述

3. **咨询专家**：
   - 查看综述论文的参考文献
   - 查看领域 handbook 的推荐阅读
