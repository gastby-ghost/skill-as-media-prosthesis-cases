#!/usr/bin/env python3
"""
使用 DeepSeek API 自动生成检索总结

直接从 YAML 文件读取论文数据，基于研究背景生成精简的检索总结，
避免占用主任务上下文。

输入：
- planning/temp/iter-{N}/*.yaml（论文数据，已包含 grade 和 reason）
- planning/search-strategy-v{N}.md（检索策略）
- exploration/research-proposal.md 或 idea-log.md（研究背景，自动加载）

输出：
- planning/search-summary-v{N}.md（精简版 Markdown）
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Tuple
from dotenv import load_dotenv
from openai import OpenAI
import yaml

load_dotenv()


def load_research_context(topic_dir: Path) -> str:
    """
    加载研究背景（按优先级）

    优先级：
    1. exploration/research-proposal.md（研究方案）
    2. exploration/deepening-proposal-v{N}.md（深化提案，如存在）
    3. exploration/idea-log.md（研究动机）
    """
    context_parts = []

    # 优先级1：研究方案
    proposal = topic_dir / "exploration" / "research-proposal.md"
    if proposal.exists():
        content = proposal.read_text(encoding='utf-8')
        context_parts.append(f"# 研究方案\n\n{content[:3000]}")  # 限制长度

    # 优先级2：深化提案（深化模式，取最新版本）
    proposal_files = sorted(topic_dir.glob("exploration/deepening-proposal-v*.md"), reverse=True)
    if proposal_files:
        content = proposal_files[0].read_text(encoding='utf-8')
        context_parts.append(f"# 深化提案\n\n{content[:2000]}")

    # 优先级3：研究动机
    idea_log = topic_dir / "exploration" / "idea-log.md"
    if idea_log.exists():
        content = idea_log.read_text(encoding='utf-8')
        context_parts.append(f"# 研究动机\n\n{content[:2000]}")

    return "\n\n---\n\n".join(context_parts)


def load_papers_from_yaml(temp_dir: Path) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """
    从 YAML 文件加载所有 P0/P1 论文

    Args:
        temp_dir: temp 目录路径

    Returns:
        (论文列表, 统计信息)
        统计信息: {total_kept, p0_count, p1_count}
    """
    papers = []
    stats = {
        'total_kept': 0,
        'p0_count': 0,
        'p1_count': 0
    }

    for yaml_file in temp_dir.glob("*.yaml"):
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        # 统一格式：search_expressions
        if 'search_expressions' in data:
            for expr in data['search_expressions']:
                if 'articles' in expr:
                    for article in expr['articles']:
                        grade = article.get('grade')
                        if grade in ['P0', 'P1']:
                            papers.append(article)
                            stats['total_kept'] += 1
                            if grade == 'P0':
                                stats['p0_count'] += 1
                            elif grade == 'P1':
                                stats['p1_count'] += 1

        # 直接的 articles 列表
        elif 'articles' in data:
            for article in data['articles']:
                grade = article.get('grade')
                if grade in ['P0', 'P1']:
                    papers.append(article)
                    stats['total_kept'] += 1
                    if grade == 'P0':
                        stats['p0_count'] += 1
                    elif grade == 'P1':
                        stats['p1_count'] += 1

        # 直接是论文列表
        elif isinstance(data, list):
            for article in data:
                grade = article.get('grade')
                if grade in ['P0', 'P1']:
                    papers.append(article)
                    stats['total_kept'] += 1
                    if grade == 'P0':
                        stats['p0_count'] += 1
                    elif grade == 'P1':
                        stats['p1_count'] += 1

    return papers, stats


def create_summary_prompt(
    papers: List[Dict[str, Any]],
    stats: Dict[str, int],
    research_context: str,
    strategy_context: str
) -> str:
    """创建总结生成的系统提示词"""

    # 格式化论文数据为简洁文本
    papers_summary = format_papers_for_prompt(papers)

    return f"""你是学术检索分析专家，基于实际检索结果生成**精简的检索总结**。

