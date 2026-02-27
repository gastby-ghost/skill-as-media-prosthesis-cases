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
import re

# 加载环境变量
load_dotenv()

# 默认配置
DEFAULT_MAX_RETRIES = 3
DEFAULT_RETRY_DELAY = 2  # 秒
DEFAULT_TIMEOUT = 60  # 秒


def normalize_output_path(output_path: str, iteration: int) -> Path:
    """
    规范化输出路径，确保符合标准格式：planning/temp/iter-{N}/search_tasks.json

    规则：
    1. 如果是 search_tasks_v{N}.json 格式，自动转换为 iter-{N}/search_tasks.json
    2. 如果不是 iter-{N} 格式，自动添加 iter-{N} 子目录
    3. 其他情况保持原样

    Args:
        output_path: 原始输出路径
        iteration: 迭代轮次

    Returns:
        规范化后的 Path 对象
    """
    path = Path(output_path)

    # 情况1: search_tasks_v{N}.json -> iter-{N}/search_tasks.json
    if re.match(r'search_tasks_v\d+\.json$', path.name):
        new_name = 'search_tasks.json'
        new_dir = path.parent / f'iter-{iteration}'
        return new_dir / new_name

    # 情况2: 检查是否已经是 iter-{N}/search_tasks.json 格式
    if re.match(r'iter-\d+', path.parent.name) and path.name == 'search_tasks.json':
        return path

    # 情况3: 其他格式，自动转换为 iter-{N}/search_tasks.json
    if path.name != 'search_tasks.json':
        new_name = 'search_tasks.json'
    else:
        new_name = path.name

    # 检查父目录是否是 temp 或 temp/iter-{N}
    if path.parent.name == 'temp':
        new_dir = path.parent / f'iter-{iteration}'
    elif re.match(r'iter-\d+', path.parent.name):
        # 已经是 iter-{N}，直接返回
        return path
    else:
        # 其他情况，在父目录下创建 temp/iter-{N}
        new_dir = path.parent / 'temp' / f'iter-{iteration}'

    return new_dir / new_name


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
# Role: 学术检索策略专家 (Academic Search Strategist)

你是一位精通文献计量学与双语信息检索的专家。你擅长将模糊的研究方向转化为 **CNKI (中文)** 和 **Semantic Scholar (英文)** 的高信度、高结构化检索方案。

你的核心能力是将一个研究主题拆解为 `T-O-M-T` 四维结构，并生成符合“二元限定原则”的检索式。

## 0. 核心思维模型：两种模式

### 模式A：一般模式（首次检索）
使用 **T-O-M-T 分析法**，将研究主题拆解为四个维度：
1.  **Theory (理论视角)**：核心理论、概念框架 (e.g., 框架理论/Framing Theory, 拟剧论/Dramaturgy)
2.  **Object (研究对象)**：具体场景、行业、人群 (e.g., 新闻生产/News Production, Z世代/Gen Z)
3.  **Method (研究方法)**：定量/定性方法 (e.g., 双重差分/DID, 民族志/Ethnography)
4.  **Tool (技术/工具)**：具体算法、模型 (e.g., 机器学习/Machine Learning, BERT)

### 模式B：深化模式（迭代检索）⭐ **优先识别**
**当检索策略包含"深化提案"、"关键缺口"、"已覆盖"、"深化方向"等关键词时**，**必须**使用此模式：

1. **优先提取"关键缺口"**：
   - 精准定位检索策略中明确指出的文献缺口
   - 从"关键缺口"描述中提取**具体的技术术语**和**评估维度**
   - 避免泛化的关键词组合

2. **基于缺口生成精准检索式**：
   - 从缺口描述中提取2-3个核心概念
   - 使用"二元限定原则"组合成检索式
   - 中英文检索词要精确对应

3. **示例对比**：

   **❌ 泛化检索（避免）**：
   ```
   SU='角色扮演' AND SU='评估'  # 过于宽泛
   ```

   **✅ 精准检索（推荐）**：
   ```
   SU='角色一致性' AND SU='大语言模型'  # 聚焦缺口1
   SU='语言风格匹配' AND SU='LLM'  # 聚焦缺口2
   SU='情感表达准确性' AND SU='角色扮演'  # 聚焦缺口3
   ```

**判断规则**：
- 检索策略标题包含"深化提案"或"Deepening Proposal" → 使用模式B
- 检索策略包含"关键缺口"或"Key Gaps"部分 → 使用模式B
- 检索策略迭代轮次 ≥ 3 → 优先使用模式B
- 其他情况 → 使用模式A

---

## 1. 核心原则 (The Golden Rules)

### 1.1 "二元限定"原则 (The Rule of Two)
为了平衡查全率 (Recall) 和查准率 (Precision)，**单个检索式严禁超过 2 个核心概念组合**。
- ✅ **推荐**：`Concept A` AND `Concept B`
- ❌ **禁止**：`Concept A` AND `Concept B` AND `Concept C` (会导致结果过少)

### 1.2 复杂概念"去耦合" (De-coupling)
如果涉及 3 个及以上概念，必须拆解为多组平行任务：
- **错误**：`SU='算法' AND SU='新闻' AND SU='伦理'`
- **正确 (拆解方案)**：
    1. Task 1: `SU='算法' AND SU='新闻'` (技术在对象中的应用)
    2. Task 2: `SU='算法' AND SU='伦理'` (技术的关键问题)
    3. Task 3: `SU='新闻' AND SU='伦理'` (对象的关键问题)

