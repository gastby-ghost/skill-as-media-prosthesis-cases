#!/usr/bin/env python3
"""
批量检索执行器
从 JSON 配置文件读取检索任务，执行检索策略：
- CNKI 和 Semantic Scholar 可以并行执行（不同服务）
- 同一服务内部必须串行执行（避免反爬/API限流）
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import time
import shlex
from concurrent.futures import ThreadPoolExecutor, as_completed


class SearchTaskExecutor:
    """检索任务执行器"""

    def __init__(self, config_path: str, output_dir: str, uv_env: Optional[str] = None):
        """
        初始化执行器

        :param config_path: JSON 配置文件路径
        :param output_dir: 输出目录路径
        :param uv_env: uv 虚拟环境路径（如 ../../.venv）
        """
        self.config_path = Path(config_path)
        self.output_dir = Path(output_dir)
        self.uv_env = uv_env or Path(__file__).parent.parent.parent.parent / ".venv"

        # 确保输出目录存在
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # 加载配置
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """加载 JSON 配置（支持新旧两种格式）"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"配置文件不存在: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)

        # 检测配置格式并统一转换
        if 'search_tasks' in config:
            # 新格式：奠基性检索配置
            # 格式：{ metadata: { topic, ... }, search_tasks: [{ id, direction, cnki_query, s2_query }] }
            config = self._convert_foundational_config(config)
        else:
            # 旧格式：验证必需字段
            required_keys = ['topic', 'iteration', 'tasks']
            for key in required_keys:
                if key not in config:
                    raise ValueError(f"配置文件缺少必需字段: {key}")

        return config

    def _convert_foundational_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """将奠基性检索配置转换为标准格式"""
        metadata = config.get('metadata', {})
        search_tasks = config.get('search_tasks', [])

        topic = metadata.get('topic', '未知选题')

        # 将每个 search_task 拆分为 CNKI 和 S2 两个任务
        tasks = []
        for task in search_tasks:
            task_id = task.get('id', f'task_{len(tasks)}')
            direction = task.get('direction', '')

            # CNKI 任务
            if task.get('cnki_query'):
                tasks.append({
                    'source': 'cnki',
                    'query': task['cnki_query'],
                    'max_results': 20,
                    'direction': direction,
                    'original_id': task_id
                })

            # Semantic Scholar 任务
            if task.get('s2_query'):
                tasks.append({
                    'source': 'semanticscholar',
                    'query': task['s2_query'],
                    'max_results': 30,
                    'direction': direction,
                    'original_id': task_id
                })

        return {
            'topic': topic,
            'iteration': 0,  # 奠基性检索为 v0 版
            'tasks': tasks
        }

    def _build_command(self, task: Dict[str, Any], task_index: int) -> str:
        """
        构建检索命令（返回字符串，用于串行执行）

        :param task: 任务配置
        :param task_index: 任务索引
        :return: 完整的命令字符串
        """
        source = task.get('source', 'cnki')

        # 构建输出文件名（绝对路径）
        output_file = self.output_dir.resolve() / f"{source}_{task_index + 1:02d}.yaml"

        if source == 'cnki':
            # CNKI 高级检索命令
            query = task['query']
            max_results = task.get('max_results', 20)

            # 切换到 CNKI 工具目录并执行
            # 使用 shlex.quote() 正确转义包含特殊字符（单引号、空格）的查询表达式
            cnki_tool_dir = (Path(__file__).parent / 'cnki-search-tool').resolve()
            cmd = f"cd {cnki_tool_dir} && uv run main.py adv {shlex.quote(query)} -o {shlex.quote(str(output_file))} --articles {max_results}"
            return cmd

        elif source == 'semanticscholar':
            # Semantic Scholar 检索命令
            query = task['query']
            max_results = task.get('max_results', 30)

            # 切换到 S2 工具目录并执行
            # 使用 shlex.quote() 正确转义包含特殊字符的查询表达式
            s2_tool_dir = (Path(__file__).parent / 'paper-search-tool').resolve()
            cmd = f"cd {s2_tool_dir} && uv run search_papers.py -s {shlex.quote(query)} -o {shlex.quote(str(output_file))} --max-results {max_results}"
            return cmd

        else:
            raise ValueError(f"不支持的数据源: {source}")

    def _execute_task(self, task: Dict[str, Any], task_index: int) -> Dict[str, Any]:
        """
        执行单个检索任务

        :param task: 任务配置
        :param task_index: 任务索引
        :return: 执行结果
        """
        source = task.get('source', 'cnki')
        query = task['query']

        print(f"\n{'='*60}")
        print(f"任务 {task_index + 1}/{len(self.config['tasks'])}")
        print(f"{'='*60}")
        print(f"数据源: {source}")
        print(f"检索式: {query}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")

        start_time = time.time()

        try:
            # 构建命令（返回字符串）
            cmd = self._build_command(task, task_index)

            print(f"执行命令: {cmd}\n")

            # ⚠️ 重要：使用 subprocess.run 确保串行执行
            # subprocess.run 是阻塞调用，会等待命令完成后才返回
            # 这保证了严格的串行执行：上一个任务完成后才执行下一个

            # 执行命令
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=600  # 10分钟超时
            )

            execution_time = time.time() - start_time

            # 检查执行结果
            if result.returncode == 0:
                print(f"✓ 检索成功完成")
                print(f"  执行时间: {execution_time:.2f}秒")

                # 解析输出文件获取结果数量
                output_file = self.output_dir / f"{source}_{task_index + 1:02d}.yaml"
                article_count = self._count_articles(output_file)

                print(f"  检索结果: {article_count}篇")

                return {
                    'source': source,
                    'query': query,
                    'status': 'success',
                    'execution_time': execution_time,
                    'article_count': article_count,
                    'output_file': str(output_file),
                    'stdout': result.stdout,
                    'stderr': result.stderr
                }
            else:
                print(f"✗ 检索失败")
                print(f"  错误信息: {result.stderr}")

                return {
                    'source': source,
                    'query': query,
                    'status': 'failed',
                    'execution_time': execution_time,
                    'error': result.stderr,
                    'stdout': result.stdout,
                    'stderr': result.stderr
                }

        except subprocess.TimeoutExpired:
            execution_time = time.time() - start_time
            print(f"✗ 检索超时（超过10分钟）")

            return {
                'source': source,
                'query': query,
                'status': 'timeout',
                'execution_time': execution_time,
                'error': 'Execution timeout (600s)'
            }
        except Exception as e:
            execution_time = time.time() - start_time
            print(f"✗ 执行异常: {e}")

            return {
                'source': source,
                'query': query,
                'status': 'error',
                'execution_time': execution_time,
                'error': str(e)
            }

    def _count_articles(self, yaml_file: Path) -> int:
        """
        统计 YAML 文件中的文章数量（统一格式）

        直接使用 search_expressions[0].total
        """
        if not yaml_file.exists():
            return 0

        try:
            import yaml

            with open(yaml_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            # 统一格式：search_expressions[0].total
            if 'search_expressions' in data:
                expr = data['search_expressions'][0]
                return expr.get('total', 0)

            # 备选：metadata.total_articles
            elif 'metadata' in data and 'total_articles' in data['metadata']:
                return data['metadata']['total_articles']

            else:
                return 0

        except Exception as e:
            print(f"  警告: 无法统计文章数量: {e}")
            return 0

    def _execute_source_tasks(self, tasks: List[Dict[str, Any]], source: str) -> List[Dict[str, Any]]:
        """
        串行执行同一数据源的所有任务
        ⚠️ 重要：同一服务内部必须串行，避免反爬/API限流

        :param tasks: 该数据源的任务列表
        :param source: 数据源名称
        :return: 执行结果列表
        """
        print(f"\n{'='*60}")
        print(f"开始执行 {source} 检索（串行执行，共 {len(tasks)} 个任务）")
        print(f"{'='*60}\n")

        results = []

        # ⚠️ 串行执行该数据源的所有任务
        for i, task in enumerate(tasks):
            task_index = self._get_task_index(task)
            result = self._execute_task(task, task_index)
            results.append(result)

            # 任务之间添加延迟
            # delay 只控制同一数据源内部的间隔，不影响其他数据源（它们在并行线程中）
            if i < len(tasks) - 1:
                delay = task.get('delay', 2)
                print(f"\n⏳ 等待 {delay}秒 后继续下一个 {source} 任务...")
                print(f"   (避免触发 {source} 反爬/API限流)")
                time.sleep(delay)

        return results

    def _get_task_index(self, task: Dict[str, Any]) -> int:
        """获取任务在全局任务列表中的索引"""
        for i, t in enumerate(self.config['tasks']):
            if t == task:
                return i
        return -1

    def _get_task_index_by_result(self, result: Dict[str, Any]) -> int:
        """根据执行结果获取任务在全局列表中的索引"""
        query = result.get('query')
        source = result.get('source')
        for i, task in enumerate(self.config['tasks']):
            if task.get('query') == query and task.get('source') == source:
                return i
        return 999  # 未知任务排在最后

    def execute_all(self) -> Dict[str, Any]:
        """
        混合并行执行策略：
        1. ✅ CNKI 和 Semantic Scholar 可以并行（不同服务）
        2. ⚠️ 同一服务内部必须串行（避免反爬/API限流）

        执行流程：
        - CNKI 任务1 → 任务2 → 任务3 → ... （串行）
        - Semantic Scholar 任务1 → 任务2 → 任务3 → ... （串行）
        - 上述两个流程同时进行（并行）

        :return: 执行摘要
        """
        print(f"\n{'='*60}")
        print(f"批量检索执行器（混合并行策略）")
        print(f"{'='*60}")
        print(f"选题: {self.config['topic']}")
        print(f"迭代: {self.config['iteration']}")
        print(f"任务数量: {len(self.config['tasks'])}")
        print(f"输出目录: {self.output_dir}")
        print(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # 分析任务分布
        cnki_tasks = [t for t in self.config['tasks'] if t.get('source') == 'cnki']
        s2_tasks = [t for t in self.config['tasks'] if t.get('source') == 'semanticscholar']

        print(f"\n任务分布:")
        print(f"  - CNKI 检索: {len(cnki_tasks)} 个（内部串行，避免反爬）")
        print(f"  - Semantic Scholar 检索: {len(s2_tasks)} 个（内部串行，避免 API 限流）")
        print(f"  - 两个数据源: 并行执行（不同服务）")
        print(f"{'='*60}\n")

        start_time = time.time()
        all_results = []

        # 按数据源分组任务
        tasks_by_source = {
            'cnki': cnki_tasks,
            'semanticscholar': s2_tasks
        }

        # 使用线程池并行执行不同数据源
        # 但每个数据源内部仍然是串行执行
        with ThreadPoolExecutor(max_workers=2) as executor:
            # 提交各个数据源的任务
            future_to_source = {}
            for source, tasks in tasks_by_source.items():
                if tasks:  # 如果该数据源有任务
                    print(f"📤 提交 {source} 检索任务到并行执行队列...")
                    future = executor.submit(self._execute_source_tasks, tasks, source)
                    future_to_source[future] = source

            # 收集结果
            for future in as_completed(future_to_source):
                source = future_to_source[future]
                try:
                    results = future.result()
                    all_results.extend(results)
                    print(f"\n✅ {source} 检索全部完成，共 {len(results)} 个任务")
                except Exception as e:
                    print(f"\n❌ {source} 检索执行出错: {e}")

        # 按原始顺序排序结果
        all_results.sort(key=lambda r: self._get_task_index_by_result(r))

        total_time = time.time() - start_time

        # 生成执行摘要
        summary = self._generate_summary(all_results, total_time)

        # 保存执行摘要
        self._save_summary(summary)

        return summary

    def _generate_summary(self, results: List[Dict[str, Any]], total_time: float) -> Dict[str, Any]:
        """生成执行摘要"""
        success_count = sum(1 for r in results if r['status'] == 'success')
        failed_count = sum(1 for r in results if r['status'] in ['failed', 'timeout', 'error'])
        total_articles = sum(r.get('article_count', 0) for r in results)

        # 按数据源统计
        cnki_results = [r for r in results if r['source'] == 'cnki']
        s2_results = [r for r in results if r['source'] == 'semanticscholar']

        cnki_count = sum(r.get('article_count', 0) for r in cnki_results)
        s2_count = sum(r.get('article_count', 0) for r in s2_results)

        summary = {
            'topic': self.config['topic'],
            'iteration': self.config['iteration'],
            'execution_time': {
                'start': datetime.now().isoformat(),
                'total_seconds': total_time,
                'formatted': f"{total_time / 60:.2f}分钟"
            },
            'tasks': {
                'total': len(results),
                'success': success_count,
                'failed': failed_count
            },
            'articles': {
                'total': total_articles,
                'cnki': cnki_count,
                'semanticscholar': s2_count
            },
            'results': results
        }

        return summary

    def _save_summary(self, summary: Dict[str, Any]):
        """保存执行摘要到 JSON 文件"""
        summary_file = self.output_dir / 'execution_summary.json'

        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        print(f"\n{'='*60}")
        print(f"执行摘要")
        print(f"{'='*60}")
        print(f"总任务数: {summary['tasks']['total']}")
        print(f"成功: {summary['tasks']['success']}")
        print(f"失败: {summary['tasks']['failed']}")
        print(f"总文章数: {summary['articles']['total']}")
        print(f"  - CNKI: {summary['articles']['cnki']}篇")
        print(f"  - Semantic Scholar: {summary['articles']['semanticscholar']}篇")
        print(f"总执行时间: {summary['execution_time']['formatted']}")
        print(f"摘要已保存到: {summary_file}")
        print(f"{'='*60}\n")


def create_sample_config(output_path: str):
    """创建示例配置文件"""
    sample_config = {
        "topic": "示例选题名称",
        "iteration": 1,
        "tasks": [
            {
                "source": "cnki",
                "query": "TI='媒介物质性'",
                "max_results": 20,
                "delay": 2
            },
            {
                "source": "cnki",
                "query": "SU='媒介环境学'+'技术哲学'",
                "max_results": 20,
                "delay": 2
            },
            {
                "source": "semanticscholar",
                "query": "media materiality",
                "max_results": 30,
                "delay": 2
            },
            {
                "source": "semanticscholar",
                "query": "media archaeology",
                "max_results": 30,
                "delay": 2
            }
        ]
    }

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(sample_config, f, ensure_ascii=False, indent=2)

    print(f"已创建示例配置文件: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="批量检索执行器 - CNKI 和 Semantic Scholar 并行执行，内部串行避免反爬/限流",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 使用配置文件执行检索
  python batch_search_executor.py -c search_tasks.json -o topics/选题/planning/temp/iter-1

  # 创建示例配置文件
  python batch_search_executor.py --create-sample search_tasks.json

执行策略:
  ✅ CNKI 和 Semantic Scholar 并行执行（提高效率）
  ⚠️ CNKI 内部串行执行（避免反爬）
  ⚠️ Semantic Scholar 内部串行执行（避免 API 限流）

配置文件格式 (JSON):
  {
    "topic": "选题名称",
    "iteration": 1,
    "tasks": [
      {
        "source": "cnki",
        "query": "TI='媒介物质性'",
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
        """
    )

    parser.add_argument(
        '-c', '--config',
        required=False,
        help='JSON 配置文件路径'
    )

    parser.add_argument(
        '-o', '--output-dir',
        required=False,
        help='输出目录路径'
    )

    parser.add_argument(
        '--create-sample',
        metavar='PATH',
        help='创建示例配置文件'
    )

    args = parser.parse_args()

    # 创建示例配置文件
    if args.create_sample:
        create_sample_config(args.create_sample)
        return 0

    # 验证必需参数
    if not args.config or not args.output_dir:
        parser.error("必须指定 -c/--config 和 -o/--output-dir 参数")

    # 执行检索
    try:
        executor = SearchTaskExecutor(
            config_path=args.config,
            output_dir=args.output_dir
        )
        summary = executor.execute_all()

        # 返回退出码
        if summary['tasks']['failed'] > 0:
            return 1
        return 0

    except Exception as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
