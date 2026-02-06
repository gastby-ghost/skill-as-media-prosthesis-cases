#!/usr/bin/env python3
"""
使用 DeepSeek API 从检索策略生成 search_tasks.json

功能：
- 读取 search-strategy-v{N}.md（检索策略文档）
- 使用 DeepSeek API 智能生成检索任务配置
- 确保 CNKI 和 Semantic Scholar 检索式符合规范
- 自动拆分复杂检索，避免过度限定
- 输出标准 search_tasks.json 文件
"""

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Literal, Optional

from dotenv import load_dotenv
from openai import OpenAI, APIError, APITimeoutError, RateLimitError

# 加载环境变量
load_dotenv()

# 默认配置
DEFAULT_MAX_RETRIES = 3
DEFAULT_RETRY_DELAY = 2  # 秒
DEFAULT_TIMEOUT = 60  # 秒


@dataclass
class SearchTask:
    """检索任务"""
    source: Literal["cnki", "semanticscholar"]
    query: str
    max_results: int
    delay: int = 2


def create_system_prompt() -> str:
    """创建系统提示词"""
    prompt = """
你是一个学术检索策略专家，擅长将检索方向转化为具体的检索式。

## 核心原则

### 1. 避免过度限定
- **检索式最多使用 2 个关键词同时出现**
- ✅ 正确：`SU='技术哲学'*'媒介'`（两个关键词）
- ❌ 错误：`SU='技术哲学'*'媒介'*'物质性'`（三个关键词，过于严格）

### 2. 优先使用字段限制
- `SU=` 主题检索（推荐，覆盖面广）⭐
- `KY=` 关键词检索（补充使用）
- `TI=` 篇名检索（精确度高，但覆盖面窄）

### 3. 拆分复杂检索
如果需要多个概念组合，拆分为多个检索任务：
- 不要：`SU='媒介物质性'*('中国'+'本土化'+'语境')`
- 要：
  - Task 1: `SU='媒介物质性'*'中国'`
  - Task 2: `SU='媒介物质性'*'本土化'`
  - Task 3: `SU='媒介物质性'*'语境'`

### 4. CNKI 检索式语法
- `*` = AND（逻辑与，两个词同时出现）
- `+` = OR（逻辑或，任一词出现）
- `'关键词'` = 精确匹配

### 5. Semantic Scholar 检索式语法
- 同样避免过度限定：最多 2 个关键词 AND 组合
- 使用自然语言或布尔逻辑
- `"materiality of media"` = 短语精确匹配
- `AND` = 逻辑与
- `OR` = 逻辑或

示例：
- ✅ 正确：`"materiality of media" AND "digital"`（2个概念）
- ❌ 错误：`"materiality of media" AND ("digital" OR "algorithm" OR "platform")`（3+个概念）

## 输出格式

必须返回有效的 JSON 格式：
```json
{
  "topic": "选题名称",
  "iteration": 1,
  "tasks": [
    {
      "source": "cnki",
      "query": "SU='媒介物质性'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "cnki",
      "query": "SU='技术哲学'*'媒介'",
      "max_results": 20,
      "delay": 2
    },
    {
      "source": "semanticscholar",
      "query": "media materiality",
      "max_results": 30,
      "delay": 2
    }
  ]
}
```

## 检索任务设计建议

### 任务数量
- 总任务数：6-12 个
- CNKI 任务：4-8 个（中文文献为主）
- Semantic Scholar 任务：2-4 个（英文文献补充）

### 结果数量
- CNKI：每个任务 15-25 篇
- Semantic Scholar：每个任务 20-30 篇
- 目标总量：50-80 篇高质量论文

### 延迟设置
- 默认 2 秒（避免触发反爬）
- 如需要更多结果，可增加到 3-5 秒

## 检索策略分析

分析输入的检索策略时，重点关注：
1. **研究领域与学科范围**：确定检索的学科边界
2. **理论视角偏好**：识别核心理论和相关理论
3. **研究方法论**：关注特定的研究方法
4. **时间范围**：经典文献 vs 前沿文献
5. **语言偏好**：中文 vs 英文比例
6. **文献类型**：期刊论文 vs 学术专著
7. **质量标准**：核心期刊、引用次数

基于这些维度，设计覆盖全面的检索任务。
"""
    return prompt


