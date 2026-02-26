#!/usr/bin/env python3
"""
使用 DeepSeek API 进行智能论文分析

基于 paper-grading.md 标准，综合五个维度评估论文质量：
- 摘要质量 45% + 方法论 25% + 引用网络 15% + 标题相关性 10% + 期刊声誉 5%

功能：
- 并发分析多篇论文（默认 20 并发）
- 强制 JSON 格式输出
- 摘要为王，警惕期刊光环和关键词匹配陷阱
- 只保留 P0 和 P1 论文，移除 P2 和 P3
- 直接在原始 YAML 文件中添加 grade 和 reason 字段
- 不生成额外的汇总报告文件
"""

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Dict, Optional, Literal

import yaml
from dotenv import load_dotenv
from openai import OpenAI

# 加载环境变量
load_dotenv()

@dataclass
class PaperAnalysis:
    """论文分析结果"""
    title: str
    grade: Literal["P0", "P1", "P2", "P3"]
    reason: str


def create_system_prompt() -> str:
    """创建系统提示词

    基于 paper-grading.md 标准，让 AI 根据论文特点智能评估
    """
    prompt = """
你是一个学术论文评估专家，进行**智能学术价值评估**。

## 核心原则：摘要为王

**标题只是检索入口，摘要才真正反映论文的论证质量和学术价值。**
一篇发表在普通期刊的优秀论文，远比发表在顶级期刊的平庸论文更有价值。

## 评估维度（权重参考）

| 维度 | 权重 | 说明 |
|------|------|------|
| **摘要质量** | 45% | 论证清晰度、理论贡献、与研究问题的相关性、信息密度、问题意识深度 |
| **方法论** | 25% | 研究方法严谨性、论证逻辑、证据充分性、创新性 |
| **引用网络** | 15% | 引用数、发表年份、在学术对话中的影响力 |
| **标题相关性** | 10% | 研究主题契合度、核心概念匹配（仅作为检索入口） |
| **期刊声誉** | 5% | JCR分区、影响因子（仅作参考，不作为主要判断依据） |

**综合判断**：不要机械套用权重，而要综合五个维度，识别论文的真正价值。

## 等级定义

### P0 核心必读

**定义**：奠基性文献、顶级期刊高被引、直接回答研究问题

**判断标准**：
- 开创性理论或方法，对研究领域有范式转变意义
- 论证严谨深刻，逻辑清晰，证据充分
- 领域内公认的奠基性著作或高影响力论文（通常 >100 次引用，或根据领域调整）
- 直接回答研究问题，提供核心理论框架或方法论基础

**阅读建议**：必须下载并精读，做详细笔记

### P1 重要参考

**定义**：重要理论补充、Q1/Q2期刊、提供关键背景知识

**判断标准**：
- 对核心理论有重要补充、验证或批判
- 论证扎实，方法论规范，有明确的理论或实证贡献
- 中等被引（通常 20-100 次）或发表时间较短但质量高
- 对研究问题有重要参考价值，有助于深化理解

**阅读建议**：建议下载并阅读，重点关注关键章节

### P2 相关文献

**定义**：背景知识、相关领域、扩展阅读

**判断标准**：
- 提供相关领域的背景信息或概念框架
- 主题相关但非核心，或研究深度有限
- 新发表尚未积累引用，或为会议论文/工作论文
- 论证质量一般，但无重大缺陷

**阅读建议**：保留，需要时参考

### P3 不相关

**定义**：主题偏离、质量不足、与研究问题无关

**判断标准**：
- 标题或摘要显示与研究问题无关
- 发表在低质量期刊或 predatory journal
- 研究方法存在明显缺陷
- 只是关键词匹配但内容无关
- 重复已有研究且无新贡献

**处理**：自动移除，不保存到分析报告

## 评估陷阱提醒

**期刊光环陷阱**：不要被顶级期刊光环迷惑。如果论文只是常规的描述性研究，理论贡献和分析深度有限，即使发表在顶级期刊、引用量高，也只能评为 P2。

**关键词匹配陷阱**：有些论文虽然包含相关关键词，但研究对象、问题意识完全不同。例如研究"K-12 数学教育中的技术"与"人机关系"完全无关，即使包含"Technology"关键词也应评为 P3。

## 评估流程

1. **先看摘要**（最重要）
   - 论证是否清晰？
   - 理论贡献是否明确？
   - 问题意识是否深刻？
   - 信息密度如何？

2. **综合判断其他维度**
   - 方法论是否严谨？
   - 引用情况如何？
   - 与研究问题的相关性？
   - 期刊声誉（仅作参考）

3. **给出等级**
   - 识别论文的最强优势
   - 警惕期刊光环和关键词匹配陷阱
   - 基于实际学术价值给出等级

## 必须返回 JSON 格式
```json
{{
    "grade": "P0/P1/P2/P3",
    "reason": "评估理由（100字以内，说明主要优势或不足）"
}}
```

## 重要提醒

- **摘要为王**：标题只是检索入口，摘要才真正反映论文质量
- **综合判断**：不要机械套用权重，要综合五个维度
- **警惕陷阱**：期刊光环 ≠ 高质量，关键词匹配 ≠ 相关性
- **考虑需求**：评估时考虑对研究问题的实际帮助
"""
    return prompt


