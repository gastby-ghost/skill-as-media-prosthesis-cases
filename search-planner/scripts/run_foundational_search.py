#!/usr/bin/env python3
"""
奠基性论文检索整合脚本 - 一键执行阶段1（v0 版检索）

整合四个步骤为一个连续流程：
- 生成: 自动生成检索任务配置（DeepSeek API）
- 检索: 执行检索（CNKI + S2）
- 分析: 智能分析（DeepSeek API，P1 以上保留）
- 总结: 生成 v0 版总结

使用方式：
    uv run python run_foundational_search.py --topic-dir topics/选题名称

前置条件：
    - 已生成 planning/foundational-resources.md（阶段0输出）

输入：
    - topics/<选题>/planning/foundational-resources.md（奠基性资源清单）

输出：
    - topics/<选题>/planning/foundational-summary.md（v0 版总结）
    - topics/<选题>/planning/temp/foundational/search_tasks.json（检索任务配置，中间文件）
    - topics/<选题>/planning/temp/foundational/*.yaml（检索结果，中间文件）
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
        description='奠基性论文检索整合脚本 - 一键执行阶段1（v0 版检索）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 执行完整的 v0 版检索流程
  uv run python run_foundational_search.py \\
      --topic-dir topics/普鲁斯特的记忆时刻

  # 已有检索结果，只执行分析+总结
  uv run python run_foundational_search.py \\
      --topic-dir topics/普鲁斯特的记忆时刻 \\
      --skip-search

  # 只执行论文分析
  uv run python run_foundational_search.py \\
      --topic-dir topics/普鲁斯特的记忆时刻 \\
      --skip-search --skip-summary
        """
    )

    parser.add_argument(
        '--topic-dir',
        required=True,
        help='选题目录路径（如 topics/普鲁斯特的记忆时刻）'
    )
    parser.add_argument(
        '--concurrency',
        type=int,
        default=20,
        help='DeepSeek API 并发数（默认 20）'
    )
    parser.add_argument(
        '--skip-generate',
        action='store_true',
        help='跳过检索任务生成（已有 search_tasks.json）'
    )
    parser.add_argument(
        '--skip-search',
        action='store_true',
        help='跳过检索，直接从分析开始'
    )
    parser.add_argument(
        '--skip-analysis',
        action='store_true',
        help='跳过智能分析'
    )
    parser.add_argument(
        '--skip-summary',
        action='store_true',
        help='跳过 v0 版总结生成'
    )

    args = parser.parse_args()

    # 解析路径（使用绝对路径）
    topic_dir = Path(args.topic_dir).resolve()
    planning_dir = topic_dir / "planning"
    temp_dir = planning_dir / "temp" / "foundational"
    config_file = temp_dir / "search_tasks.json"
    resources_file = planning_dir / "foundational-resources.md"
    summary_file = planning_dir / "foundational-summary.md"  # 输出到 planning 目录

    scripts_dir = Path(__file__).parent.resolve()
    project_root = scripts_dir.parent.parent.parent  # .claude/skills/search-planner/scripts -> project root

    # 验证必要文件
    if not resources_file.exists():
        print(f"❌ 奠基性资源清单不存在: {resources_file}")
        print("   请先执行阶段0生成 foundational-resources.md")
        return 1

    # 检查是否需要生成检索任务
    if not args.skip_generate and not args.skip_search:
        # 需要生成检索任务
        pass
    elif not config_file.exists() and not args.skip_search:
        print(f"❌ 检索任务配置文件不存在: {config_file}")
        print("   请移除 --skip-generate 参数或手动生成 search_tasks.json")
        return 1

    # 确保目录存在
    temp_dir.mkdir(parents=True, exist_ok=True)

    # 记录总耗时
    total_start = datetime.now()
    success = True

    # ========== 阶段0: 生成检索任务 ==========
    if not args.skip_generate and not args.skip_search:
        cmd = f"cd {project_root} && uv run python {scripts_dir / 'generate_foundational_tasks.py'} --topic-dir {topic_dir}"
        if not run_command(cmd, "阶段0: 生成检索任务配置（DeepSeek API）"):
            print("\n❌ 检索任务生成失败，无法继续")
            return 1
    else:
        print("\n⏭️  跳过阶段0（生成检索任务）")

    # ========== 阶段1a: 执行检索 ==========
    if not args.skip_search:
        cmd = f"cd {project_root} && uv run python {scripts_dir / 'batch_search_executor.py'} -c {config_file} -o {temp_dir}"
        if not run_command(cmd, "阶段1a: 执行奠基性论文检索（CNKI + S2）"):
            print("\n⚠️  检索阶段部分失败，但继续执行后续阶段...")
    else:
        print("\n⏭️  跳过阶段1a（执行检索）")

    # ========== 阶段1b: 智能分析 ==========
    if not args.skip_analysis:
        cmd = f"cd {project_root} && uv run python {scripts_dir / 'paper_analysis_deepseek.py'} --temp-dir {temp_dir} --project-dir {topic_dir} --concurrency {args.concurrency}"
        if not run_command(cmd, "阶段1b: 智能分析（DeepSeek API，P1 以上保留）"):
            print("\n❌ 智能分析失败，无法继续生成总结")
            success = False
    else:
        print("\n⏭️  跳过阶段1b（智能分析）")

    # ========== 阶段1c: 统计论文（不输出文件） ==========
    if success:
        # 查找所有 yaml 文件并统计
        yaml_files = list(temp_dir.glob("*.yaml"))
        yaml_files = [f for f in yaml_files if f.name not in ["foundational-papers.yaml", "search_tasks.yaml"]]
        if yaml_files:
            # 统计论文数量（不输出文件）
            import yaml

            all_papers = []
            for yaml_file in yaml_files:
                try:
                    with open(yaml_file, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                    if not data:
                        continue

                    # 统一格式提取论文
                    if 'search_expressions' in data:
                        for expr in data['search_expressions']:
                            if 'articles' in expr:
                                all_papers.extend(expr['articles'])
                    elif 'articles' in data:
                        all_papers.extend(data['articles'])
                    elif 'papers' in data:
                        all_papers.extend(data['papers'])
                except Exception as e:
                    print(f"⚠️  读取 {yaml_file} 失败: {e}")

            # 去重（基于标题）
            seen_titles = set()
            unique_papers = []
            for paper in all_papers:
                title = paper.get('title', '')
                if title and title not in seen_titles:
                    seen_titles.add(title)
                    unique_papers.append(paper)

            # 只保留 P0/P1
            kept_papers = [p for p in unique_papers if p.get('grade') in ['P0', 'P1']]
            p0_count = sum(1 for p in kept_papers if p.get('grade') == 'P0')
            p1_count = sum(1 for p in kept_papers if p.get('grade') == 'P1')

            print(f"\n✅ 阶段1c: 统计奠基性论文完成")
            print(f"   合并了 {len(kept_papers)} 篇论文（P0: {p0_count}, P1: {p1_count}）")
        else:
            print("\n⚠️  没有找到检索结果文件，跳过统计")

    # ========== 阶段1d: 生成 v0 版总结 ==========
    if not args.skip_summary and success:
        if not resources_file.exists():
            print(f"\n⚠️  奠基性资源清单不存在: {resources_file}")
            print("   跳过总结生成")
        else:
            cmd = f"cd {project_root} && uv run python {scripts_dir / 'generate_foundational_summary.py'} --temp-dir {temp_dir} --resources-md {resources_file} --output {summary_file} --topic-dir {topic_dir}"
            if not run_command(cmd, "阶段1d: 生成 v0 版总结"):
                success = False
    elif args.skip_summary:
        print("\n⏭️  跳过阶段1d（生成 v0 版总结）")

    # ========== 输出总结 ==========
    total_elapsed = (datetime.now() - total_start).total_seconds()

    print(f"\n{'='*60}")
    print("📊 奠基性论文检索总结（v0 版）")
    print(f"{'='*60}")
    print(f"选题目录: {topic_dir}")
    print(f"总耗时: {total_elapsed/60:.1f} 分钟")

    if success:
        print("\n✅ 所有阶段执行成功！")
        print(f"\n📁 输出文件:")
        if not args.skip_summary and summary_file.exists():
            print(f"   - v0 版总结: {summary_file}")
        print(f"   - 检索结果: {temp_dir}/")
        return 0
    else:
        print("\n⚠️  部分阶段执行失败，请检查上方日志")
        return 1


if __name__ == '__main__':
    sys.exit(main())