def create_client(api_key: str, base_url: Optional[str] = None) -> OpenAI:
    """
    创建 DeepSeek 客户端

    Args:
        api_key: DeepSeek API Key
        base_url: 自定义 Base URL（可选，默认从环境变量读取）

    Returns:
        OpenAI 客户端实例
    """
    # 支持自定义 BASE_URL（参考 DeepSeek-api.md 最佳实践）
    if base_url is None:
        base_url = os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com')

    return OpenAI(
        api_key=api_key,
        base_url=base_url
    )


def generate_search_tasks(
    client: OpenAI,
    search_strategy: str,
    iteration: int = 1,
    max_retries: int = DEFAULT_MAX_RETRIES,
    retry_delay: int = DEFAULT_RETRY_DELAY,
    timeout: int = DEFAULT_TIMEOUT
) -> Dict:
    """
    使用 DeepSeek API 生成检索任务配置（带重试机制）

    Args:
        client: OpenAI 客户端（连接到 DeepSeek）
        search_strategy: 检索策略文档内容
        iteration: 当前迭代轮次
        max_retries: 最大重试次数
        retry_delay: 重试延迟（秒）
        timeout: 请求超时时间（秒）

    Returns:
        检索任务配置字典

    Raises:
        APIError: API 调用失败
        APITimeoutError: 请求超时
        RateLimitError: 触发速率限制
        json.JSONDecodeError: JSON 解析失败
    """
    prompt = f"""请根据以下检索策略，生成检索任务配置 JSON。

## 检索策略

{search_strategy}

## 要求

1. 生成 6-12 个检索任务（CNKI 4-8 个，Semantic Scholar 2-4 个）
2. 每个检索式最多 2 个关键词组合（避免过度限定）
3. 使用正确的检索式语法（CNKI 用 * 和 +，Semantic Scholar 用 AND 和 OR）
4. 优先使用 SU= 主题检索（CNKI）和自然语言（Semantic Scholar）
5. 如果概念复杂，拆分为多个简单任务
6. 目标总量：50-80 篇高质量论文

请返回完整的 JSON 配置。
"""

    system_prompt = create_system_prompt()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt}
    ]

    # 带重试的 API 调用
    last_exception = None
    for attempt in range(max_retries):
        try:
            print(f"调用 DeepSeek API (尝试 {attempt + 1}/{max_retries})...", end=" ")

            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                response_format={'type': 'json_object'},
                max_tokens=20000,
                temperature=0.3,  # 降低温度以获得更稳定的输出
                timeout=timeout
            )

            print("✓")
            result = json.loads(response.choices[0].message.content)

            # 打印 token 使用情况（如果有）
            if hasattr(response.usage, 'total_tokens'):
                print(f"Token 使用: {response.usage.total_tokens} (输入: {response.usage.prompt_tokens}, 输出: {response.usage.completion_tokens})")

            return result

        except RateLimitError as e:
            last_exception = e
            print(f"✗ 触发速率限制")
            if attempt < max_retries - 1:
                wait_time = retry_delay * (attempt + 1)  # 递增延迟
                print(f"  等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
            else:
                print(f"  达到最大重试次数 ({max_retries})")
                raise

        except APITimeoutError as e:
            last_exception = e
            print(f"✗ 请求超时")
            if attempt < max_retries - 1:
                print(f"  等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                print(f"  达到最大重试次数 ({max_retries})")
                raise

        except APIError as e:
            last_exception = e
            print(f"✗ API 错误: {e}")
            if attempt < max_retries - 1:
                print(f"  等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                print(f"  达到最大重试次数 ({max_retries})")
                raise

        except json.JSONDecodeError as e:
            print(f"✗ JSON 解析失败: {e}")
            print(f"  API 返回内容: {response.choices[0].message.content[:200]}...")
            raise

    # 如果所有重试都失败
    if last_exception:
        raise last_exception
    raise RuntimeError("未知的 API 调用错误")


def validate_search_tasks(config: Dict) -> bool:
    """
    验证检索任务配置的有效性

    Args:
        config: 检索任务配置

    Returns:
        是否有效
    """
    # 检查必需字段
    if 'topic' not in config:
        print("错误: 缺少 'topic' 字段")
        return False

    if 'iteration' not in config:
        print("错误: 缺少 'iteration' 字段")
        return False

    if 'tasks' not in config:
        print("错误: 缺少 'tasks' 字段")
        return False

    if not isinstance(config['tasks'], list):
        print("错误: 'tasks' 必须是列表")
        return False

    if len(config['tasks']) == 0:
        print("错误: 'tasks' 列表为空")
        return False

    # 验证每个任务
    for i, task in enumerate(config['tasks']):
        # 检查必需字段
        if 'source' not in task:
            print(f"错误: 任务 {i+1} 缺少 'source' 字段")
            return False

        if task['source'] not in ['cnki', 'semanticscholar']:
            print(f"错误: 任务 {i+1} 的 'source' 必须是 'cnki' 或 'semanticscholar'")
            return False

        if 'query' not in task:
            print(f"错误: 任务 {i+1} 缺少 'query' 字段")
            return False

        if not task['query']:
            print(f"错误: 任务 {i+1} 的 'query' 为空")
            return False

        if 'max_results' not in task:
            print(f"错误: 任务 {i+1} 缺少 'max_results' 字段")
            return False

        if not isinstance(task['max_results'], int):
            print(f"错误: 任务 {i+1} 的 'max_results' 必须是整数")
            return False

        if task['max_results'] <= 0:
            print(f"错误: 任务 {i+1} 的 'max_results' 必须 > 0")
            return False

        # 检查 delay（可选字段）
        if 'delay' in task:
            if not isinstance(task['delay'], int):
                print(f"错误: 任务 {i+1} 的 'delay' 必须是整数")
                return False

            if task['delay'] < 0:
                print(f"错误: 任务 {i+1} 的 'delay' 必须 >= 0")
                return False

    return True


def print_search_tasks_summary(config: Dict):
    """打印检索任务配置摘要"""
    print(f"\n{'='*60}")
    print(f"检索任务配置生成成功")
    print(f"{'='*60}")
    print(f"选题: {config.get('topic', 'N/A')}")
    print(f"迭代轮次: {config.get('iteration', 'N/A')}")
    print(f"总任务数: {len(config.get('tasks', []))}")

    # 统计各数据源的任务数
    tasks = config.get('tasks', [])
    cnki_count = sum(1 for t in tasks if t['source'] == 'cnki')
    s2_count = sum(1 for t in tasks if t['source'] == 'semanticscholar')

    print(f"  - CNKI 任务: {cnki_count}")
    print(f"  - Semantic Scholar 任务: {s2_count}")

    # 预估总量
    total_results = sum(t.get('max_results', 0) for t in tasks)
    print(f"预估检索结果数: {total_results}")

    print(f"\n检索任务列表:")
    for i, task in enumerate(tasks, 1):
        source = task['source']
        query = task['query']
        max_results = task['max_results']
        delay = task.get('delay', 2)

        if source == 'cnki':
            print(f"  {i}. [CNKI] {query} (max={max_results}, delay={delay}s)")
        else:
            print(f"  {i}. [S2] {query} (max={max_results}, delay={delay}s)")

    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description='使用 DeepSeek API 从检索策略生成 search_tasks.json（带重试机制）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 从检索策略生成检索任务配置
  %(prog)s --strategy planning/search-strategy-v1.md --output planning/temp/iter-1/search_tasks.json

  # 指定迭代轮次
  %(prog)s --strategy planning/search-strategy-v2.md --output planning/temp/iter-2/search_tasks.json --iteration 2

  # 自定义重试次数和延迟
  %(prog)s --strategy planning/search-strategy-v1.md --output planning/temp/iter-1/search_tasks.json --max-retries 5 --retry-delay 3

核心原则:
  • 避免过度限定：每个检索式最多 2 个关键词
  • 优先使用主题检索：CNKI 用 SU=，Semantic Scholar 用自然语言
  • 拆分复杂检索：多个概念拆分为多个任务
  • 目标总量：50-80 篇高质量论文

环境变量:
  • DEEPSEEK_API_KEY: DeepSeek API 密钥（必需）
  • DEEPSEEK_BASE_URL: 自定义 API Base URL（可选，默认: https://api.deepseek.com）
        """
    )
    parser.add_argument('--strategy', '-s', required=True,
                        help='检索策略文档路径 (search-strategy-v{N}.md)')
    parser.add_argument('--output', '-o', required=True,
                        help='输出文件路径 (search_tasks.json)')
    parser.add_argument('--iteration', '-i', type=int, default=1,
                        help='迭代轮次（默认 1）')
    parser.add_argument('--api-key', help='DeepSeek API Key（默认从环境变量读取）')
    parser.add_argument('--base-url', help='DeepSeek API Base URL（默认从环境变量读取或使用 https://api.deepseek.com）')
    parser.add_argument('--max-retries', type=int, default=DEFAULT_MAX_RETRIES,
                        help=f'最大重试次数（默认 {DEFAULT_MAX_RETRIES}）')
    parser.add_argument('--retry-delay', type=int, default=DEFAULT_RETRY_DELAY,
                        help=f'重试延迟秒数（默认 {DEFAULT_RETRY_DELAY}）')
    parser.add_argument('--timeout', type=int, default=DEFAULT_TIMEOUT,
                        help=f'请求超时时间秒数（默认 {DEFAULT_TIMEOUT}）')

    args = parser.parse_args()

    # 检查 API Key
    api_key = args.api_key or os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("错误: 未找到 DEEPSEEK_API_KEY，请设置环境变量或使用 --api-key 参数")
        sys.exit(1)

    # 检查检索策略文件
    strategy_file = Path(args.strategy)
    if not strategy_file.exists():
        print(f"错误: 检索策略文件不存在: {strategy_file}")
        sys.exit(1)

    # 读取检索策略
    print(f"读取检索策略: {strategy_file}")
    with open(strategy_file, 'r', encoding='utf-8') as f:
        search_strategy = f.read()

    # 创建 DeepSeek 客户端（支持自定义 BASE_URL）
    client = create_client(api_key, args.base_url)

    # 生成检索任务配置
    print(f"\n正在使用 DeepSeek API 生成检索任务配置...")
    print(f"迭代轮次: {args.iteration}")
    print(f"API Base URL: {client.base_url}")
    print(f"最大重试次数: {args.max_retries}")
    print(f"重试延迟: {args.retry_delay} 秒")
    print(f"请求超时: {args.timeout} 秒")
    print()

    try:
        config = generate_search_tasks(
            client=client,
            search_strategy=search_strategy,
            iteration=args.iteration,
            max_retries=args.max_retries,
            retry_delay=args.retry_delay,
            timeout=args.timeout
        )
    except (APIError, APITimeoutError, RateLimitError) as e:
        print(f"\n❌ API 调用失败: {e}")
        print(f"提示: 如果持续失败，可以尝试：")
        print(f"  1. 增加重试次数: --max-retries {args.max_retries + 2}")
        print(f"  2. 增加重试延迟: --retry-delay {args.retry_delay + 2}")
        print(f"  3. 检查 API Key 是否正确")
        print(f"  4. 检查网络连接")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"\n❌ JSON 解析失败: {e}")
        print(f"提示: 这可能是 API 返回格式问题，请重试")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 生成失败: {e}")
        sys.exit(1)

    # 验证配置
    if not validate_search_tasks(config):
        print("\n❌ 验证失败，请检查生成的配置")
        sys.exit(1)

    # 打印摘要
    print_search_tasks_summary(config)

    # 确保输出目录存在
    output_file = Path(args.output)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    # 保存配置
    print(f"保存检索任务配置: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    print(f"✓ 检索任务配置已生成")

    # 输出下一步提示
    print(f"\n下一步:")
    print(f"  执行检索: uv run python .claude/skills/search-planner/scripts/batch_search_executor.py \\")
    print(f"    -c {output_file} \\")
    print(f"    -o {output_file.parent}/")


if __name__ == '__main__':
    main()