## 研究背景

{research_context}

---

## 检索策略

{strategy_context}

---

## 检索到的论文数据（共 {stats['total_kept']} 篇 P0/P1）

{papers_summary}

---

## 任务要求

生成结构化的 Markdown 检索总结，**只包含以下部分**：

### 1. 检索结果统计
- **总体情况**：原始检索数、保留数、P0/P1 分布、保留率
- **质量目标达成**：表格形式对比预期与实际

### 2. 主要发现
基于实际论文内容分析，包含：
- **理论框架覆盖**：识别核心理论（如"后人类主义"、"行动者网络理论"）、评估覆盖充分性（充分/良好/中等/不足）、提供数据支持
- **关键学者覆盖**：识别关键学者（如 Verbeek、Latour）、统计覆盖情况（充分/有限/缺失）
- **研究主题分布**：识别主要主题、跨学科视角
- **研究方法与类型**：分析方法分布、识别偏向（如"过度依赖理论思辨，缺乏实证研究"）

### 3. 研究空白
基于对比发现：
- **主题空白**：哪些主题缺失/不足
- **方法空白**：哪些方法类型缺失
- **视角空白**：跨学科/跨文化/历史维度等
- **时间/地域空白**：分布偏向

## 输出要求

- ✅ **基于数据**：所有判断必须有数据支持（如"X篇P0/P1覆盖了..."）
- ✅ **精简**：每个部分2-4个要点，避免冗长
- ✅ **结构化**：使用表格、列表、分级标题
- ❌ **不要**：包含评估标准说明、生成工具信息等元数据
- ❌ **不要**：提供改进建议（这是下一阶段的工作）
- ❌ **不要**：重复"研究背景"和"检索策略"内容

## 输出格式

直接返回 Markdown 格式的总结，不要使用代码块包裹。

---

## 参考：论文等级标准

**P0 核心必读**：奠基性文献、开创性理论/方法、论证严谨深刻、高影响力
**P1 重要参考**：重要理论补充、论证扎实、中等被引、有参考价值
**P2 相关文献**：背景知识、主题相关但深度有限（已移除）
**P3 不相关**：主题偏离、质量不足（已移除）

分析时参考以上标准，但**不要在输出中重复这些标准**。
"""


def format_papers_for_prompt(papers: List[Dict[str, Any]]) -> str:
    """格式化论文数据为简洁文本"""

    # 按等级分组
    p0_papers = [p for p in papers if p.get('grade') == 'P0']
    p1_papers = [p for p in papers if p.get('grade') == 'P1']

    sections = []

    if p0_papers:
        sections.append("### P0 核心必读（{}篇）".format(len(p0_papers)))
        for i, paper in enumerate(p0_papers, 1):
            # 处理 authors
            authors = paper.get('authors', [])
            if authors:
                if isinstance(authors[0], dict):
                    author_name = authors[0].get('name', 'N/A')
                else:
                    author_name = authors[0] if isinstance(authors[0], str) else 'N/A'
            else:
                author_name = 'N/A'

            # 处理 abstract
            abstract = paper.get('abstract')
            if not abstract:
                abstract = paper.get('detail', {}).get('abstract', 'N/A')

            sections.append(f"""
**{i}. {paper.get('title', 'N/A')}**
- 作者：{author_name}
- 年份：{paper.get('year', 'N/A')}
- 关键词：{', '.join(paper.get('keywords', [])[:5])}
- 摘要：{abstract[:500] if abstract else 'N/A'}...
- 评级理由：{paper.get('reason', 'N/A')}
""")

    if p1_papers:
        sections.append("\n### P1 重要参考（{}篇）".format(len(p1_papers)))
        for i, paper in enumerate(p1_papers[:50], 1):  # 最多显示50篇
            # 处理 authors
            authors = paper.get('authors', [])
            if authors:
                if isinstance(authors[0], dict):
                    author_name = authors[0].get('name', 'N/A')
                else:
                    author_name = authors[0] if isinstance(authors[0], str) else 'N/A'
            else:
                author_name = 'N/A'

            # 处理 abstract
            abstract = paper.get('abstract')
            if not abstract:
                abstract = paper.get('detail', {}).get('abstract', 'N/A')

            sections.append(f"""
