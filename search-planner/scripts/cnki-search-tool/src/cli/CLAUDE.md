# CLI 模块

## 概述

使用 Click 框架的命令行界面。提供用户友好的命令用于搜索 CNKI、批处理和文献转换。

## 架构

```
main.py（CLI 入口点）
    ├── search 命令    - 按标题简单搜索
    ├── adv 命令       - 高级专业搜索
    ├── batch 命令     - 从文件批量搜索
    ├── export 命令    - 转换 JSON 为 BibTeX
    └── pdf-batch 命令 - PDF 批处理（pdf_batch.py）
```

## 模块说明

| 模块 | 职责 | 核心功能 |
|--------|----------------|--------------|
| **main.py** | CLI 编排 | Click 命令、参数解析、异步执行 |
| **pdf_batch.py** | PDF 批处理 | 从 PDF 提取标题、批量搜索 |

## 命令

### 1. search - 简单搜索

按标题搜索单篇文章：

```bash
python main.py search "论文标题"
python main.py search "新质生产力赋能乡村文化振兴"
```

**功能说明**：
1. 打开 CNKI 首页
2. 搜索标题
3. 提取文献引用（GB/T 7714-2015）
4. 转换为 BibTeX
5. 保存到 `citations.json`

**输出**：
```
Title: 新质生产力赋能乡村文化振兴
Journal: 中国农村经济
Year: 2024

BibTeX:
@article{...}

Saved to: citations.json
```

### 2. adv - 高级搜索

执行专业检索表达式：

```bash
# 单个表达式
python main.py adv "TI='人工智能' AND KY='深度学习'"

# 多个表达式
python main.py adv "TI='人工智能'" "TI='机器学习'" "TI='深度学习'"

# 带年份范围
python main.py adv "TI='人工智能' AND (YE>=2020 AND YE<=2024)"

# 每个表达式获取更多文章
python main.py adv "TI='大数据'" --articles 10

# 更高并发
python main.py adv "TI='云计算'" --pool-size 10 --no-headless

# 自定义输出
python main.py adv "TI='区块链'" --output results.yaml
```

**字段代码**：
- `TI` = 标题 (Title)
- `KY` = 关键词 (Keywords)
- `AU` = 作者 (Author)
- `SU` = 主题 (Subject)
- `YE` = 年份 (Year)
- `AB` = 摘要 (Abstract)

**操作符**：`AND`、`OR`、`NOT`、`>=`、`<=`

**选项**：
- `-n, --articles INTEGER`：每个表达式的文章数（默认：5）
- `-p, --pool-size INTEGER`：并发池大小（默认：5）
- `-o, --output TEXT`：输出 YAML 文件（默认：`advanced_search_results.yaml`）

**功能说明**：
1. 打开 CNKI 高级搜索页面
2. 输入专业表达式
3. 提取搜索结果（标题、URL、元数据）
4. 并发抓取文章详情
5. 保存到 YAML，包含完整元数据

**输出**：
```yaml
search_expressions:
  - expression: "TI='人工智能' AND KY='深度学习'"
    execution_time: "2026-02-02T15:30:00"
    total_found: 127
    scraped_count: 5
    articles:
      - title: "人工智能在深度学习中的应用研究"
        url: "https://kns.cnki.net/kcms2/article/..."
        year: "2024"
        authors: ["张三", "李四"]
        detail:
          abstract: "本文研究了人工智能..."
          keywords: ["人工智能", "深度学习"]
          authors_detail: [...]
          institutions: [...]
          funds: [...]
```

### 3. batch - 批量搜索

从文件搜索多个查询：

```bash
python main.py batch queries.txt
```

**queries.txt 格式**：
```
新质生产力赋能乡村文化振兴
人工智能在深度学习中的应用
区块链技术研究
```

**选项**：继承全局 `--output` 选项

**功能说明**：
1. 从文件读取查询（每行一个）
2. 对每个查询执行简单搜索
3. 在 JSON 中累积结果
4. 报告成功计数

**输出**：
```
Completed: 3 queries, 3 citations found
Results saved to: citations.json
```

### 4. export - 导出到 BibTeX

将 JSON 文献转换为 BibTeX 格式：

```bash
python main.py export citations.json -o output.bib
python main.py export citations.json -o references.bib
```

**选项**：
- `-o, --output`：输出 BibTeX 文件（默认：`citations.bib`）

**功能说明**：
1. 从文件加载 JSON
2. 提取 `bibtex` 字段
3. 写入 `.bib` 文件

**输出格式**：
```bibtex
@article{author2024title,
  title={Title},
  author={Author},
  journal={Journal},
  year={2024},
  doi={...}
}

@article{author2023another,
  ...
}
```

