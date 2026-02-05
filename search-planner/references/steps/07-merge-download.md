# 阶段6-7: 合并与下载

## 路径说明

**所有路径都是基于选题目录的相对路径**：
- **选题目录格式**: `topics/<选题名称>/`
- **完整路径示例**: `topics/人机物共进化传播史/`
- **Planning 目录**: `topics/<选题名称>/planning/`

## 工作流程

```
┌─────────────────────────────────────────────┐
│ 步骤1：合并所有迭代的检索结果                  │
│ ├─ 扫描 planning/temp/iter-*/ 中所有迭代      │
│ ├─ 提取所有 P0/P1 论文（含 grade 和 reason）  │
│ ├─ 去重（基于论文标题）                      │
│ └─ 输出 planning/merged-papers.yaml          │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 步骤2：用户审查与确认（⚠️ 必须执行）           │
│ ├─ 查看统计信息                              │
│ ├─ 可选：手动修改 planning/merged-papers.yaml │
│ └─ 确认后继续                                │
└────────────────┬────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────┐
│ 步骤3：批量下载（需用户确认）                  │
│ ├─ 使用 planning/merged-papers.yaml          │
│ ├─ 每批打开 5 个浏览器标签                    │
│ └─ 用户手动下载                               │
└─────────────────────────────────────────────┘
```

## 步骤1：合并所有迭代的检索结果

```bash
# ⚠️ 从项目根目录执行（符合项目 Python 环境规范）
uv run python .claude/skills/search-planner/scripts/merge_search_results.py \
    --planning-dir topics/<选题名称>/planning
```

### 脚本功能

- 扫描 `temp/iter-*/` 中所有迭代的检索结果
- 提取所有 P0/P1 论文（含 grade 和 reason）
- **去重**：基于论文标题，如果同一篇论文在多个迭代中出现，只保留一次
- **输出合并后的 YAML 文件**：
  - `merged-papers.yaml`：所有迭代的 P0/P1 论文（已去重）
- **自动输出统计信息**

### 去重规则

**核心原则**：同一篇论文在多个迭代中出现，只保留一次

**说明**：
- 由于每轮迭代已自动删除 P2/P3 论文
- merged-papers.yaml 只包含 P0/P1 论文
- 去重基于论文标题，确保每篇论文只出现一次

**示例**：
- 迭代1：评为 P1
- 迭代2：评为 P0
- 最终保留：P0（迭代2）

**记录信息**：
- 论文首次出现的迭代轮次
- 论文的最终等级
- 论文的评估理由

## 步骤2：用户审查与确认（⚠️ 必须执行）

**合并完成后，必须等待用户审查并确认**

### 1. 脚本自动输出统计信息

```
总论文数: 60
等级分布: P0: 5, P1: 55
各迭代分布: iter-1: 12篇, iter-2: 10篇, ...
```

### 2. 用户可以手动修改 `merged-papers.yaml`

```bash
# 使用编辑器打开文件
vim planning/merged-papers.yaml
# 或使用其他编辑器
code planning/merged-papers.yaml
```

**可执行的操作**：
- 删除不需要的论文
- 调整论文等级（将 P1 改为 P0）
- 添加备注或标签
- 重新排序论文

### 3. 用户确认后才能继续下载

## 步骤3：基于合并文件批量下载（需用户确认）


### 下载命令

```bash
# 从项目根目录执行
cd /home/shan/Humans_Mechines_Evolution

# 方法1：交互式下载（推荐，会打开浏览器窗口）
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
  -i topics/<选题名称>/planning/merged-papers.yaml \
  -d topics/<选题名称>/material \
  --batch-size 5

# 方法2：自动确认，跳过提示直接开始
uv run python .claude/skills/search-planner/scripts/paper_downloader.py \
  -i topics/<选题名称>/planning/merged-papers.yaml \
  -d topics/<选题名称>/material \
  --batch-size 5 \
  -y
```