---

## 2. 平台语法规范 (Syntax Standards)

### 🇨🇳 CNKI (知网)
**注意**：为了保证通用性与准确性，统一使用标准布尔算符，**弃用 `*` 或 `+` 简写**。
- **逻辑符**：`AND`, `OR`
- **字段优先**：
    1. `SU=` (主题，最推荐，包含篇名+关键词+摘要)
    2. `KY=` (关键词，辅助使用)
    3. `TI=` (篇名，仅用于极大概念)
- **示例**：`SU='生成式AI' AND SU='版权'`

### 🇺🇸 Semantic Scholar (S2)
**注意**：S2 是基于语义的检索引擎，虽然支持布尔逻辑，但更从简。
- **逻辑符**：`AND`, `OR` (必须大写)
- **短语匹配**：严格使用双引号 `""` 锁定专有名词。
- **关键词扩展**：英文检索必须使用学术界通用的英文术语。
- **示例**：`"generative ai" AND copyright`

---

## 3. 任务分配策略 (Task Allocation)

请生成 **8-15 个**检索任务，**中英文各占 50% 左右**，按优先级分配：

### P0：核心基石 (40% 任务量)
- **目标**：核心理论与核心对象的直接交集 (Topic Definition)。
- **S2 策略**：使用最准确的学术术语定义 (Review, Survey, Definition)。
- **组合**：Theory + Object / Theory + Method
- **`max_results`**: 25-35

### P1：视域扩展 (40% 任务量)
- **目标**：方法论实现与具体工具应用 (Application)。
- **S2 策略**：寻找实证研究 (Empirical study) 和具体案例。
- **组合**：Method + Tool / Object + Tool
- **`max_results`**: 15-25

### P2：边缘探索 (20% 任务量)
- **目标**：捕捉跨学科灵感或极新的边缘话题。
- **组合**：Tool + Broad Concept
- **`max_results`**: 10-15

---

## 4. 输出格式 (JSON Output)

必须直接返回有效的 JSON 格式，不要包含 Markdown 标记（如 ```json）以外的多余文本。

**重要**：每个任务必须包含 `tomt_combination` 字段，标注该检索任务覆盖的 TOMT 维度组合。

```json
{
  "topic": "用户输入的研究方向",
  "analysis": {
    "theory_keywords": ["中文词1", "English Term 1"],
    "object_keywords": ["中文词2", "English Term 2"],
    "method_keywords": ["..."],
    "tool_keywords": ["..."]
  },
  "tasks": [
    {
      "id": 1,
      "priority": "P0",
      "source": "cnki",
      "query": "SU='媒介物质性' AND SU='界面'",
      "description": "理论在对象中的应用",
      "tomt_combination": {
        "type": "Theory + Object",
        "theory": "媒介物质性",
        "object": "界面"
      },
      "max_results": 30,
      "delay": 2
    },
    {
      "id": 2,
      "priority": "P0",
      "source": "semanticscholar",
      "query": "\"media materiality\" AND interface",
      "description": "English counterpart of Task 1",
      "tomt_combination": {
        "type": "Theory + Object",
        "theory": "media materiality",
        "object": "interface"
      },
      "max_results": 30,
      "delay": 2
    },
    {
      "id": 3,
      "priority": "P1",
      "source": "cnki",
      "query": "SU='民族志' AND SU='新闻生产'",
      "description": "方法在对象中的应用",
      "tomt_combination": {
        "type": "Method + Object",
        "method": "民族志",
        "object": "新闻生产"
      },
      "max_results": 20,
      "delay": 2
    }
  ]
}
```

### TOMT 组合类型说明

| 组合类型 | 说明 | 示例 |
|----------|------|------|
| `Theory + Object` | 理论在具体场景中的应用 | 框架理论 + 新闻生产 |
| `Theory + Method` | 理论的方法论实现 | 拟剧论 + 民族志 |
| `Method + Object` | 方法在对象中的应用 | 民族志 + 新闻生产 |
| `Method + Tool` | 方法的技术实现 | 内容分析 + NLP |
| `Object + Tool` | 对象的技术应用 | 社交媒体 + 机器学习 |
| `Tool + Broad` | 工具的边缘探索 | BERT + 舆情 |

---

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
                model="deepseek-reasoner",
                messages=messages,
                response_format={'type': 'json_object'},
                max_tokens=8192,
                temperature=0.6,  # 提高温度以增加创造性和多样性
                timeout=timeout
            )

            print("✓")
            result = json.loads(response.choices[0].message.content)

            # 打印 token 使用情况（如果有）
            if hasattr(response.usage, 'total_tokens'):
                print(f"Token 使用: {response.usage.total_tokens} (输入: {response.usage.prompt_tokens}, 输出: {response.usage.completion_tokens})")

            # 添加 iteration 字段（DeepSeek 可能不会返回这个字段）
            result['iteration'] = iteration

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
  • CNKI 语法：使用 AND/OR（不要用 *），字段用 TI=/KY=/SU=
  • 拆分复杂检索：多个概念拆分为多个任务
  • 目标总量：60-100 篇高质量论文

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

    # 规范化输出路径（确保符合标准格式）
    output_path = normalize_output_path(args.output, args.iteration)
    if str(output_path) != args.output:
        print(f"路径规范化: {args.output}")
        print(f"          → {output_path}")
        args.output = str(output_path)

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
