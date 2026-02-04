# 环境准备（首次使用必需）

## 安装步骤

```bash
# 1. 确保在项目根目录（包含 .venv 的目录）
cd <项目根目录>

# 2. 配置 DeepSeek API Key
echo "DEEPSEEK_API_KEY=your_api_key_here" >> .env

# 3. 安装 CNKI 工具依赖（使用根目录 .venv）
uv pip install -r .claude/skills/search-planner/scripts/cnki-search-tool/requirements.txt

# 4. 安装 Playwright 浏览器
uv run playwright install

# 5. 安装 Semantic Scholar 工具依赖
uv pip install -r .claude/skills/search-planner/scripts/paper-search-tool/requirements.txt

# 6. 安装 DeepSeek 分析工具依赖
uv pip install -r .claude/skills/search-planner/scripts/requirements.txt
```

## 获取 DeepSeek API Key

- 访问 https://platform.deepseek.com/
- 注册并创建 API Key
- 将 API Key 添加到 `.env` 文件

## 验证安装

```bash
# 验证 DeepSeek API Key 是否配置
grep DEEPSEEK_API_KEY .env

# 验证 CNKI 工具
uv run python .claude/skills/search-planner/scripts/cnki-search-tool/main.py --help

# 验证 Semantic Scholar 工具
uv run python .claude/skills/search-planner/scripts/paper-search-tool/search_papers.py --help
```
