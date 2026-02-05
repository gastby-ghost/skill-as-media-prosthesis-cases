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
- 生成交互式 HTML 文件，包含所有论文信息和下载链接
- 在浏览器中打开，直接点击下载链接即可
- 自动跟踪下载状态（点击后链接变色标记为"已下载"）
- 支持按等级筛选、导出已下载列表
- 使用 localStorage 持久化存储下载状态

### 环境准备

**首次使用前，需要安装依赖**：

```bash
# 1. 确保在项目根目录（包含 .venv 的目录）
cd <项目根目录>

# 2. 安装依赖（使用根目录 .venv）
uv pip install -r .claude/skills/search-planner/scripts/requirements.txt
```

### 使用方法

```bash
# 生成 HTML 下载文件
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
    -i topics/人机物共进化传播史/planning/merged-papers.yaml

# 指定输出文件名（可选）
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
    -i topics/人机物共进化传播史/planning/merged-papers.yaml \
    -o topics/人机物共进化传播史/planning/downloads.html
```

### 命令参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `-i, --input` | 输入文件（merged-papers.yaml） | `merged-papers.yaml` |
| `-o, --output` | 输出的 HTML 文件路径 | `downloads.html` |

### HTML 功能特性

#### 1. 界面设计
- 📊 **实时统计**：总论文数、已下载数、下载进度百分比
- 🎨 **现代化 UI**：渐变背景、响应式布局、悬停动画
- 📱 **移动端支持**：自适应不同屏幕尺寸

#### 2. 智能状态跟踪
- ✅ **点击即标记**：点击下载链接后自动标记为"已下载"
- 🟢 **视觉反馈**：已下载的链接变为绿色，显示"✅ 已下载"
- 💾 **持久化存储**：使用浏览器 localStorage，刷新页面状态保留
- 🎯 **整行高亮**：已下载论文所在行背景变为浅绿色

#### 3. 便捷操作
- 🔍 **按等级筛选**：P0/P1/P2/P3/未评估/全部
- 🔄 **重置状态**：一键清除所有下载标记
- ✅ **标记全部**：一键标记所有论文为已下载
- 📥 **导出列表**：导出已下载论文列表（TXT 格式）

### 使用流程

1. **生成 HTML 文件**
   ```bash
   uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
     -i topics/人机物共进化传播史/planning/merged-papers.yaml
   ```

2. **在浏览器中打开 HTML 文件**
   ```bash
   # Linux/macOS
   xdg-open topics/人机物共进化传播史/planning/merged-papers-download.html

   # 或手动双击文件在浏览器中打开
   ```

3. **开始下载论文**
   - 浏览器会显示所有论文的列表
   - 点击"📥 下载"按钮打开论文页面
   - 在论文页面中下载 PDF 文件
   - 返回下载页面，链接已自动标记为"已下载"（绿色）

### 优势对比

| 特性 | 旧方式（Playwright） | 新方式（HTML） |
|------|---------------------|----------------|
| 易用性 | 需要逐个打开标签页 | 一页显示所有论文 |
| 状态跟踪 | 无自动跟踪 | 自动跟踪并变色 |
| 筛选功能 | 无 | 按等级筛选 |
| 批量操作 | 需要分批处理 | 无需分批 |
| 导出功能 | 简单 JSON 记录 | 导出详细列表 |
| 浏览器资源 | 占用大量内存 | 几乎不占用 |
| 移动端支持 | 不支持 | 支持响应式 |
| 离线使用 | 不支持 | 支持 |

---

## 完整工作流程示例

```bash
# 1. 执行检索，自动生成必读书目清单
检索执行 人机物共进化传播史

# 2. 查看必读书目清单
cat topics/人机物共进化传播史/planning/books-reading-list-v1.md

# 3. 合并所有迭代的检索结果
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
    --planning-dir topics/人机物共进化传播史/planning

# 4. （可选）审查并编辑 merged-papers.yaml
vim topics/人机物共进化传播史/planning/merged-papers.yaml

# 5. 生成 HTML 下载文件
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
    -i topics/人机物共进化传播史/planning/merged-papers.yaml

# 6. 在浏览器中打开并下载论文
xdg-open topics/人机物共进化传播史/planning/merged-papers-download.html
```

---

## 注意事项

1. **依赖管理**：所有工具使用项目根目录的 `.venv`（由 uv 管理）
2. **环境变量**：API Key 等敏感信息存储在根目录的 `.env` 文件中
3. **浏览器兼容性**：
   - 推荐使用 Chrome/Edge/Firefox 最新版本
   - 需要启用 JavaScript 和 localStorage
   - 隐私模式下可能无法保存下载状态
4. **CNKI 论文**：
   - 点击下载链接后需要在 CNKI 页面手动下载 PDF
   - 部分论文需要 CNKI 账号登录
   - 下载按钮通常在页面顶部或右侧
5. **Semantic Scholar 论文**：
   - 链接会自动添加 `?format=pdf` 参数
   - 如果有 PDF 直接下载，否则跳转到论文页面
   - 部分论文需要机构订阅

---

## 故障排除

### 问题1：模块未找到
```bash
# 错误信息：ModuleNotFoundError: No module named 'xxx'
# 解决方法：
uv pip install -r .claude/skills/search-planner/scripts/requirements.txt
```

### 问题2：下载状态不保存
- 检查浏览器是否启用 localStorage
- 检查是否在隐私模式/无痕模式下使用
- 尝试使用其他浏览器（Chrome/Edge/Firefox）

### 问题3：CNKI 访问受限
- 检查网络连接
- 考虑使用校园网或 VPN
- 手动在 CNKI 页面登录账号后下载