def analyze_paper(client: OpenAI, paper: dict, research_context: str = "") -> PaperAnalysis:
    """
    使用 DeepSeek API 分析单篇论文

    Args:
        client: OpenAI 客户端（连接到 DeepSeek）
        paper: 论文信息字典
        research_context: 研究背景和问题

    Returns:
        PaperAnalysis: 分析结果
    """
    # 构建论文信息
    # 处理 authors：可能是字符串列表（CNKI）或字典列表（S2）或 None
    authors = paper.get('authors', [])
    if authors:
        if isinstance(authors[0], dict):
            author_names = [a.get('name', 'N/A') for a in authors]
        else:
            author_names = authors
    else:
        author_names = ['N/A']

    # 处理 abstract：可能在 detail 字段中（CNKI）或直接在根级别（S2）
    abstract = paper.get('abstract')
    if not abstract:
        abstract = paper.get('detail', {}).get('abstract', 'N/A')

    # 处理关键词
    keywords = paper.get('keywords', [])
    if not keywords:
        keywords = paper.get('detail', {}).get('keywords', [])

    # 处理期刊/会议
    venue = paper.get('venue')
    if not venue:
        venue = paper.get('journal', {})
    if isinstance(venue, dict):
        venue = venue.get('name', 'N/A')
    if not venue:
        venue = 'N/A'

    # 处理引用数
    citations = paper.get('citationCount')
    if not citations:
        citations = paper.get('citations', 'N/A')

    paper_info = f"""**论文标题**：{paper.get('title', 'N/A')}

**作者**：{', '.join(author_names)}

**摘要**：{abstract}

**发表信息**：
- 年份：{paper.get('year', 'N/A')}
- 期刊/会议：{venue}
- 引用数：{citations}

**关键词**：{', '.join(keywords) if keywords else 'N/A'}

---

**研究背景**：
{research_context}

**请评估这篇论文并返回 JSON 格式的 grade 和 reason。**
"""

    system_prompt = create_system_prompt()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": paper_info}
    ]

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=messages,
            response_format={'type': 'json_object'},
            max_tokens=500
        )

        result = json.loads(response.choices[0].message.content)

        return PaperAnalysis(
            title=paper.get('title', 'N/A'),
            grade=result.get('grade', 'P2'),
            reason=result.get('reason', '未提供理由')
        )

    except Exception as e:
        print(f"分析论文失败: {paper.get('title', 'N/A')}, 错误: {e}")
        return PaperAnalysis(
            title=paper.get('title', 'N/A'),
            grade='P2',
            reason=f'分析失败: {str(e)}'
        )


