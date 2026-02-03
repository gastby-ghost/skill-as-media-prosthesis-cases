# 检索结果整理与下载

当 `planning/` 目录中有多个检索结果文件后，可以使用以下工具进行整理和下载。

## 1. 论文筛选和合并工具

**脚本位置**: `scripts/paper_filter.py`

### 功能
- 从多个 YAML 检索结果文件中读取论文数据
- 支持交互式为论文添加优先级（p0/p1/p2）
- 将中文和英文论文分别合并到单独文件
- 自动扩展优先级范围（默认 p0+p1，不够时添加 p2）

### 环境准备

**首次使用前，需要安装依赖**：

```bash
# 1. 确保在项目根目录（包含 .venv 的目录）
cd <项目根目录>

# 2. 使用 uv 安装依赖（使用根目录 .venv）
uv pip install -r .claude/skills/search-planner/scripts/requirements.txt
```

### 使用方法

```bash
# 方式1: 使用快捷脚本
./.claude/skills/search-planner/scripts/paper-filter.sh \
    -d topics/人机物共进化传播史/planning -i

# 方式2: 直接使用 uv run
uv run python .claude/skills/search-planner/scripts/paper_filter.py \
    -d topics/人机物共进化传播史/planning -i
```

### 命令参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `-d, --dir` | 检索结果目录（必需） | `topics/xxx/planning` |
| `-i, --interactive` | 交互式为论文添加优先级 | `-i` |
| `-n, --number` | 直接筛选指定数量的论文 | `-n 20` |
| `-p, --priorities` | 指定优先级范围（逗号分隔） | `-p p0,p1,p2` |
| `--no-expand` | 不自动扩展 p2 | `--no-expand` |

### 使用场景

**交互式筛选**（推荐首次使用）：
```bash
./.claude/skills/search-planner/scripts/paper-filter.sh \
    -d topics/人机物共进化传播史/planning -i
```
程序会逐篇显示论文，你输入 `p0`/`p1`/`p2` 来标记优先级。

**自动筛选**（已确定优先级）：
```bash
# 筛选前 20 篇
./.claude/skills/search-planner/scripts/paper-filter.sh \
    -d topics/人机物共进化传播史/planning -n 20

# 自定义优先级范围
./.claude/skills/search-planner/scripts/paper-filter.sh \
    -d topics/人机物共进化传播史/planning -p p0,p1,p2

# 不自动扩展 p2
./.claude/skills/search-planner/scripts/paper-filter.sh \
    -d topics/人机物共进化传播史/planning --no-expand
```

### 输出文件

| 文件 | 内容 |
|------|------|
| `filtered-papers-zh.yaml` | 中文论文列表 |
| `filtered-papers-en.yaml` | 英文论文列表 |

---

## 2. 论文下载助手

**脚本位置**: `scripts/paper_downloader.py`

### 功能
- 使用 Playwright 打开论文 URL
- 为每篇论文打开一个浏览器标签页
- 用户手动点击下载链接并处理反爬
- 监控下载目录，统一管理下载文件
- 跟踪已下载的论文

### 环境准备

**首次使用前，需要安装依赖**：

```bash
# 1. 确保在项目根目录（包含 .venv 的目录）
cd <项目根目录>

# 2. 安装依赖（使用根目录 .venv）
uv pip install -r .claude/skills/search-planner/scripts/requirements.txt

# 3. 安装 Playwright 浏览器
uv run playwright install chromium
```

### 使用方法

```bash
# 方式1: 使用快捷脚本
./.claude/skills/search-planner/scripts/paper-downloader.sh \
    -i topics/人机物共进化传播史/planning/filtered-papers-zh.yaml \
    -d topics/人机物共进化传播史/downloads

# 方式2: 直接使用 uv run
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
    -i topics/人机物共进化传播史/planning/filtered-papers-zh.yaml \
    -d topics/人机物共进化传播史/downloads
```

### 命令参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `-i, --input` | 输入文件（filtered-papers-*.yaml） | `filtered-papers-zh.yaml` |
| `-d, --download-dir` | 下载目录 | `topics/xxx/downloads` |
| `-b, --browser` | 浏览器类型（chromium/firefox） | `-b firefox` |

### 交互命令

程序运行时，可使用以下命令：

| 命令 | 说明 |
|------|------|
| `done` | 完成下载，退出程序 |
| `status` | 查看当前下载状态 |
| `help` | 显示帮助信息 |

### 使用场景

**下载中文论文**：
```bash
./.claude/skills/search-planner/scripts/paper-downloader.sh \
    -i topics/人机物共进化传播史/planning/filtered-papers-zh.yaml \
    -d topics/人机物共进化传播史/downloads
```

**下载英文论文**：
```bash
./.claude/skills/search-planner/scripts/paper-downloader.sh \
    -i topics/人机物共进化传播史/planning/filtered-papers-en.yaml \
    -d topics/人机物共进化传播史/downloads
```

**使用 Firefox 浏览器**：
```bash
./.claude/skills/search-planner/scripts/paper-downloader.sh \
    -i filtered-papers-zh.yaml \
    -b firefox
```

---

## 完整工作流程示例

```bash
# 1. 执行检索，自动生成必读书目清单
检索执行 人机物共进化传播史

# 2. 查看必读书目清单
cat topics/人机物共进化传播史/planning/reading-list-v1.md

# 3. （可选）使用辅助脚本进行论文筛选和下载
#    交互式为论文添加优先级
./.claude/skills/search-planner/scripts/paper-filter.sh \
    -d topics/人机物共进化传播史/planning -i

#    筛选并合并论文（中英分离）
./.claude/skills/search-planner/scripts/paper-filter.sh \
    -d topics/人机物共进化传播史/planning -n 20

#    下载中文论文
./.claude/skills/search-planner/scripts/paper-downloader.sh \
    -i topics/人机物共进化传播史/planning/filtered-papers-zh.yaml \
    -d topics/人机物共进化传播史/downloads

#    下载英文论文
./.claude/skills/search-planner/scripts/paper-downloader.sh \
    -i topics/人机物共进化传播史/planning/filtered-papers-en.yaml \
    -d topics/人机物共进化传播史/downloads
```

---

## 注意事项

1. **依赖管理**：所有工具使用项目根目录的 `.venv`（由 uv 管理）
2. **环境变量**：API Key 等敏感信息存储在根目录的 `.env` 文件中
3. **浏览器驱动**：Playwright 浏览器只需安装一次（`uv run playwright install`）
4. **下载目录**：建议为每个选题创建独立的 `downloads/` 目录
5. **手动下载**：CNKI 等网站可能有反爬机制，需要手动处理验证码或下载限制

---

## 故障排除

### 问题1：Playwright 浏览器未安装
```bash
# 错误信息：Executable doesn't exist
# 解决方法：
uv run playwright install chromium
```

### 问题2：模块未找到
```bash
# 错误信息：ModuleNotFoundError: No module named 'xxx'
# 解决方法：
uv pip install -r .claude/skills/search-planner/scripts/requirements.txt
```

### 问题3：CNKI 访问受限
- 检查网络连接
- 考虑使用校园网或 VPN
- 降低并发数或手动处理验证码
