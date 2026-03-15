# 环境准备

## 最低要求

在仓库根目录准备以下条件：

1. `.env` 中存在 `DEEPSEEK_API_KEY`
2. 已安装 shared 模块依赖
3. 已安装 Playwright 浏览器

## 安装命令

```bash
uv pip install -r .claude/skills/shared/requirements.txt
uv run playwright install
```

## 可选环境变量

- `OPENALEX_API_KEY`: OpenAlex 配额优化，可选
- `CNKI_API_KEY`: 只有底层实现需要时才会读取；多数检索流程不要求手动设置

## 验证命令

```bash
PYTHONPATH=.claude/skills uv run python -m shared.scripts.foundational_search_pipeline --help
PYTHONPATH=.claude/skills uv run python -m shared.scripts.search_pipeline --help
```

如果这里只是做文档规划而不执行脚本，可以不安装依赖，但不要在说明里假装某个命令已经验证成功。
