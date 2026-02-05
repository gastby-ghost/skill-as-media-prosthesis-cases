#!/usr/bin/env python3
"""
合并所有迭代的检索结果

功能：
- 扫描 temp/iter-*/ 中所有迭代的检索结果
- 提取所有论文（含 grade 和 reason）
- 去重（基于论文标题）
- 如果同一篇论文出现在多个迭代中，保留最高等级（P0 > P1 > P2 > P3）
- 输出合并后的 YAML 文件
"""

import argparse
import yaml
import re
from pathlib import Path
from typing import Dict, List


def normalize_title(title: str) -> str:
    """标准化论文标题用于去重"""
    if not title:
        return ""
    # 转小写
    title = title.lower()
    # 移除多余空格
    title = re.sub(r'\s+', ' ', title)
    # 移除标点符号（保留中文、英文、数字）
    title = re.sub(r'[^\w\s\u4e00-\u9fff]', '', title)
    return title.strip()


def load_all_iterations(temp_dir: Path) -> Dict[str, dict]:
    """
    加载所有迭代的论文（统一格式）

    Args:
        temp_dir: temp 目录路径（包含 iter-1/, iter-2/, ... 子目录）

    Returns:
        {标题: {iteration: N, grade: P1, reason: "...", ...}}
    """
    all_papers = {}

    if not temp_dir.exists():
        print(f"警告: temp 目录不存在: {temp_dir}")
        return all_papers

    # 扫描所有迭代目录
    iter_dirs = sorted(temp_dir.glob("iter-*"))

    if not iter_dirs:
        print(f"警告: 在 {temp_dir} 中未找到迭代目录 (iter-*)")
        return all_papers

    print(f"找到 {len(iter_dirs)} 个迭代目录")

    for iter_dir in iter_dirs:
        # 提取迭代轮次
        dir_name = iter_dir.name
        try:
            iter_num = int(dir_name.split("-")[-1])
        except (ValueError, IndexError):
            print(f"警告: 无法从目录名提取迭代轮次: {dir_name}")
            continue

        print(f"  - 处理迭代 {iter_num}: {dir_name}")

        # 读取该迭代目录下的所有 YAML 文件
        yaml_files = list(iter_dir.glob("*.yaml"))
        if not yaml_files:
            print(f"    警告: {iter_dir} 中没有 YAML 文件")
            continue

        print(f"    找到 {len(yaml_files)} 个 YAML 文件")

        for yaml_file in yaml_files:
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)

                # 提取论文（统一格式）
                papers = []
                if 'search_expressions' in data:
                    for expr in data['search_expressions']:
                        if 'articles' in expr:
                            papers.extend(expr['articles'])
                elif 'articles' in data:
                    papers.extend(data['articles'])
                elif isinstance(data, list):
                    papers.extend(data)

                # 记录论文
                for paper in papers:
                    title = paper.get('title', '').strip()
                    if not title:
                        continue

                    # 如果同一篇论文出现在多个迭代中，保留最高等级
                    if title not in all_papers:
                        all_papers[title] = {
                            'iteration': iter_num,
                            'grade': paper.get('grade'),
                            'reason': paper.get('reason'),
                            'source_file': str(yaml_file.relative_to(iter_dir)),
                            **{k: v for k, v in paper.items() if k not in ['grade', 'reason']}
                        }
                    else:
                        # 如果已存在，保留最高等级（P0 > P1 > P2 > P3）
                        existing_grade = all_papers[title]['grade']
                        new_grade = paper.get('grade')
                        grade_priority = {'P0': 0, 'P1': 1, 'P2': 2, 'P3': 3}

                        if grade_priority.get(new_grade, 99) < grade_priority.get(existing_grade, 99):
                            all_papers[title].update({
                                'iteration': iter_num,
                                'grade': new_grade,
                                'reason': paper.get('reason'),
                                'source_file': str(yaml_file.relative_to(iter_dir))
                            })
            except Exception as e:
                print(f"    错误: 处理 {yaml_file.name} 失败: {e}")

    print(f"\n总共找到 {len(all_papers)} 篇论文（含重复）")
    return all_papers


def save_merged_papers(all_papers: Dict[str, dict], output_file: Path):
    """
    保存合并后的论文到 YAML 文件（统一格式）

    统一格式：
    - authors/year/bibtex 在顶层
    - detail 仅包含 abstract/keywords

    Args:
        all_papers: 所有论文字典
        output_file: 输出文件路径
    """
    # 转换并标准化为列表
    papers_list = []
    for paper_data in all_papers.values():
        normalized_paper = _normalize_merged_paper(paper_data)
        papers_list.append(normalized_paper)

    # 按迭代轮次排序
    papers_list.sort(key=lambda x: x.get('iteration', 0))

    # 保存为 YAML
    with open(output_file, 'w', encoding='utf-8') as f:
        yaml.dump(papers_list, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"\n✅ 合并后的论文已保存到：{output_file}")
    print(f"   总计：{len(papers_list)} 篇论文")