### 5. pdf-batch - PDF 批处理

从 PDF 提取标题并批量搜索：

```bash
python main.py pdf-batch /path/to/pdfs
```

**功能说明**：
1. 递归查找目录中的所有 PDF
2. 提取文件名作为标题（下划线分割策略）
3. 批量搜索 CNKI 获取文献
4. 将结果保存到 JSON

**配置**（settings.json）：
```json
{
  "pdf_processing": {
    "filename_pattern": "**/*.pdf",
    "title_extraction": "underscore_split"
  }
}
```

## 全局选项

### --headless / --no-headless

控制浏览器可见性：

```bash
# 默认：无头模式（不可见、更快）
python main.py search "论文标题"

# 显示浏览器（调试、手动干预）
python main.py search "论文标题" --no-headless
```

**使用场景**：
- `--headless`：生产环境、CI/CD、快速执行
- `--no-headless`：调试、验证码处理、演示

### --output, -o

指定输出文件：

```bash
# 用于 search/batch 命令（JSON）
python main.py search "论文" --output results.json

# 用于 adv 命令（YAML）
python main.py adv "TI='人工智能'" --output data.yaml
```

## 实现细节

### 异步执行

所有命令使用 `asyncio`：

```python
async def run_search():
    searcher = CNKISearcher(headless=headless, output_file=output)
    result = await searcher.search(query)
    # ...

asyncio.run(run_search())
```

### 上下文传递

Click 上下文存储全局选项：

```python
@click.group()
@click.option('--headless/--no-headless', default=True)
@click.option('--output', '-o', default='citations.json')
@click.pass_context
def cli(ctx, headless, output):
    ctx.ensure_object(dict)
    ctx.obj['headless'] = headless
    ctx.obj['output'] = output

@cli.command()
@click.pass_context
def search(ctx, query):
    headless = ctx.obj['headless']  # 访问全局选项
    output = ctx.obj['output']
```

### 错误处理

```python
if result:
    click.echo(f"Title: {result.get('title', 'N/A')}")
else:
    click.echo("No citation found", err=True)
```

## 常见工作流

### 工作流 1：单篇文献

```bash
# 搜索并导出 BibTeX
python main.py search "论文标题" --output temp.json
python main.py export temp.json -o citation.bib
```

### 工作流 2：文献综述

```bash
# 创建 queries.txt，包含研究关键词
cat > queries.txt <<EOF
TI='人工智能' AND KY='医疗'
TI='机器学习' AND KY='诊断'
TI='深度学习' AND KY='影像'
EOF

# 运行高级搜索
python main.py adv --articles 10 --pool-size 7 --output review.yaml

# 结果包含：摘要、关键词、作者、基金
```

### 工作流 3：PDF 文集

```bash
# 从下载的 PDF 提取文献
python main.py pdf-batch ~/papers --output citations.json

# 转换为 BibTeX 用于 LaTeX
python main.py export citations.json -o references.bib
```

### 工作流 4：调试

```bash
# 显示浏览器以查看发生了什么
python main.py adv "TI='测试'" --no-headless --pool-size 1

# 降低并发以避免验证码
python main.py adv "TI='人工智能'" --pool-size 3
```

## 添加新命令

### 模板

```python
@cli.command()
@click.argument('required_arg')
@click.option('--optional', '-o', default='value', help='描述')
@click.pass_context
def new_command(ctx, required_arg, optional):
    """命令描述"""
    headless = ctx.obj['headless']
    output = ctx.obj['output']

    async def run():
        # 异步逻辑
        pass

    asyncio.run(run())
```

### 示例：统计命令

```python
@cli.command()
@click.option('--json', 'as_json', is_flag=True, help='以 JSON 格式输出')
@click.pass_context
def stats(ctx, as_json):
    """显示搜索统计"""
    # 加载并分析结果
    # 以表格或 JSON 格式输出
    pass

# 注册到 cli
cli.add_command(stats)
```

## 重要提示

### 命令组合
- 使用 `@click.group()` 作为主 CLI
- 使用 `@cli.command()` 作为子命令
- 使用 `@click.pass_context` 访问全局选项

### 异步最佳实践
- 始终使用 `asyncio.run()` 执行异步函数
- 不要混合同步和异步代码
- 使用正确的 async/await 语法

### 错误消息
- 使用 `click.echo(message, err=True)` 输出错误
- 提供有用的错误消息
- 包含修复问题的建议

### 用户体验
- 为长时间运行的操作显示进度（adv 命令）
- 显示摘要统计
- 使用格式化输出（表格、颜色等）
