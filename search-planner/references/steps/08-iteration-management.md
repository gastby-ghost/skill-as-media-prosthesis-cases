# 迭代文件管理

## 迭代隔离机制

每轮检索使用独立的 `temp/iter-{N}/` 子目录，**无需归档步骤**：

```bash
# 第1轮检索
mkdir -p planning/temp/iter-1
# 输出到 planning/temp/iter-1/

# 第2轮检索
mkdir -p planning/temp/iter-2
# 输出到 planning/temp/iter-2/

# 第3轮检索
mkdir -p planning/temp/iter-3
# 输出到 planning/temp/iter-3/
```

## 优势

- **完全隔离**：每轮结果互不干扰
- **无需清空**：不会误删或遗漏旧文件
- **自然归档**：`temp/` 目录本身就是完整的历史归档
- **简化操作**：检索 agent 只需创建新目录并输出

## 目录结构

```
planning/
├── temp/                          # 所有迭代的检索结果（完全隔离）
│   ├── iter-1/                    # 第1轮检索结果
│   │   ├── cnki_01.yaml
│   │   ├── cnki_02.yaml
│   │   └── s2_01.yaml
│   ├── iter-2/                    # 第2轮检索结果
│   │   ├── cnki_01.yaml
│   │   └── cnki_02.yaml
│   └── iter-3/                    # 第3轮检索结果
│       └── ...
├── search-strategy-v1.md          # 第1轮检索策略
├── search-strategy-v2.md          # 第2轮检索策略
├── search-summary-v1.md           # 第1轮检索总结
├── search-summary-v2.md           # 第2轮检索总结
├── books-reading-list.md          # **单一文件**：必读书目（增量更新）
└── merged-papers.yaml             # **最终合并文件**（所有迭代，去重后）
```

## 设计优势

- **完全隔离**：每轮结果在独立的 `iter-{N}/` 子目录中，互不干扰
- **自然归档**：`temp/` 目录本身就是完整的归档，无需额外的归档步骤
- **无需清空**：不会误删或遗漏旧文件
- **可追溯**：随时查看任何一轮的原始结果
- **简化合并**：merge 脚本直接扫描 `temp/iter-*/` 即可

## 输出路径规范化

**标准格式**：`planning/temp/iter-{N}/search_tasks.json`

**自动规范化规则**（`generate_search_tasks.py` 自动执行）：

| 输入路径 | 迭代轮次 | 规范化后路径 | 说明 |
|---------|---------|-------------|------|
| `planning/temp/iter-3/search_tasks.json` | 3 | `planning/temp/iter-3/search_tasks.json` | ✅ 标准格式，保持不变 |
| `planning/temp/search_tasks_v3.json` | 3 | `planning/temp/iter-3/search_tasks.json` | ⚠️ 自动转换 |
| `planning/temp/search_tasks.json` | 1 | `planning/temp/iter-1/search_tasks.json` | ⚠️ 自动转换 |

**重要提示**：
- 脚本会自动检测并转换不规范的路径格式
- 迭代轮次（`--iteration` 参数）决定 `iter-{N}` 中的 N
- 建议直接使用标准格式，避免自动转换提示

## 迭代文件命名规范

### 检索策略文件
- `search-strategy-v1.md` - 第1轮
- `search-strategy-v2.md` - 第2轮
- 以此类推...

### 必读书目清单（单一文件，增量更新）
- `books-reading-list.md` - **唯一文件**，每次迭代在此文件基础上添加新书目

**增量更新逻辑**：
- 阶段1：首次生成 `books-reading-list.md`（基于研究问题识别）
- 阶段4（每次迭代）：读取现有 `books-reading-list.md`，在其末尾追加新发现的书籍
- 文件末尾保留"更新历史"记录每次迭代的追加内容

### 检索总结
- `search-summary-v1.md` - 第1轮
- `search-summary-v2.md` - 第2轮
- 以此类推...

### 最终文件（单一文件，增量更新）
- `merged-papers.yaml` - **唯一文件**，所有迭代合并后的论文列表

**增量更新逻辑**：
- 阶段6：执行 `merge_search_results.py`，扫描所有迭代并合并
- **路径规范化**：自动转换为 `merged-papers.yaml`（移除 -iter1、-all 等后缀）
- **增量更新**：如果已存在 `merged-papers.yaml`，读取并合并新迭代
- **去重规则**：基于论文标题，保留最高等级（P0 > P1 > P2 > P3）
- **输出统计**：新增论文数、更新论文数、总论文数
