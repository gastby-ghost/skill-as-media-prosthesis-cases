# CNKI 检索工具使用指南

## 概述

`cnki-search-tool` 是 CNKI（中国知网）的高级检索工具，支持复杂的检索式和中文论文元数据获取。

## 环境准备

**首次使用前，需要安装依赖**：

```bash
# 1. 确保在项目根目录（包含 .venv 的目录）
cd <项目根目录>

# 2. 使用 uv 安装 CNKI 工具的依赖（使用根目录 .venv）
uv pip install -r .claude/skills/search-planner/scripts/cnki-search-tool/requirements.txt

# 3. 安装 Playwright 浏览器
uv run playwright install
```

## 命令格式

```bash
# 切换到工具目录
cd .claude/skills/search-planner/scripts/cnki-search-tool

# 使用 uv run 执行检索（使用根目录 .venv）
# 注意：全局选项（如 --headless）必须放在子命令之前
uv run main.py --headless \
    adv <检索式> \
    -o <输出文件.yaml> \
    --articles <数量> \
    --pool-size <并发数>
```

## 参数说明

| 参数 | 说明 | 必需 | 示例 |
|------|------|------|------|
| `--headless` | 无头模式（不显示浏览器） | 否，默认 True | `--headless` 或 `--no-headless` |
| `adv` | 高级检索模式 | 是 | `adv` |
| `<检索式>` | CNKI 高级检索式 | 是 | `"TI='媒介物质性'"` |
| `-o, --output` | 输出文件路径（YAML 格式） | 是 | `output.yaml` |
| `--articles` | 每个检索式获取的论文数 | 否，默认 5 | `20` |
| `--pool-size` | 浏览器并发数 | 否，默认 5 | `3` |

**重要**：全局选项（如 `--headless`）必须放在子命令（如 `adv`）之前。

## CNKI 高级检索语法

### 基础运算符

| 运算符 | 含义 | 示例 |
|--------|------|------|
| `+` 或 `OR` | 或（任一满足） | `'媒介'+'传播'` |
| `*` 或 `AND` | 且（同时满足） | `'媒介'*'物质性'` |
| `-` 或 `NOT` | 非（排除） | `'电视'-'广播'` |

### 字段代码

| 字段代码 | 字段名 | 示例 |
|----------|--------|------|
| `TI` | 篇名 | `TI='媒介物质性'` |
| `SU` | 主题 | `SU='媒介环境学'` |
| `KY` | 关键词 | `KY='传播学'` |
| `AB` | 摘要 | `AB='数字媒介'` |
| `AU` | 作者 | `AU='麦克卢汉'` |
| `AF` | 作者单位 | `AF='清华大学'` |
| `FU` | 基金 | `FU='国家自然科学基金'` |
| `JN` | 刊名 | `JN='新闻与传播研究'` |
| `RF` | 参考文献 | `RF='Understanding Media'` |

### 复杂检索式示例

**主题检索**：
```bash
SU=('媒介物质性'+'media materiality') * SU=('考古学'+'archaeology')
```

**篇名+关键词组合**：
```bash
TI='媒介环境学' AND KY='技术哲学'
```

**排除特定内容**：
```bash
TI='数字媒介' - '广播电视'
```

**作者+单位**：
```bash
AU='麦克卢汉' * AF='多伦多大学'
```

**限定期刊**：
```bash
SU='传播学' AND JN=('新闻与传播研究'+'国际新闻界')
```

**学位论文检索**：
```bash
(DD=硕士 OR DD=博士) AND SU=行动者网络
```

## 输出格式

输出的 YAML 文件包含以下结构：

```yaml
articles:
  - title: "论文标题"
    authors:
      - name: "作者姓名"
        institution: "作者单位"
    abstract: "论文摘要"
    keywords:
      - "关键词1"
      - "关键词2"
    journal:
      name: "期刊名称"
      year: 2023
      volume: "10"
      issue: "2"
      pages: "45-60"
    doi: "10.xxxx/xxxxx"
    citations: 15
    url: "https://kns.cnki.net/..."
```

## 使用场景

### 场景1：单次检索

```bash
cd .claude/skills/search-planner/scripts/cnki-search-tool

uv run main.py --headless \
    adv "TI='媒介物质性'" \
    -o /tmp/cnki_01.yaml \
    --articles 30
```

**注意**：在 search-planner 工作流中，本工具由 **subagent 调用**，只需输出到临时文件（`/tmp/`）。主任务负责读取临时文件、合并结果、保存到统一路径。

### 场景2：多检索式批量检索

**重要**：每次命令只执行一个检索表达式并保存到一个文件。如需多个检索，请多次调用命令：

```python
import subprocess
import os

os.chdir('.claude/skills/search-planner/scripts/cnki-search-tool')

queries = [
    ("TI='媒介物质性'", "/tmp/cnki_01.yaml"),
    ("SU='媒介环境学'", "/tmp/cnki_02.yaml"),
    ("KY='技术哲学'", "/tmp/cnki_03.yaml")
]

for query, output_file in queries:
    subprocess.run([
        "uv", "run", "main.py", "--headless",
        "adv", query,
        "-o", output_file,
        "--articles", "20"
    ])
```

**为什么这样设计**：
- 每个检索式对应独立的输出文件，便于追溯和管理
- 避免混合不同检索词的结果
- 更容易在后续分析中定位来源
- **临时文件**：输出到 `/tmp/`，由主任务负责合并到统一路径

### 场景3：与 Semantic Scholar 结合

先检索 CNKI 中文文献，再检索 Semantic Scholar 英文文献。两个工具都由 subagent 调用，输出到临时文件，最后由主任务合并并保存到统一路径 `planning/search-results.yaml`。

## 注意事项

1. **选项顺序**：全局选项（`--headless`）必须放在子命令之前，例如 `uv run main.py --headless adv ...`
2. **并发数限制**：`--pool-size` 不宜过大（建议 3-5），否则可能触发反爬
3. **验证码处理**：如遇到验证码，使用 `--no-headless` 手动处理，或降低并发数
4. **检索式引号**：检索式中的字符串必须用单引号包裹（如 `TI='媒介物质性'`）
5. **输出文件格式**：建议使用 `.yaml` 格式，便于后续处理
6. **网络要求**：需要稳定的网络连接，CNKI 访问可能需要校园网或 VPN

## 故障排除

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 检索结果为空 | 检索式语法错误 | 检查字段代码和运算符，确保使用正确的引号 |
| 触发验证码 | 并发数过高 | 降低 `--pool-size` 到 2-3 |
| 程序卡住 | 网络问题 | 检查网络连接，可能需要校园网 |
| 无法保存结果 | 输出路径不存在 | 确保输出目录存在，使用绝对路径 |
