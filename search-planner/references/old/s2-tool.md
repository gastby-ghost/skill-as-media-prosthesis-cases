# Semantic Scholar 检索工具使用指南

## 概述

`paper-search-tool` 是基于 Semantic Scholar API 的论文检索工具，支持英文论文的快速检索和元数据获取。

## 环境准备

**首次使用前，需要安装依赖**：

```bash
# 1. 确保在项目根目录（包含 .venv 的目录）
cd <项目根目录>

# 2. 使用 uv 安装 S2 工具的依赖（使用根目录 .venv）
uv pip install -r .claude/skills/search-planner/scripts/paper-search-tool/requirements.txt
```

## 命令格式

```bash
# 切换到工具目录
cd .claude/skills/search-planner/scripts/paper-search-tool

# 使用 uv run 执行检索（使用根目录 .venv）
uv run search_papers.py \
    -s <检索词> \
    -o <输出文件.yaml> \
    --max-results <数量>
```

## 参数说明

| 参数 | 说明 | 必需 | 示例 |
|------|------|------|------|
| `-s, --search` | 检索词或短语 | 是 | `"media materiality"` |
| `-o, --output` | 输出文件路径（YAML 格式） | 是 | `output.yaml` |
| `--max-results` | 最大结果数 | 否，默认 100 | `50` |

## 检索语法

### 基础检索

**单词检索**：
```bash
-s "media"
```

**短语检索**（推荐）：
```bash
-s "media materiality"
```

**布尔检索**：
```bash
-s "media AND archaeology"
-s "media OR medium"
-s "media -broadcast"
```

### 高级检索

**作者检索**：
```bash
-s "author:Gitelman"
```

**年份检索**：
```bash
-s "media materiality year:2000-2023"
```

**期刊检索**：
```bash
-s "media materiality source:\"New Media & Society\""
```

**字段组合**：
```bash
-s "title:\"Understanding Media\" author:McLuhan"
```

**否定检索**：
```bash
-s "media -television"
```

### 实用检索策略

**同义词扩展**：
```bash
# 同时检索多个同义词
-s "(media OR medium) AND materiality"
```

**相关概念**：
```bash
-s "media archaeology OR media genealogy"
```

**限定领域**：
```bash
-s "media materiality (communication OR philosophy)"
```

**经典文献追踪**：
```bash
# 检索高被引论文
-s "media materiality citationCount:>50"
```

## 输出格式

输出的 YAML 文件包含以下结构：

```yaml
search_expressions:
  - expression: "media materiality"
    papers:
      - title: "The Title of the Paper"
        authors:
          - name: "Author Name"
            institution: "Institution Name"
        abstract: "Paper abstract text..."
        year: 2023
        venue: "Journal Name"
        citationCount: 42
        influentialCitationCount: 15
        publicationTypes:
          - "JournalArticle"
        fieldsOfStudy:
          - "Communication"
          - "Media Studies"
        openAccessPdf:
          url: "https://..."
        journal:
          name: "New Media & Society"
          volume: "25"
          pages: "1234-1256"
        doi: "10.1177/xxxxx"
        url: "https://www.semanticscholar.org/paper/..."
```

## 与 CNKI 的区别

| 特性 | CNKI | Semantic Scholar |
|------|------|------------------|
| 主要语言 | 中文 | 英文 |
| 检索语法 | 字段代码（TI, SU, KY） | 自然语言 + 布尔运算 |
| 需要登录 | 是（可能需要验证码） | 否 |
| 输出格式 | YAML | YAML |
| 并发支持 | 有限（浏览器池） | 无限制（API） |
| 引用数据 | 基础引用数 | 详细引用统计 |
| PDF 下载 | 需要权限 | 提供 OA 链接 |

## 使用场景

### 场景1：单次检索

```bash
cd .claude/skills/search-planner/scripts/paper-search-tool

uv run search_papers.py \
    -s "media materiality" \
    -o /tmp/s2_01.yaml \
    --max-results 50
```

**注意**：在 search-planner 工作流中，本工具由 **subagent 调用**，只需输出到临时文件（`/tmp/`）。主任务负责读取临时文件、合并结果、保存到统一路径。

### 场景2：多检索式批量检索

```python
import subprocess
import os

os.chdir('.claude/skills/search-planner/scripts/paper-search-tool')

queries = [
    ("media materiality", "/tmp/s2_01.yaml"),
    ("media archaeology", "/tmp/s2_02.yaml"),
    ("actor-network theory media", "/tmp/s2_03.yaml")
]

for query, output_file in queries:
    subprocess.run([
        "uv", "run", "search_papers.py",
        "-s", query,
        "-o", output_file,
        "--max-results", "30"
    ])
```

**临时文件**：输出到 `/tmp/`，由主任务负责合并到统一路径。

### 场景3：与 CNKI 结合

```bash
# 1. 先检索 CNKI 中文文献（输出到临时文件）
cd .claude/skills/search-planner/scripts/cnki-search-tool
uv run main.py adv "TI='媒介物质性'" -o /tmp/cnki_01.yaml

# 2. 再检索 Semantic Scholar 英文文献（输出到临时文件）
cd ../paper-search-tool
uv run search_papers.py -s "media materiality" -o /tmp/s2_01.yaml

# 3. 主任务读取临时文件、合并并去重，保存到统一路径 planning/search-results.yaml
```

## 最佳实践

### 1. 检索词选择

- ✅ 使用**短语检索**：`"media materiality"`
- ❌ 避免太宽泛：`"media"`
- ✅ 结合布尔运算：`"(media OR medium) AND archaeology"`

### 2. 结果数量

- 精确定位：`--max-results 20`
- 广泛检索：`--max-results 100`
- 不建议：`--max-results 500+`（后续处理困难）

### 3. 检索策略

**从宽到窄**：
1. 先用宽泛检索式发现领域概况
2. 基于结果调整检索词
3. 使用更精确的检索式深度检索

**同义词扩展**：
```bash
# 第一轮：核心概念
-s "media archaeology"

# 第二轮：相关术语
-s "digital archaeology"
-s "media genealogy"
```

## 注意事项

1. **API 限流**：Semantic Scholar API 有请求频率限制，避免短时间内大量请求
2. **结果排序**：默认按相关性排序，可以添加 `year:2020-2023` 限定最新文献
3. **开放获取**：`openAccessPdf.url` 字段提供免费 PDF 下载链接
4. **引用统计**：
   - `citationCount`：总引用数
   - `influentialCitationCount`：高影响力引用数（来自顶刊）

## 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 结果为空 | 检索词拼写错误或太冷门 | 检查拼写，尝试更通用的检索词 |
| API 超时 | 网络问题或 API 限流 | 等待几秒后重试 |
| 结果不相关 | 检索式太宽泛 | 使用短语检索和布尔运算精确化 |
| 缺少元数据 | 论文信息不完整 | 这是 Semantic Scholar 数据源的限制 |