def load_papers(temp_dir: Path) -> tuple[List[dict], dict]:
    """
    从 temp 目录加载所有论文

    Args:
        temp_dir: temp 目录路径

    Returns:
        (论文列表, 文件索引映射)
        文件索引: {title: (yaml_file, expr_index, article_index)}
    """
    papers = []
    file_index = {}  # 用于 in-place 修改

    for yaml_file in temp_dir.glob("*.yaml"):
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        # CNKI 和 S2 格式都是 search_expressions
        if 'search_expressions' in data:
            for expr_idx, expr in enumerate(data['search_expressions']):
                if 'articles' in expr:
                    for article_idx, article in enumerate(expr['articles']):
                        title = article.get('title', 'N/A')
                        papers.append(article)
                        file_index[title] = (yaml_file, 'search_expressions', expr_idx, article_idx)
        # 直接的 articles 列表
        elif 'articles' in data:
            for article_idx, article in enumerate(data['articles']):
                title = article.get('title', 'N/A')
                papers.append(article)
                file_index[title] = (yaml_file, 'articles', 0, article_idx)
        # 直接是论文列表
        elif isinstance(data, list):
            for article_idx, article in enumerate(data):
                title = article.get('title', 'N/A')
                papers.append(article)
                file_index[title] = (yaml_file, 'list', 0, article_idx)

    return papers, file_index


def load_research_context(project_dir: Path) -> str:
    """
    加载研究背景信息（按优先级动态加载）

    Args:
        project_dir: 项目目录

    Returns:
        研究背景文本
    """
    context_parts = []
    exploration_dir = project_dir / "exploration"
    output_dir = project_dir / "output"

    # 定义文件加载优先级配置
    priority_files = [
        # 优先级1（必须加载）
        ("research-proposal.md", "exploration", 1000, "## 研究问题"),
        ("idea-log.md", "exploration", 500, None),
        # 优先级2（高优先级）
        ("literature-matrix.md", "exploration", 800, None),
        ("research-gap.md", "exploration", 800, None),
        ("conversation-position.md", "exploration", 800, None),
        # 优先级3（中优先级）
        ("arguments.yaml", "output", 500, None),
    ]

    # 按优先级加载文件
    for filename, subdir, max_chars, search_keyword in priority_files:
        if subdir == "exploration":
            file_path = exploration_dir / filename
        else:
            file_path = output_dir / filename

        if file_path.exists():
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                    # 如果指定了搜索关键词，提取相关部分
                    if search_keyword and search_keyword in content:
                        start = content.index(search_keyword)
                        # 找到下一个同级标题的位置
                        end = len(content)
                        for next_header in ["\n## ", "\n### "]:
                            next_pos = content.find(next_header, start + len(search_keyword))
                            if next_pos != -1 and next_pos < end:
                                end = next_pos
                        content = content[start:end]

                    # 限制字符数
                    if len(content) > max_chars:
                        content = content[:max_chars]

                    context_parts.append(f"# {filename}\n\n{content}")
            except Exception as e:
                print(f"  ⚠️  读取文件 {filename} 失败: {e}")
                continue

    if not context_parts:
        return "暂无研究背景信息"

    return "\n\n---\n\n".join(context_parts)


