#!/usr/bin/env python3
"""
使用 DeepSeek API 从奠基性资源清单生成 search_tasks.json（v0 版检索）

与一般论文检索的区别：
- 不使用 T-O-M-T 分析法
- 不限制关键词数量（一般论文限制最多2个）
- 使用核心概念/关键词组合
- 不限制作者、年份

使用方式：
    uv run python generate_foundational_tasks.py --topic-dir topics/选题名称

输入：
    - topics/<选题>/planning/foundational-resources.md（奠基性资源清单）

输出：
    - topics/<选题>/planning/temp/foundational/search_tasks.json（检索任务配置）
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Dict, Optional

from dotenv import load_dotenv
from openai import OpenAI, APIError, APITimeoutError, RateLimitError

# 加载环境变量
load_dotenv()

# 默认配置
DEFAULT_MAX_RETRIES = 3
DEFAULT_RETRY_DELAY = 2
DEFAULT_TIMEOUT = 60


def create_system_prompt() -> str:
    """创建系统提示词（奠基性论文检索专用）"""
    prompt = """
# Role: 奠基性文献检索专家

你是一位精通学术文献检索的专家，专门负责生成奠基性论文的检索任务配置。

## 核心任务

根据用户提供的"奠基性资源清单"，生成精准的检索任务配置。

## 与一般论文检索的区别

| 维度 | 奠基性论文检索（本任务） | 一般论文检索 |
|------|-------------------------|-------------|
| 分析方法 | 核心概念/关键词组合 | T-O-M-T 分析法 |
| 关键词数量 | **不限制** | 最多2个 |
| 作者限制 | **不限制** | 可使用 |
| 年份限制 | **不限制** | 可使用 |
| 目标 | 找到奠基性论文（DeepSeek 会验证） | 广泛检索 |

## 检索策略

### 核心原则

1. **放宽限制**：不限制作者名和年份（这些信息可能不准确）
2. **核心概念优先**：使用论文提出的核心概念/理论作为检索词
3. **多关键词组合**：可以使用多个相关术语来提高查准率
4. **中英文对应**：每个奠基性论文生成中英文两个检索任务

### 检索式格式

**CNKI**：
- 使用 `(TI=概念 OR KY=概念)` 格式覆盖标题和关键词
- 多个概念用 `AND` 连接
- 示例：`(TI=叙事话语 OR KY=叙事话语) AND (TI=热奈特 OR KY=叙事学)`

**Semantic Scholar**：
- 使用双引号锁定短语
- 多个概念用 `AND` 连接
- 示例：`"narrative discourse" AND (Genette OR narratology)`

## 任务数量

- 每个奠基性论文候选生成 2 个任务（CNKI + S2）
- 总任务数 = 论文候选数 × 2
- 每个任务 `max_results` 设为 20-30

## 输出格式

必须返回有效的 JSON 格式：

```json
{
  "topic": "研究主题",
  "mode": "foundational",
  "analysis": {
    "foundational_papers": [
      {
        "title": "论文标题",
        "core_concepts": ["核心概念1", "核心概念2"],
        "search_terms_cn": ["中文检索词1", "中文检索词2"],
        "search_terms_en": ["English term 1", "English term 2"]
      }
    ]
  },
  "tasks": [
    {
      "id": 1,
      "source": "cnki",
      "query": "(TI=核心概念1 OR KY=核心概念1) AND (TI=核心概念2 OR KY=核心概念2)",
      "description": "检索论文：xxx",
      "max_results": 25,
      "delay": 2
    },
    {
      "id": 2,
      "source": "semanticscholar",
      "query": "\"core concept 1\" AND \"core concept 2\"",
      "description": "English search for: xxx",
      "max_results": 25,
      "delay": 2
    }
  ]
}
```

## 注意事项

1. **不要过度限制**：避免使用 `AU=`（作者）或 `year:`（年份）限制
2. **概念要准确**：使用学术界通用的术语
3. **中英文对应**：确保中英文检索词语义一致
4. **覆盖核心论文**：确保每个奠基性论文候选都有对应的检索任务