**{i}. {paper.get('title', 'N/A')}**
- 作者：{author_name}
- 年份：{paper.get('year', 'N/A')}
- 关键词：{', '.join(paper.get('keywords', [])[:5])}
- 摘要：{abstract[:300] if abstract else 'N/A'}...
- 评级理由：{paper.get('reason', 'N/A')}
""")

        if len(p1_papers) > 50:
            sections.append(f"\n... (其余 {len(p1_papers) - 50} 篇 P1 论文已在后台分析中包含)")

    return "\n".join(sections)


def generate_summary(
    temp_dir: Path,
    topic_dir: Path,
    strategy_md: Path,
    output_md: Path,
    api_key: str
):
    """生成检索总结"""

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"
    )

    # 加载研究背景
    print("📖 加载研究背景...")
    research_context = load_research_context(topic_dir)
    if not research_context:
        print("⚠️  警告：未找到研究背景文件")

    # 加载检索策略
    print("📋 加载检索策略...")
    strategy_context = strategy_md.read_text(encoding='utf-8')

    # 加载论文数据
    print("📊 加载论文数据...")
    papers, stats = load_papers_from_yaml(temp_dir)
    print(f"   找到 {stats['total_kept']} 篇论文（P0: {stats['p0_count']}, P1: {stats['p1_count']}）")

    # 创建 prompt
    print("🔨 生成总结...")
    prompt = create_summary_prompt(
        papers=papers,
        stats=stats,
        research_context=research_context,
        strategy_context=strategy_context
    )

    # 调用 DeepSeek API
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是学术检索分析专家，擅长分析论文集合并生成精简总结。"},
            {"role": "user", "content": prompt}
        ],
        max_tokens=8000  # 足够生成完整总结
    )

    summary_md = response.choices[0].message.content

    # 保存总结
    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_md.write_text(summary_md, encoding='utf-8')

    print(f"\n✅ 检索总结已生成：{output_md}")
    print(f"   包含 {stats['total_kept']} 篇论文的分析")


def main():
    parser = argparse.ArgumentParser(
        description='使用 DeepSeek API 自动生成检索总结',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 第1轮检索（一般模式）
  %(prog)s \\
    --temp-dir topics/选题/planning/temp/iter-1 \\
    --topic-dir topics/选题 \\
    --strategy-md topics/选题/planning/search-strategy-v1.md \\
    --output topics/选题/planning/search-summary-v1.md

  # 第3轮检索（深化模式）
  %(prog)s \\
    --temp-dir topics/选题/planning/temp/iter-3 \\
    --topic-dir topics/选题 \\
    --strategy-md topics/选题/planning/search-strategy-v3.md \\
    --output topics/选题/planning/search-summary-v3.md
        """
    )

    parser.add_argument(
        '--temp-dir',
        required=True,
        help='temp 目录路径（包含检索结果 YAML 文件）'
    )
    parser.add_argument(
        '--topic-dir',
        required=True,
        help='选题目录路径（用于加载研究背景）'
    )
    parser.add_argument(
        '--strategy-md',
        required=True,
        help='检索策略文件路径'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='输出的总结文件路径'
    )
    parser.add_argument(
        '--api-key',
        help='DeepSeek API Key（默认从环境变量读取）'
    )

    args = parser.parse_args()

    # 检查 API Key
    api_key = args.api_key or os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        print("错误: 未找到 DEEPSEEK_API_KEY，请设置环境变量或使用 --api-key 参数")
        sys.exit(1)

    # 生成总结
    generate_summary(
        temp_dir=Path(args.temp_dir),
        topic_dir=Path(args.topic_dir),
        strategy_md=Path(args.strategy_md),
        output_md=Path(args.output),
        api_key=api_key
    )


if __name__ == '__main__':
    main()
