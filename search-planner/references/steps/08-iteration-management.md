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
├── books-reading-list-v1.md       # 第1轮必读书目（中间版本）
├── books-reading-list-v2.md       # 第2轮必读书目（中间版本）
└── merged-papers.yaml             # **最终合并文件**（所有迭代，去重后）
```

## 设计优势

- **完全隔离**：每轮结果在独立的 `iter-{N}/` 子目录中，互不干扰
- **自然归档**：`temp/` 目录本身就是完整的归档，无需额外的归档步骤
- **无需清空**：不会误删或遗漏旧文件
- **可追溯**：随时查看任何一轮的原始结果
- **简化合并**：merge 脚本直接扫描 `temp/iter-*/` 即可

## 迭代文件命名规范

### 检索策略文件
- `search-strategy-v1.md` - 第1轮
- `search-strategy-v2.md` - 第2轮
- 以此类推...

### 必读书目清单
- `books-reading-list-v1.md` - 第1轮
- `books-reading-list-v2.md` - 第2轮
- 以此类推...

### 检索总结
- `search-summary-v1.md` - 第1轮
- `search-summary-v2.md` - 第2轮
- 以此类推...

### 最终文件
- `merged-papers.yaml` - 所有迭代合并后的最终文件（无版本号）
- `books-reading-list.md` - 最终必读书目清单（无版本号）