"""
    return prompt


def create_client(api_key: str, base_url: Optional[str] = None) -> OpenAI:
    """创建 DeepSeek 客户端"""
    if base_url is None:
        base_url = os.environ.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com')

    return OpenAI(
        api_key=api_key,
        base_url=base_url
    )


def generate_foundational_tasks(
    client: OpenAI,
    foundational_resources: str,
    max_retries: int = DEFAULT_MAX_RETRIES,
    retry_delay: int = DEFAULT_RETRY_DELAY,
    timeout: int = DEFAULT_TIMEOUT
) -> Dict:
    """
    使用 DeepSeek API 生成奠基性论文检索任务配置

    Args:
        client: OpenAI 客户端
        foundational_resources: 奠基性资源清单内容
        max_retries: 最大重试次数
        retry_delay: 重试延迟
        timeout: 请求超时时间

    Returns:
        检索任务配置字典
    """
    prompt = f"""请根据以下"奠基性资源清单"，生成奠基性论文的检索任务配置。

## 奠基性资源清单

{foundational_resources}

## 要求

1. 为每个"奠基性论文候选"生成 CNKI 和 Semantic Scholar 两个检索任务
2. 使用核心概念/关键词组合，不限制关键词数量
3. 不使用作者名或年份限制
4. 确保中英文检索词对应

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
                max_tokens=8192,
                temperature=0.3,  # 较低温度，保证稳定性
                timeout=timeout
            )

            print("✓")
            result = json.loads(response.choices[0].message.content)

            # 标记为奠基性检索模式
            result['mode'] = 'foundational'
            result['iteration'] = 0  # 奠基性检索为 v0 版

            if hasattr(response.usage, 'total_tokens'):
                print(f"Token 使用: {response.usage.total_tokens}")

            return result

        except RateLimitError as e:
            last_exception = e
            print(f"✗ 触发速率限制")
            if attempt < max_retries - 1:
                wait_time = retry_delay * (attempt + 1)
                print(f"  等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
            else:
                raise

        except APITimeoutError as e:
            last_exception = e
            print(f"✗ 请求超时")
            if attempt < max_retries - 1:
                print(f"  等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                raise

        except APIError as e:
            last_exception = e
            print(f"✗ API 错误: {e}")
            if attempt < max_retries - 1:
                print(f"  等待 {retry_delay} 秒后重试...")
                time.sleep(retry_delay)
            else:
                raise

        except json.JSONDecodeError as e:
            print(f"✗ JSON 解析失败: {e}")
            print(f"  API 返回内容: {response.choices[0].message.content[:200]}...")
            raise

    if last_exception:
        raise last_exception
    raise RuntimeError("未知的 API 调用错误")


def validate_tasks(config: Dict) -> bool:
    """验证检索任务配置"""
    if 'tasks' not in config:
        print("错误: 缺少 'tasks' 字段")
        return False

    if not isinstance(config['tasks'], list):
        print("错误: 'tasks' 必须是列表")
        return False

    if len(config['tasks']) == 0:
        print("错误: 'tasks' 列表为空")
        return False

    for i, task in enumerate(config['tasks']):
        if 'source' not in task:
            print(f"错误: 任务 {i+1} 缺少 'source' 字段")
            return False

        if task['source'] not in ['cnki', 'semanticscholar']:
            print(f"错误: 任务 {i+1} 的 'source' 必须是 'cnki' 或 'semanticscholar'")
            return False

        if 'query' not in task or not task['query']:
            print(f"错误: 任务 {i+1} 缺少或空的 'query' 字段")
            return False

        if 'max_results' not in task:
            print(f"错误: 任务 {i+1} 缺少 'max_results' 字段")
            return False

    return True


def print_tasks_summary(config: Dict):
    """打印检索任务配置摘要"""
    print(f"\n{'='*60}")
    print(f"奠基性论文检索任务配置生成成功")
    print(f"{'='*60}")
    print(f"选题: {config.get('topic', 'N/A')}")
    print(f"模式: {config.get('mode', 'N/A')}")
    print(f"总任务数: {len(config.get('tasks', []))}")

    tasks = config.get('tasks', [])
    cnki_count = sum(1 for t in tasks if t['source'] == 'cnki')
    s2_count = sum(1 for t in tasks if t['source'] == 'semanticscholar')

    print(f"  - CNKI 任务: {cnki_count}")
    print(f"  - Semantic Scholar 任务: {s2_count}")

    print(f"\n检索任务列表:")
    for i, task in enumerate(tasks, 1):
        source = task['source']
        query = task['query']
        max_results = task.get('max_results', 20)
        desc = task.get('description', '')

        source_label = '[CNKI]' if source == 'cnki' else '[S2]  '
        print(f"  {i}. {source_label} {query}")
        if desc:
            print(f"      描述: {desc}")

    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description='生成奠基性论文检索任务配置（v0 版检索）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s --topic-dir topics/普鲁斯特的记忆时刻

  %(prog)s --topic-dir topics/选题名称 --max-retries 5

与一般论文检索的区别:
  • 不使用 T-O-M-T 分析法
  • 不限制关键词数量（一般论文限制最多2个）
  • 不限制作者和年份
  • 使用核心概念/关键词组合

环境变量:
  • DEEPSEEK_API_KEY: DeepSeek API 密钥（必需）
  • DEEPSEEK_BASE_URL: 自定义 API Base URL（可选）
        """
    )

    parser.add_argument(
        '--topic-dir',
        required=True,
        help='选题目录路径（如 topics/普鲁斯特的记忆时刻）'
    )
    parser.add_argument(
        '--api-key',
        help='DeepSeek API Key（默认从环境变量读取）'
    )
    parser.add_argument(
        '--base-url',
        help='DeepSeek API Base URL（可选）'
    )
    parser.add_argument(
        '--max-retries',
        type=int,
        default=DEFAULT_MAX_RETRIES,
        help=f'最大重试次数（默认 {DEFAULT_MAX_RETRIES}）'
    )
    parser.add_argument(
        '--retry-delay',
        type=int,
        default=DEFAULT_RETRY_DELAY,
        help=f'重试延迟秒数（默认 {DEFAULT_RETRY_DELAY}）'
    )
    parser.add_argument(
        '--timeout',
        type=int,
        default=DEFAULT_TIMEOUT,
        help=f'请求超时时间秒数（默认 {DEFAULT_TIMEOUT}）'
    )

    args = parser.parse_args()

    # 解析路径
    topic_dir = Path(args.topic_dir).resolve()
    resources_file = topic_dir / "planning" / "foundational-resources.md"
    output_dir = topic_dir / "planning" / "temp" / "foundational"
    output_file = output_dir / "search_tasks.json"

    # 检查 API Key
    api_key = args.api_key or os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("错误: 未找到 DEEPSEEK_API_KEY")
        sys.exit(1)

    # 检查奠基性资源清单
    if not resources_file.exists():
        print(f"错误: 奠基性资源清单不存在: {resources_file}")
        print("请先执行阶段0生成 foundational-resources.md")
        sys.exit(1)

    # 读取奠基性资源清单
    print(f"读取奠基性资源清单: {resources_file}")
    with open(resources_file, 'r', encoding='utf-8') as f:
        foundational_resources = f.read()

    # 创建客户端
    client = create_client(api_key, args.base_url)

    # 生成检索任务
    print(f"\n正在使用 DeepSeek API 生成奠基性论文检索任务...")
    print(f"API Base URL: {client.base_url}")
    print()

    try:
        config = generate_foundational_tasks(
            client=client,
            foundational_resources=foundational_resources,
            max_retries=args.max_retries,
            retry_delay=args.retry_delay,
            timeout=args.timeout
        )
    except (APIError, APITimeoutError, RateLimitError) as e:
        print(f"\n❌ API 调用失败: {e}")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"\n❌ JSON 解析失败: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 生成失败: {e}")
        sys.exit(1)

    # 验证配置
    if not validate_tasks(config):
        print("\n❌ 验证失败")
        sys.exit(1)

    # 打印摘要
    print_tasks_summary(config)

    # 确保输出目录存在
    output_dir.mkdir(parents=True, exist_ok=True)

    # 保存配置
    print(f"保存检索任务配置: {output_file}")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

    print(f"✓ 检索任务配置已生成")

    # 输出下一步提示
    print(f"\n下一步:")
    print(f"  执行 v0 版检索流程:")
    print(f"  uv run python .claude/skills/search-planner/scripts/run_foundational_search.py \\")
    print(f"      --topic-dir {topic_dir} --skip-search")


if __name__ == '__main__':
    main()
