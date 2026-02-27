#!/usr/bin/env python3
"""
生成奠基性论文检索总结（v0 版）

基于检索结果和奠基性资源清单，生成 v0 版总结。

输入：
- planning/temp/foundational/*.yaml（论文数据，已包含 grade 和 reason）
- planning/foundational-resources.md（奠基性资源清单）

输出：
- planning/foundational-summary.md（v0 版总结）
"""

import argparse
import os
import sys
from pathlib import Path
from typing import Dict, List, Any, Tuple
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
import yaml

load_dotenv()


def load_foundational_resources(resources_file: Path) -> Tuple[str, List[str]]:
    """
    加载奠基性资源清单

    Returns:
        (资源内容, 奠基性论文候选列表)
    """
    if not resources_file.exists():
        return "", []

    content = resources_file.read_text(encoding='utf-8')

    # 提取奠基性论文候选（简单提取标题）
    papers = []
    lines = content.split('\n')
    for line in lines:
        if '|' in line and ('论文' in line or 'Paper' in line or 'paper' in line):
            parts = line.split('|')
            if len(parts) >= 2:
                title = parts[1].strip()
                if title and title not in ['论文候选', '标题', '---']:
                    papers.append(title)

    return content, papers


def load_papers_from_yaml(temp_dir: Path) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """
    从 YAML 文件加载所有 P0/P1 论文
    """
    papers = []
    stats = {
        'total_searched': 0,
        'total_kept': 0,
        'p0_count': 0,
        'p1_count': 0
    }

    for yaml_file in temp_dir.glob("*.yaml"):
        if yaml_file.name in ["foundational-papers.yaml", "search_tasks.yaml"]:
            continue

        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        if not data:
            continue

        # 统一格式：search_expressions
        if 'search_expressions' in data:
            for expr in data['search_expressions']:
                if 'articles' in expr:
                    for article in expr['articles']:
                        stats['total_searched'] += 1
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
                stats['total_searched'] += 1
                grade = article.get('grade')
                if grade in ['P0', 'P1']:
                    papers.append(article)
                    stats['total_kept'] += 1
                    if grade == 'P0':
                        stats['p0_count'] += 1
                    elif grade == 'P1':
                        stats['p1_count'] += 1

        # papers 列表格式（合并后的格式）
        elif 'papers' in data:
            for article in data['papers']:
                stats['total_searched'] += 1
                grade = article.get('grade')
                if grade in ['P0', 'P1']:
                    papers.append(article)
                    stats['total_kept'] += 1
                    if grade == 'P0':
                        stats['p0_count'] += 1
                    elif grade == 'P1':
                        stats['p1_count'] += 1

    return papers, stats


def generate_summary_with_deepseek(
    papers: List[Dict[str, Any]],
    stats: Dict[str, int],
    resources_content: str,
    topic_name: str
) -> str:
    """
    使用 DeepSeek API 生成 v0 版总结
    """
    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com"
    )

    # 准备论文摘要
    p0_papers = [p for p in papers if p.get('grade') == 'P0']
    p1_papers = [p for p in papers if p.get('grade') == 'P1']

    def format_paper(p: Dict, idx: int) -> str:
        title = p.get('title', '未知标题')
        authors = p.get('authors', [])
        if isinstance(authors, list):
            authors = ', '.join(authors) if authors else '未知作者'
        else:
            authors = str(authors)
        year = p.get('year', '未知年份')
        reason = p.get('reason', '')
        abstract = p.get('abstract', '')[:500] if p.get('abstract') else ''
        return f"{idx}. **{title}**\n   - 作者: {authors}\n   - 年份: {year}\n   - 评级原因: {reason}\n   - 摘要摘要: {abstract}..."

    p0_text = "\n\n".join([format_paper(p, i+1) for i, p in enumerate(p0_papers[:10])])  # 限制数量
    p1_text = "\n\n".join([format_paper(p, i+1) for i, p in enumerate(p1_papers[:10])])  # 限制数量

    prompt = f"""
你是一位学术研究助手。请基于以下信息生成奠基性论文检索总结（v0 版）。

## 选题名称
{topic_name}

## 检索统计
- 总检索论文数: {stats['total_searched']}
- P0 论文数: {stats['p0_count']}
- P1 论文数: {stats['p1_count']}
- 保留率: {stats['total_kept'] / max(stats['total_searched'], 1) * 100:.1f}%

## 奠基性资源清单（参考）
{resources_content[:3000]}

## P0 核心论文
{p0_text}

## P1 重要论文
{p1_text}

请生成一份完整的 v0 版总结，包括：

1. 检索统计表格
2. 找到的奠基性论文（P0 和 P1 分类）
3. 未找到的论文（对比奠基性资源清单，指出哪些论文可能未找到）
4. 后续检索建议（基于已找到的论文，建议一般论文检索策略）

输出格式为 Markdown，使用中文。
"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是一位学术研究助手，擅长生成文献检索总结。"},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=4000
    )

    return response.choices[0].message.content


def generate_summary_markdown(
    papers: List[Dict[str, Any]],
    stats: Dict[str, int],
    resources_content: str,
    topic_name: str,
    use_deepseek: bool = True
) -> str:
    """
    生成 v0 版总结
    """
    if use_deepseek:
        try:
            return generate_summary_with_deepseek(papers, stats, resources_content, topic_name)
        except Exception as e:
            print(f"⚠️  DeepSeek API 调用失败: {e}")
            print("   使用模板生成总结...")

    # 回退到模板生成
    p0_papers = [p for p in papers if p.get('grade') == 'P0']
    p1_papers = [p for p in papers if p.get('grade') == 'P1']

    def format_paper(p: Dict, idx: int) -> str:
        title = p.get('title', '未知标题')
        authors = p.get('authors', [])
        if isinstance(authors, list):
            authors = ', '.join(authors) if authors else '未知作者'
        else:
            authors = str(authors)
        year = p.get('year', '未知年份')
        reason = p.get('reason', '')
        return f"#### {idx}. {title}\n- **作者**: {authors}\n- **年份**: {year}\n- **评级原因**: {reason}"

    retention_rate = stats['total_kept'] / max(stats['total_searched'], 1) * 100

    summary = f"""# 奠基性论文检索总结（v0 版）