### 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `-i, --input` | 筛选后的论文 YAML 文件路径（必需） | - |
| `-d, --download-dir` | 下载文件保存目录 | `./downloads` |
| `--batch-size` | 每批打开的标签页数量 | `5` |
| `-y, --yes` | 跳过确认，直接开始下载 | 否 |
| `--headless` | 使用无头模式（不显示浏览器窗口） | 否 |
| `-b, --browser` | 浏览器类型（chromium/firefox/webkit） | `chromium` |

### 下载流程

1. **加载论文列表**：脚本显示待下载论文清单（标题、期刊、等级）
2. **分批打开浏览器**：每批打开 5 个标签页（避免内存爆炸）
3. **手动下载**：
   - 在浏览器中找到 PDF 下载按钮
   - 点击下载，处理验证码/登录
   - 文件自动保存到指定目录
4. **继续下一批**：下载完成后，在终端输入 `next` 继续下一批
5. **可选操作**：
   - 输入 `skip` 跳过当前批
   - 输入 `done` 提前结束下载
   - 按 `Ctrl+C` 结束当前批次

### 示例输出

```
╭──────────────────────────────── 论文下载助手 ╢───────────────────────────────╮
│ 共 85 篇论文，分 17 批，每批 5 个标签页                                      │
│                                                                              │
│ 工作流程:                                                                    │
│ 1. 每批打开 5 个浏览器标签页                                                 │
│ 2. 手动点击下载链接，处理反爬验证                                            │
│ 3. 下载完成后输入 'next' 继续下一批                                          │
│ 4. 输入 'skip' 跳过当前批，'done' 提前结束                                   │
╰──────────────────────────────────────────────────────────────────────────────╯

正在打开第 1/17 批论文 (5 篇)...
✓ 已打开: History, context and path: some key issues in cont...
✓ 已打开: Rethinking media history in modern China: the case...
✓ 已打开: Toward Dematerialization: Light, Medium, Environme...
✓ 已打开: Portables, luggables, and transportables: Historic...
✓ 已打开: Becoming Spectral: Toward a Media History of Ghost...

请在浏览器中手动下载 5 篇论文
下载目录: topics/人机物共进化传播史/material
[yellow]完成后输入 'next' 继续，'skip' 跳过，'done' 结束>[/yellow]
```

### 注意事项

- **CNKI 论文**：需要先登录 CNKI 账号（环境变量中的 `CNKI_USERNAME`/`CNKI_PASSWORD`）
- **英文期刊**：部分需要机构订阅或通过 Sci-Hub 下载
- **下载速度**：取决于网络速度和论文来源
- **浏览器窗口**：如果使用 `--headless` 模式，将无法手动操作下载

## 最终汇总报告

完成所有维度检索后，生成最终汇总报告：

**文件**：`planning/search-summary-v{N}.md`

```markdown
# 检索结果汇总 v1

## 执行摘要
- **检索轮次**：9 轮（理论 3 轮、方法 2 轮、实证 4 轮）
- **原始论文**：321 篇
- **高质量论文**：101 篇（P0: 32 篇, P1: 69 篇）

## 各维度结果

### 1. 理论维度（✅ 已完成）
- 目标: 50 篇
- 实际: 52 篇（P0: 18 篇, P1: 34 篇）
- 迭代轮次: 3 轮

**核心论文列表（P0）**：
1. Gitelman, L. (2006). Always Already New.
2. McLuhan, M. (1964). Understanding Media.
...

### 2. 方法维度（✅ 已完成）
...

### 3. 实证维度（⚠️ 未达预期）
...

## 下一步行动
1. 下载 P0 级论文（32 篇）
2. 选择性下载 P1 级论文（69 篇）
3. 导入素材库：`导入文献 topics/<选题名称>/planning/reading-list-v1.md`
4. 启动文献对话：`文献对话 <选题名称>`
```
