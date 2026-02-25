#!/usr/bin/env python3
"""
检索流程整合脚本 - 一键执行阶段2-4

整合三个阶段为一个连续流程：
- 阶段2: 执行检索（CNKI + S2）
- 阶段3: 智能分析（DeepSeek API，自动删除P2/P3）
- 阶段4: 生成检索总结

使用方式：
    uv run python run_search_pipeline.py --topic-dir topics/选题名称 --iteration 1

输入：
    - topics/<选题>/planning/temp/iter-{N}/search_tasks.json（检索任务配置）
    - topics/<选题>/planning/search-strategy-v{N}.md（检索策略）
    - topics/<选题>/exploration/*（研究背景）

输出：
    - topics/<选题>/planning/temp/iter-{N}/*.yaml（检索结果，仅P0/P1，含grade/reason）
    - topics/<选题>/planning/search-summary-v{N}.md（检索总结）
"""

import argparse
import subprocess
import sys
from pathlib import Path
from datetime import datetime


def run_command(cmd: str, description: str) -> bool:
    """
    执行命令并实时输出

    Args:
        cmd: 要执行的命令
        description: 阶段描述

    Returns:
        是否成功
    """
    print(f"\n{'='*60}")
    print(f"🚀 {description}")
    print(f"{'='*60}")
    print(f"执行命令: {cmd}\n")

    start_time = datetime.now()

    try:
        result = subprocess.run(
            cmd,
            shell=True,
            check=False,
            text=True
        )

        elapsed = (datetime.now() - start_time).total_seconds()

        if result.returncode == 0:
            print(f"\n✅ {description} 完成（耗时: {elapsed:.1f}秒）")
            return True
        else:
            print(f"\n❌ {description} 失败（退出码: {result.returncode}）")
            return False

    except Exception as e:
        print(f"\n❌ {description} 异常: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='检索流程整合脚本 - 一键执行阶段2-4',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 执行完整的检索流程（阶段2-4）
  uv run python run_search_pipeline.py \\
      --topic-dir topics/社交媒体信息传播演化耦合机制 \\
      --iteration 1

  # 只执行阶段2-3（跳过总结生成）
  uv run python run_search_pipeline.py \\
      --topic-dir topics/社交媒体信息传播演化耦合机制 \\
      --iteration 1 \\
      --skip-summary

  # 只执行阶段3-4（已有检索结果，跳过检索）
  uv run python run_search_pipeline.py \\
      --topic-dir topics/社交媒体信息传播演化耦合机制 \\
      --iteration 1 \\
      --skip-search

  # 只执行阶段3（只分析）
  uv run python run_search_pipeline.py \\
      --topic-dir topics/社交媒体信息传播演化耦合机制 \\
      --iteration 1 \\
      --skip-search --skip-summary
        """
    )

    parser.add_argument(
        '--topic-dir',
        required=True,
        help='选题目录路径（如 topics/社交媒体信息传播演化耦合机制）'
    )
    parser.add_argument(
        '--iteration',
        type=int,
        required=True,
        help='迭代轮次（如 1, 2, 3）'
    )
    parser.add_argument(
        '--concurrency',
        type=int,
        default=20,
        help='DeepSeek API 并发数（默认 20）'
    )
    parser.add_argument(
        '--skip-search',
        action='store_true',
        help='跳过阶段2（检索），直接从阶段3开始'
    )
    parser.add_argument(
        '--skip-analysis',
        action='store_true',
        help='跳过阶段3（智能分析）'
    )
    parser.add_argument(
        '--skip-summary',
        action='store_true',
        help='跳过阶段4（生成总结）'
    )

    args = parser.parse_args()

    # 解析路径（使用绝对路径）
    topic_dir = Path(args.topic_dir).resolve()
    iteration = args.iteration
    temp_dir = topic_dir / "planning" / "temp" / f"iter-{iteration}"
    config_file = temp_dir / "search_tasks.json"
    strategy_file = topic_dir / "planning" / f"search-strategy-v{iteration}.md"
    summary_file = topic_dir / "planning" / f"search-summary-v{iteration}.md"

    scripts_dir = Path(__file__).parent.resolve()
    project_root = scripts_dir.parent.parent.parent  # .claude/skills/search-planner/scripts -> project root

    # 验证必要文件
    if not args.skip_search and not config_file.exists():
        print(f"❌ 检索任务配置文件不存在: {config_file}")
        print("   请先运行阶段1生成检索策略")
        return 1

    # 记录总耗时
    total_start = datetime.now()
    success = True

    # ========== 阶段2: 执行检索 ==========
    if not args.skip_search:
        cmd = f"cd {project_root} && uv run python {scripts_dir / 'batch_search_executor.py'} -c {config_file} -o {temp_dir}"
        if not run_command(cmd, "阶段2: 执行检索（CNKI + S2）"):
            print("\n⚠️  检索阶段部分失败，但继续执行后续阶段...")
    else:
        print("\n⏭️  跳过阶段2（执行检索）")

    # ========== 阶段3: 智能分析 ==========
    if not args.skip_analysis:
        cmd = f"cd {project_root} && uv run python {scripts_dir / 'paper_analysis_deepseek.py'} --temp-dir {temp_dir} --project-dir {topic_dir} --concurrency {args.concurrency}"
        if not run_command(cmd, "阶段3: 智能分析（DeepSeek API）"):
            print("\n❌ 智能分析失败，无法继续生成总结")
            success = False
    else:
        print("\n⏭️  跳过阶段3（智能分析）")

    # ========== 阶段4: 生成检索总结 ==========
    if not args.skip_summary and success:
        # 检查策略文件是否存在
        if not strategy_file.exists():
            print(f"\n⚠️  检索策略文件不存在: {strategy_file}")
            print("   跳过总结生成")
        else:
            cmd = f"cd {project_root} && uv run python {scripts_dir / 'generate_search_summary.py'} --temp-dir {temp_dir} --topic-dir {topic_dir} --strategy-md {strategy_file} --output {summary_file}"
            if not run_command(cmd, "阶段4: 生成检索总结"):
                success = False
    elif args.skip_summary:
        print("\n⏭️  跳过阶段4（生成总结）")

    # ========== 输出总结 ==========
    total_elapsed = (datetime.now() - total_start).total_seconds()

    print(f"\n{'='*60}")
    print("📊 执行总结")
    print(f"{'='*60}")
    print(f"选题目录: {topic_dir}")
    print(f"迭代轮次: {iteration}")
    print(f"总耗时: {total_elapsed/60:.1f} 分钟")

    if success:
        print("\n✅ 所有阶段执行成功！")
        print(f"\n📁 输出文件:")
        print(f"   - 检索结果: {temp_dir}/*.yaml")
        if not args.skip_summary:
            print(f"   - 检索总结: {summary_file}")
        return 0
    else:
        print("\n⚠️  部分阶段执行失败，请检查上方日志")
        return 1


if __name__ == '__main__':
    sys.exit(main())
