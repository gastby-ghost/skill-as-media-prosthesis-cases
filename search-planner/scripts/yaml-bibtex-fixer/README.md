# YAML BibTeX Fixer

专门用于修复 YAML 文件中中文文章的 BibTeX 引用信息。

## 功能

- 读取 YAML 文件
- 自动识别中文文章
- 通过标题搜索 CNKI 获取完整的 BibTeX（year, number, pages, doi）
- 使用作者拼音生成符合学术规范的 citation key
- 自动备份原文件
- 更新 YAML 文件中的 bibtex 字段

## 安装

```bash
pip install -r requirements.txt
playwright install
pip install pypinyin
```

## 使用方法

### 基本用法

```bash
# 修复 YAML 文件中的 BibTeX（无头模式）
python main.py fix-yaml path/to/file.yaml

# 显示浏览器执行过程
python main.py --no-headless fix-yaml path/to/file.yaml

# 预览会修改哪些文章（不实际修改）
python main.py fix-yaml path/to/file.yaml --dry-run
```

### 示例

```bash
# 修复 merged-papers.yaml
python main.py fix-yaml topics/人机物共进化传播史/planning/merged-papers.yaml

# 预览模式
python main.py fix-yaml topics/人机物共进化传播史/planning/merged-papers.yaml --dry-run
```

## 输出示例

修复前：
```yaml
bibtex: "@article{邢诚涵,\n  title = {基于科研语义单元的技术演化因果网络构建研究},\n  author = {邢诚涵 and 谢靖 and 王猛},\n  journal = {情报理论与实践},\n}"
```

修复后：
```yaml
bibtex: "@article{xingchenghan2023,\n  title = {基于科研语义单元的技术演化因果网络构建研究},\n  author = {邢诚涵 and 谢靖 and 王猛},\n  journal = {情报理论与实践},\n  year = {2023},\n  number = {05},\n  pages = {10--18},\n  doi = {10.xxxx/xxxxx},\n}"
```

## 其他命令

工具还保留了原有的 CNKI 搜索功能：

```bash
# 搜索单篇文章
python main.py search "论文标题"

# 批量搜索
python main.py batch queries.txt

# 导出为 BibTeX
python main.py export citations.json -o references.bib
```

## 特性

- **智能识别**：自动识别中文文章
- **完整性检查**：只修复 BibTeX 不完整的文章
- **安全备份**：自动备份原文件为 `.yaml.bak`
- **标准格式**：使用 pypinyin 生成作者拼音 citation key
- **无 URL**：BibTeX 中不包含 url 字段

