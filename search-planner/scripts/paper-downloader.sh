#!/bin/bash
# 论文下载助手快捷脚本

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"

cd "$PROJECT_ROOT" || exit 1

# 使用 uv 运行脚本
uv run python "$SCRIPT_DIR/paper_downloader.py" "$@"
