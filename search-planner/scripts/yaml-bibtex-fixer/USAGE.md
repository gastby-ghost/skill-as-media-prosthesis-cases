# YAML BibTeX Fixer - 使用说明

## 工具位置

```
.claude/skills/search-planner/scripts/yaml-bibtex-fixer/
```

## 功能

专门用于修复 YAML 文件中中文文章的 BibTeX 引用信息。

## 主要特性

1. **智能识别**：自动识别中文文章
2. **完整性检查**：只修复 BibTeX 不完整的文章（缺少 year、pages 等字段）
3. **安全备份**：自动备份原文件为 `.yaml.bak`
4. **标准格式**：
   - Citation key 使用作者拼音 + 年份（如：`xingchenghan2023`）
   - 包含完整字段：title, author, journal, year, number, pages, doi
   - 不包含 url 字段

## 安装依赖

```bash
cd .claude/skills/search-planner/scripts/yaml-bibtex-fixer
uv pip install -r requirements.txt
```

## 使用方法

### 1. Dry-run 模式（预览）

先查看会修改哪些文章，不实际修改文件：

```bash
uv run python main.py fix-yaml \
  topics/人机物共进化传播史/planning/merged-papers.yaml \
  --dry-run
```

### 2. 实际修复

去掉 `--dry-run` 参数，实际修复文件：

```bash
uv run python main.py fix-yaml \
  topics/人机物共进化传播史/planning/merged-papers.yaml
```

### 3. 显示浏览器（调试用）

```bash
uv run python main.py --no-headless fix-yaml \
  topics/人机物共进化传播史/planning/merged-papers.yaml
```

## 测试结果

从 `merged-papers.yaml` 中识别出：
- 总文章数：186 篇
- 中文文章：83 篇
- BibTeX 不完整：83 篇（全部需要修复）

## 工作原理

1. 读取 YAML 文件
2. 遍历每篇文章，检查是否为中文文章（标题或作者包含中文字符）
3. 检查 BibTeX 是否完整（包含 year、pages 等关键字段）
4. 对于不完整的中文文章，通过标题搜索 CNKI
5. 提取完整的 GB/T 7714 引用
6. 转换为 BibTeX 格式（使用 pypinyin 生成 citation key）
7. 更新 YAML 文件

## 注意事项

- 需要网络连接访问 CNKI
- 会遇到验证码，可能需要手动干预
- 建议先使用 `--dry-run` 预览
- 修复过程可能较慢（每篇文章约 5-10 秒）
- 会自动备份原文件
