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

    return f"""你是学术检索分析专家，基于实际检索结果生成**检索总结与覆盖度评估**。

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

生成结构化的 Markdown 检索总结，**必须包含以下四个部分**：

### 1. 检索结果统计
- **总体情况**：保留数、P0/P1 分布
- **质量目标达成**：表格形式对比预期与实际

### 2. TOMT 维度分析

基于论文摘要，按四个维度分析覆盖情况：

| 维度 | 覆盖内容 | 充分性 | 缺口 |
|------|----------|--------|------|
| **Theory**（理论） | 列出覆盖的理论框架 | ✅ 充分 / ⚠️ 不足 / ❌ 缺失 | 具体缺少什么 |
| **Object**（对象） | 列出覆盖的研究对象/场景 | ✅ 充分 / ⚠️ 不足 / ❌ 缺失 | 具体缺少什么 |
| **Method**（方法） | 列出覆盖的研究方法 | ✅ 充分 / ⚠️ 不足 / ❌ 缺失 | 具体缺少什么 |
| **Tool**（工具） | 列出覆盖的技术/工具 | ✅ 充分 / ⚠️ 不足 / ❌ 缺失 | 具体缺少什么 |

**注意**：
- 充分性判断标准：是否有足够的论文支撑该维度（一般 ≥5 篇相关论文为充分）
- 缺口要具体：不是"理论不足"，而是"缺少 SIR 模型的奠基性论文"

### 3. 薄弱维度与补充建议

针对 ⚠️ 不足 或 ❌ 缺失 的维度，给出具体的补充建议：

| 维度 | 具体缺口 | 建议检索式（CNKI/S2） |
|------|----------|----------------------|
| Theory | 缺少 SIR 模型原始论文 | CNKI: `TI='SIR模型'` / S2: `"SIR model" AND Kermack` |
| ... | ... | ... |

**如果没有薄弱维度**，表格写"无"。

### 4. 决策建议

在以下两个选项中选择一个：

**选项A：继续迭代**
- 条件：存在 2 个以上薄弱维度，或核心维度（Theory/Object）不足
- 输出格式：
  ```
  **决策**：继续迭代

  **理由**：Theory 维度缺少奠基性论文，Method 维度缺少实证研究方法。

  **下轮检索重点**：
  1. SIR 模型原始论文（Theory）
  2. 大规模实证研究方法（Method）
  ```

**选项B：停止检索**
- 条件：TOMT 四个维度均为 ✅ 充分，或剩余缺口为新兴领域/确实无文章
- 输出格式：
  ```
  **决策**：停止检索

  **理由**：TOMT 四个维度均有充分覆盖，剩余缺口为新兴领域（如 LLM+舆情），目前文献较少属正常。

  **总量**：P0 X 篇，P1 Y 篇，合计 Z 篇。
  ```

---

## 输出要求

- ✅ **基于数据**：所有判断必须有论文数据支持
- ✅ **TOMT 结构化**：必须按四个维度分析
- ✅ **决策明确**：必须给出"继续迭代"或"停止检索"的明确建议
- ✅ **补充建议可操作**：检索式要具体，可直接使用
- ❌ **不要**：重复研究背景和检索策略内容
- ❌ **不要**：泛泛的"研究空白"描述，要具体到 TOMT 维度

## 输出格式

直接返回 Markdown 格式的总结，不要使用代码块包裹。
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