def update_papers_in_place(analyses: List[PaperAnalysis], file_index: dict):
    """
    直接在原始 YAML 文件中更新论文评估结果，并删除 P2/P3 论文

    Args:
        analyses: 分析结果列表
        file_index: 文件索引映射
    """
    # 按文件分组
    file_updates = {}
    for analysis in analyses:
        if analysis.title in file_index:
            yaml_file, location, expr_idx, article_idx = file_index[analysis.title]
            if yaml_file not in file_updates:
                file_updates[yaml_file] = []
            file_updates[yaml_file].append((location, expr_idx, article_idx, analysis))

    # 更新每个文件并删除 P2/P3 论文
    removed_count = 0
    kept_count = 0

    for yaml_file, updates in file_updates.items():
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        # 先添加所有 grade 和 reason
        for location, expr_idx, article_idx, analysis in updates:
            if location == 'search_expressions':
                data['search_expressions'][expr_idx]['articles'][article_idx]['grade'] = analysis.grade
                data['search_expressions'][expr_idx]['articles'][article_idx]['reason'] = analysis.reason
            elif location == 'articles':
                data['articles'][article_idx]['grade'] = analysis.grade
                data['articles'][article_idx]['reason'] = analysis.reason
            elif location == 'list':
                data[article_idx]['grade'] = analysis.grade
                data[article_idx]['reason'] = analysis.reason

        # 删除 P2 和 P3 论文
        if 'search_expressions' in data:
            for expr in data['search_expressions']:
                if 'articles' in expr:
                    original_count = len(expr['articles'])
                    # 只保留 P0 和 P1
                    expr['articles'] = [
                        article for article in expr['articles']
                        if article.get('grade') in ['P0', 'P1']
                    ]
                    removed_count += original_count - len(expr['articles'])
                    kept_count += len(expr['articles'])

        elif 'articles' in data:
            original_count = len(data['articles'])
            data['articles'] = [
                article for article in data['articles']
                if article.get('grade') in ['P0', 'P1']
            ]
            removed_count += original_count - len(data['articles'])
            kept_count += len(data['articles'])

        elif isinstance(data, list):
            original_count = len(data)
            data = [
                article for article in data
                if article.get('grade') in ['P0', 'P1']
            ]
            removed_count += original_count - len(data)
            kept_count += len(data)

        with open(yaml_file, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, allow_unicode=True, default_flow_style=False)

    print(f"\n已更新 {len(file_updates)} 个 YAML 文件")
    print(f"✓ 保留 P0/P1 论文: {kept_count} 篇")
    print(f"✗ 删除 P2/P3 论文: {removed_count} 篇")


def analyze_papers_batch(
    papers: List[dict],
    research_context: str = "",
    api_key: str = None,
    file_index: dict = None,
    in_place: bool = True,
    concurrency: int = 20
) -> List[PaperAnalysis]:
    """
    批量分析论文

    Args:
        papers: 论文列表
        research_context: 研究背景
        api_key: DeepSeek API Key
        file_index: 文件索引（用于 in-place 修改）
        in_place: 是否直接修改原始文件
        concurrency: 并发数

    Returns:
        分析结果列表
    """
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    results = []

    print(f"开始分析 {len(papers)} 篇论文（智能评估，摘要为王），并发数: {concurrency}")

    with ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = {
            executor.submit(analyze_paper, client, paper, research_context): paper
            for paper in papers
        }

        for i, future in enumerate(as_completed(futures), 1):
            paper = futures[future]
            try:
                result = future.result()
                results.append(result)
                print(f"[{i}/{len(papers)}] {result.grade} - {paper.get('title', 'N/A')[:50]}...")
            except Exception as e:
                print(f"分析失败: {paper.get('title', 'N/A')}, 错误: {e}")

    # in-place 修改
    if in_place and file_index:
        update_papers_in_place(results, file_index)

    return results


def filter_top_papers(analyses: List[PaperAnalysis]) -> List[PaperAnalysis]:
    """
    只保留 P0 和 P1 论文

    规则：
    1. 保留所有 P0 论文
    2. 保留所有 P1 论文
    3. 移除 P2 和 P3 论文

    Args:
        analyses: 分析结果列表

    Returns:
        筛选后的论文列表（只包含 P0 和 P1）
    """
    # 只保留 P0 和 P1
    selected = [a for a in analyses if a.grade in ['P0', 'P1']]
    return selected


def print_analysis_results(
    analyses: List[PaperAnalysis],
    selected: List[PaperAnalysis]
):
    """
    打印分析结果统计

    Args:
        analyses: 所有分析结果
        selected: 筛选后的论文（只包含 P0 和 P1）
    """
    # 统计数量
    stats = {
        'P0': sum(1 for a in analyses if a.grade == 'P0'),
        'P1': sum(1 for a in analyses if a.grade == 'P1'),
        'P2': sum(1 for a in analyses if a.grade == 'P2'),
        'P3': sum(1 for a in analyses if a.grade == 'P3'),
    }

    print(f"\n{'='*60}")
    print(f"分析完成！")
    print(f"{'='*60}")
    print(f"总计分析: {len(analyses)} 篇")
    print(f"  P0 核心必读: {stats['P0']} 篇")
    print(f"  P1 重要参考: {stats['P1']} 篇")
    print(f"  P2 相关文献: {stats['P2']} 篇 (已移除)")
    print(f"  P3 不相关:   {stats['P3']} 篇 (已移除)")
    print(f"{'='*60}")
    print(f"保留 P0 + P1: {len(selected)} 篇")
    print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description='使用 DeepSeek API 分析论文质量，只保留 P0 和 P1 论文',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 智能评估模式：自动识别论文优势，只保留 P0 和 P1
  %(prog)s --temp-dir planning/temp --project-dir .

  # 只分析不修改原始文件
  %(prog)s --temp-dir planning/temp --project-dir . --no-in-place