**选题**: {topic_name}
**检索日期**: {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

## 检索统计

| 指标 | 数值 |
|------|------|
| 总检索论文数 | {stats['total_searched']} |
| P0 论文数 | {stats['p0_count']} |
| P1 论文数 | {stats['p1_count']} |
| 保留率 | {retention_rate:.1f}% |

---

## 找到的奠基性论文

### P0 核心论文

{chr(10).join([format_paper(p, i+1) for i, p in enumerate(p0_papers)]) if p0_papers else '*暂无 P0 论文*'}

### P1 重要论文

{chr(10).join([format_paper(p, i+1) for i, p in enumerate(p1_papers[:20])]) if p1_papers else '*暂无 P1 论文*'}

---

## 未找到的论文

*请对照 foundational-resources.md 中的奠基性论文候选，手动补充未找到的论文信息。*

---

## 后续检索建议

### 基于奠基性论文的扩展方向

1. **理论扩展**：基于已找到的奠基性论文，检索引用这些论文的近期研究
2. **方法扩展**：检索使用类似研究方法的其他论文
3. **领域扩展**：检索相关领域的最新研究动态

### 推荐的一般论文检索策略

1. 使用奠基性论文的核心概念作为检索词
2. 时间范围设定为 2010-至今
3. 关注 CSSCI/SSCI 期刊论文

---

## 注意事项

- 本总结由脚本自动生成，建议人工审核和补充
- 未找到的论文可能需要通过其他渠道获取（图书馆、Google Scholar）
- 建议在一般论文检索中搜索引用奠基性论文的研究
"""
    return summary


def main():
    parser = argparse.ArgumentParser(
        description='生成奠基性论文检索总结（v0 版）'
    )

    parser.add_argument(
        '--temp-dir',
        required=True,
        help='temp 目录路径（如 topics/选题/planning/temp/foundational）'
    )
    parser.add_argument(
        '--resources-md',
        required=True,
        help='奠基性资源清单路径（如 topics/选题/planning/foundational-resources.md）'
    )
    parser.add_argument(
        '--output',
        required=True,
        help='输出文件路径（如 topics/选题/planning/temp/foundational/foundational-summary.md）'
    )
    parser.add_argument(
        '--topic-dir',
        required=True,
        help='选题目录路径（用于提取选题名称）'
    )
    parser.add_argument(
        '--no-deepseek',
        action='store_true',
        help='不使用 DeepSeek API，使用模板生成'
    )

    args = parser.parse_args()

    temp_dir = Path(args.temp_dir)
    resources_file = Path(args.resources_md)
    output_file = Path(args.output)
    topic_dir = Path(args.topic_dir)

    # 提取选题名称
    topic_name = topic_dir.name

    # 加载数据
    resources_content, _ = load_foundational_resources(resources_file)
    papers, stats = load_papers_from_yaml(temp_dir)

    if not papers:
        print(f"⚠️  没有找到 P0/P1 论文，无法生成总结")
        return 1

    print(f"📊 加载了 {len(papers)} 篇论文（P0: {stats['p0_count']}, P1: {stats['p1_count']}）")

    # 生成总结
    summary = generate_summary_markdown(
        papers,
        stats,
        resources_content,
        topic_name,
        use_deepseek=not args.no_deepseek
    )

    # 保存
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(summary, encoding='utf-8')

    print(f"✅ v0 版总结已生成: {output_file}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