def _normalize_merged_paper(paper: dict) -> dict:
    """
    标准化合并后的论文数据（统一格式）

    确保：
    - authors/year/bibtex 在顶层
    - detail 仅包含 abstract/keywords

    Args:
        paper: 原始论文数据

    Returns:
        标准化后的论文数据
    """
    normalized = dict(paper)  # 复制原始数据

    # 处理 detail
    detail = paper.get('detail', {})
    new_detail = {}

    # abstract 和 keywords 保留在 detail 中
    if 'abstract' in detail:
        new_detail['abstract'] = detail['abstract']
    if 'keywords' in detail:
        new_detail['keywords'] = detail['keywords']

    # authors 移到顶层（优先从顶层获取，否则从 detail 获取）
    if 'authors' not in normalized and 'authors' in detail:
        normalized['authors'] = detail['authors']

    # year 移到顶层（优先从顶层获取，否则从 detail 获取）
    if 'year' not in normalized and 'year' in detail:
        normalized['year'] = detail['year']

    # bibtex 移到顶层（优先从顶层获取，否则从 detail 获取）
    if 'bibtex' not in normalized and 'bibtex' in detail:
        normalized['bibtex'] = detail['bibtex']

    # 保留其他 detail 字段（如 doi, downloads）
    for key, value in detail.items():
        if key not in ['abstract', 'keywords', 'authors', 'year', 'bibtex']:
            new_detail[key] = value

    # 更新 detail
    if new_detail:
        normalized['detail'] = new_detail
    elif 'detail' in normalized:
        # 如果 new_detail 为空，移除 detail 字段
        del normalized['detail']

    return normalized


def print_statistics(all_papers: Dict[str, dict]):
    """
    打印统计信息

    Args:
        all_papers: 所有论文字典
    """
    # 统计各等级的数量
    grade_counts = {'P0': 0, 'P1': 0, 'P2': 0, 'P3': 0, None: 0}
    iter_counts = {}

    for paper in all_papers.values():
        grade = paper.get('grade')
        grade_counts[grade] = grade_counts.get(grade, 0) + 1

        iter_num = paper.get('iteration')
        if iter_num:
            iter_counts[iter_num] = iter_counts.get(iter_num, 0) + 1

    print("\n" + "=" * 60)
    print("统计信息")
    print("=" * 60)
    print(f"总论文数：{len(all_papers)} 篇\n")

    print("按等级统计：")
    for grade in ['P0', 'P1', 'P2', 'P3', None]:
        count = grade_counts.get(grade, 0)
        grade_label = grade if grade else '未评估'
        print(f"  {grade_label}：{count} 篇")

    print("\n按迭代统计：")
    for iter_num in sorted(iter_counts.keys()):
        count = iter_counts[iter_num]
        print(f"  迭代 {iter_num}：{count} 篇")

    print("=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description='合并所有迭代的检索结果到一个 YAML 文件',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 合并所有迭代的检索结果
  %(prog)s --planning-dir topics/人机物共进化传播史/planning

  # 指定输出文件名
  %(prog)s --planning-dir topics/人机物共进化传播史/planning --output merged-papers.yaml
        """
    )

    parser.add_argument(
        '--planning-dir', '-p',
        required=True,
        help='planning 目录路径'
    )
    parser.add_argument(
        '--output', '-o',
        default='merged-papers.yaml',
        help='合并后的输出文件名（默认：merged-papers.yaml）'
    )

    args = parser.parse_args()
    planning_dir = Path(args.planning_dir)
    temp_dir = planning_dir / "temp"

    print("=" * 60)
    print("合并所有迭代的检索结果")
    print("=" * 60)
    print(f"Planning 目录: {planning_dir}")
    print(f"Temp 目录: {temp_dir}")
    print()

    # 加载所有论文
    all_papers = load_all_iterations(temp_dir)

    if not all_papers:
        print("❌ 未找到任何论文，请先执行检索")
        return

    # 打印统计信息
    print_statistics(all_papers)

    # 保存合并后的论文
    output_file = planning_dir / args.output
    save_merged_papers(all_papers, output_file)


if __name__ == '__main__':
    main()