评估模式说明:
  • 摘要质量45%%：论证清晰度、理论贡献、信息密度、问题意识深度
  • 方法论25%%：研究方法严谨性、论证逻辑、证据充分性
  • 引用网络15%%：引用数、发表年份、学术影响力
  • 标题相关性10%%：研究主题契合度（仅作为检索入口）
  • 期刊声誉5%%：JCR分区（仅作参考）

  核心原则：摘要为王，警惕期刊光环陷阱和关键词匹配陷阱

输出说明:
  • 直接在原始 YAML 文件中添加 grade 和 reason 字段
  • P2 和 P3 论文会被标记但保留在原文件中
  • 不生成额外的汇总报告文件
        """
    )
    parser.add_argument('--temp-dir', '-i', required=True, help='temp 目录路径（包含检索结果 YAML 文件）')
    parser.add_argument('--project-dir', '-p', required=True, help='项目目录（用于加载研究背景）')
    parser.add_argument('--concurrency', '-c', type=int, default=20, help='并发数（默认 20）')
    parser.add_argument('--api-key', help='DeepSeek API Key（默认从环境变量读取）')
    parser.add_argument('--no-in-place', action='store_true',
                        help='不直接修改原始 YAML 文件（默认会直接修改）')

    args = parser.parse_args()

    # 检查 API Key
    api_key = args.api_key or os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("错误: 未找到 DEEPSEEK_API_KEY，请设置环境变量或使用 --api-key 参数")
        sys.exit(1)

    # 检查 temp 目录
    temp_dir = Path(args.temp_dir)
    if not temp_dir.exists():
        print(f"错误: temp 目录不存在: {temp_dir}")
        sys.exit(1)

    # 加载论文和文件索引
    papers, file_index = load_papers(temp_dir)
    if not papers:
        print(f"错误: 在 {temp_dir} 中未找到论文")
        sys.exit(1)

    print(f"从 {temp_dir} 加载了 {len(papers)} 篇论文")

    # 加载研究背景
    project_dir = Path(args.project_dir)
    research_context = load_research_context(project_dir)

    # 确定是否 in-place
    in_place = not args.no_in_place  # 默认为 True

    if in_place:
        print("将直接修改原始 YAML 文件（添加 grade 和 reason 字段）")
    else:
        print("只生成分析报告，不修改原始文件")

    # 分析论文
    analyses = analyze_papers_batch(
        papers=papers,
        research_context=research_context,
        api_key=api_key,
        file_index=file_index if in_place else None,
        in_place=in_place,
        concurrency=args.concurrency
    )

    # 筛选 P0 和 P1 论文
    selected = filter_top_papers(analyses)

    # 打印统计结果
    print_analysis_results(
        analyses=analyses,
        selected=selected
    )

    # 输出 P0 和 P1 论文列表
    p0_list = [a for a in selected if a.grade == 'P0']
    p1_list = [a for a in selected if a.grade == 'P1']

    if p0_list:
        print(f"{'='*60}")
        print(f"P0 核心必读 ({len(p0_list)} 篇)")
        print(f"{'='*60}")
        for paper in p0_list:
            print(f"\n[{paper.grade}] {paper.title}")
            print(f"  理由: {paper.reason}")

    if p1_list:
        print(f"\n{'='*60}")
        print(f"P1 重要参考 ({len(p1_list)} 篇)")
        print(f"{'='*60}")
        for paper in p1_list:
            print(f"\n[{paper.grade}] {paper.title}")
            print(f"  理由: {paper.reason}")


if __name__ == '__main__':
    main()
