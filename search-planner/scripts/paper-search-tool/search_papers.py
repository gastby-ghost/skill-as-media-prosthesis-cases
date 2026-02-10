#!/usr/bin/env python3
"""
学术论文搜索工具
使用 Semantic Scholar API 检索论文
"""
import argparse
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import quote

import requests
import yaml

# 添加本地模块路径
sys.path.insert(0, str(Path(__file__).parent))

from s2_searcher import SemanticScholarSearcher, Article as S2Article


def get_bibtex_from_crossref(doi: str) -> Optional[str]:
    """
    从 CrossRef API 获取完整 BibTeX

    注意：
    - arXiv DOI (10.48550/arXiv.*) 不在 CrossRef 中，会自动跳过
    - 其他不存在的 DOI 会静默失败，不影响本地生成

    Args:
        doi: DOI 号（如 "10.1098/rstb.2024.0125"）

    Returns:
        BibTeX 字符串，如果失败返回 None
    """
    if not doi:
        return None

    # 跳过 arXiv DOI（CrossRef 不包含预印本）
    if doi.startswith("10.48550/arXiv."):
        return None

    try:
        url = f"https://api.crossref.org/works/{quote(doi)}/transform/application/x-bibtex"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            bibtex = response.text.strip()
            return bibtex

        # 静默处理 404 和其他错误（DOI 不在 CrossRef 中是正常的）
        return None
    except Exception:
        # 静默处理网络错误
        return None


def generate_citation_key(authors: List[str], year: str, title: str = "") -> str:
    """
    生成 BibTeX citation key

    格式: first_author_lastname + year + first_word
    例如: hahn2025coevolution

    Args:
        authors: 作者列表
        year: 年份
        title: 标题（可选，用于增加唯一性）

    Returns:
        citation key
    """
    if not authors:
        return f"unknown{year}" if year else "unknown"

    # 提取第一作者的姓氏
    first_author = authors[0]
    # 处理各种格式： "John Doe", "Doe, John", "JOHN DOE" 等
    if "," in first_author:
        # "Doe, John" -> "Doe"
        last_name = first_author.split(",")[0].strip()
    else:
        # "John Doe" -> "Doe"
        parts = first_author.strip().split()
        last_name = parts[-1] if parts else ""

    # 清理姓氏（移除空格、点号等特殊字符）
    last_name = re.sub(r'[^a-zA-Z0-9]', '', last_name).lower()

    # 年份
    year_part = year if year else ""

    # 如果有标题，提取第一个词（可选，增加唯一性）
    title_part = ""
    if title:
        # 提取第一个有意义的词（忽略常见的冠词）
        words = re.findall(r'\b[a-zA-Z]{3,}\b', title)
        if words:
            title_part = words[0].lower()

    # 组合 key
    key_parts = [p for p in [last_name, year_part, title_part] if p]
    return "".join(key_parts) if key_parts else "unknown"


def article_to_bibtex(article) -> str:
    """
    将论文转换为 BibTeX 格式

    优先级：
    1. 如果有 DOI，从 CrossRef 获取完整 BibTeX（跳过 arXiv）
    2. 否则，使用本地生成逻辑
    """
    # 策略1：如果有 DOI，尝试从 CrossRef 获取完整 BibTeX
    if hasattr(article, 'doi') and article.doi:
        crossref_bibtex = get_bibtex_from_crossref(article.doi)
        if crossref_bibtex:
            return crossref_bibtex

    # 策略2：本地生成 BibTeX（回退方案）
    authors = " and ".join(article.authors) if hasattr(article, 'authors') and article.authors else ""
    journal = article.journal if hasattr(article, 'journal') and article.journal else ""
    year = article.year if hasattr(article, 'year') and article.year else ""
    title = article.title if hasattr(article, 'title') and article.title else ""
    url = article.url if hasattr(article, 'url') and article.url else ""

    # 生成 citation key
    citation_key = generate_citation_key(
        article.authors if hasattr(article, 'authors') else [],
        year,
        title
    )

    # 构建 BibTeX
    bibtex_lines = [
        f"@article{{{citation_key},",
        f"  author = {{{authors}}},",
        f"  title = {{{title}}},",
    ]

    if journal:
        bibtex_lines.append(f"  journal = {{{journal}}},")

    if year:
        bibtex_lines.append(f"  year = {{{year}}},")

    if url:
        bibtex_lines.append(f"  url = {{{url}}},")

    # 闭合
    bibtex_lines[-1] = bibtex_lines[-1].rstrip(",")  # 移除最后一个逗号
    bibtex_lines.append("}")

    return "\n".join(bibtex_lines)


def article_to_result_dict(article, source: str) -> Dict[str, Any]:
    """
    将 Article 对象转换为目标格式的字典（统一格式）

    统一格式：
    - authors 在顶层（列表格式）
    - year 在顶层
    - bibtex 在顶层
    - detail 仅包含 abstract 和 keywords

    :param article: Article 对象
    :param source: 数据来源
    :return: 符合格式的字典
    """
    result = {
        "title": article.title,
        "url": article.url,
        "journal": article.journal
    }

    # authors 在顶层（统一格式）
    if hasattr(article, 'authors') and article.authors:
        result["authors"] = list(article.authors)

    # year 在顶层（统一格式）
    if hasattr(article, 'year') and article.year:
        result["year"] = article.year

    # doi 在顶层（如果有）
    if hasattr(article, 'doi') and article.doi:
        result["doi"] = article.doi

    # bibtex 在顶层（统一格式）
    result["bibtex"] = article_to_bibtex(article)

    # detail 仅包含 abstract 和 keywords（统一格式）
    detail = {}
    if hasattr(article, 'abstract') and article.abstract:
        detail["abstract"] = article.abstract
    if hasattr(article, 'keywords') and article.keywords:
        detail["keywords"] = list(article.keywords)

    if detail:
        result["detail"] = detail

    # 添加期刊分区信息（如果有）
    if hasattr(article, 'journal_ranking') and article.journal_ranking:
        result["journal_ranking"] = article.journal_ranking

    return result


def search_semantic_scholar(
    expression: str,
    query: Optional[str] = None,
    year: Optional[str] = None,
    venue: Optional[List[str]] = None,
    fields_of_study: Optional[List[str]] = None,
    min_citation_count: Optional[int] = None,
    max_results: int = 100,
    enable_ranking: bool = True,
    use_proxy: bool = True
) -> List[Dict[str, Any]]:
    """
    搜索 Semantic Scholar

    :param expression: 检索表达式（用于记录）
    :param query: 搜索查询字符串（如果为 None，则使用 expression）
    :param year: 年份范围
    :param venue: 期刊/会议列表
    :param fields_of_study: 研究领域列表
    :param min_citation_count: 最小引用数
    :param max_results: 最大结果数
    :param enable_ranking: 是否启用期刊分区查询
    :param use_proxy: 是否使用代理（默认 True）
    :return: 结果字典列表
    """
    if query is None:
        query = expression

    print(f"\n=== 搜索 Semantic Scholar ===")
    print(f"  查询: {query}")
    if year:
        print(f"  年份: {year}")
    if max_results:
        print(f"  最大结果: {max_results}")
    if enable_ranking:
        print(f"  期刊分区查询: 已启用")
    if use_proxy:
        print(f"  代理: 已启用")

    try:
        searcher = SemanticScholarSearcher(enable_ranking=enable_ranking, use_proxy=use_proxy)
        articles = searcher.search(
            query=query,
            year=year,
            venue=venue,
            fields_of_study=fields_of_study,
            min_citation_count=min_citation_count,
            limit=100,
            max_results=max_results
        )
        return [article_to_result_dict(a, "s2") for a in articles]
    except Exception as e:
        print(f"  Semantic Scholar 搜索失败: {e}")
        return []


def main():
    parser = argparse.ArgumentParser(
        description="学术论文搜索工具 - Semantic Scholar",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 基础搜索
  python search_papers.py -s "artificial intelligence" -o results.yaml

  # 高级搜索
  python search_papers.py \\
    -s "machine learning" \\
    --year 2020-2024 \\
    --max-results 50 \\
    -o results.yaml
        """
    )

    # 基本参数
    parser.add_argument('-o', '--output', required=False,
                       help="输出 YAML 文件路径（默认: results/s2_<查询>.yaml）")

    # Semantic Scholar 参数
    parser.add_argument('-s', '--s2-query', help="Semantic Scholar 查询字符串")
    parser.add_argument('--year', help="年份范围（如 2020-2024）")
    parser.add_argument('--venue', nargs='+', help="期刊/会议列表")
    parser.add_argument('--field', nargs='+', help="研究领域列表")
    parser.add_argument('--min-citation', type=int, help="最小引用数")
    parser.add_argument('--max-results', type=int, default=100, help="最大结果数（默认: 100）")
    parser.add_argument('--no-ranking', action='store_true', help="禁用期刊分区查询")
    parser.add_argument('--no-proxy', action='store_true', help="禁用代理（默认启用代理）")

    args = parser.parse_args()

    # 确保指定了搜索查询
    if not args.s2_query:
        parser.error("必须指定搜索查询: -s/--s2-query")

    # 设置默认输出路径
    if not args.output:
        # 生成安全的文件名
        import re
        safe_query = re.sub(r'[^\w\s-]', '', args.s2_query)[:30]
        safe_query = re.sub(r'[-\s]+', '_', safe_query.strip())
        default_output = Path(__file__).parent / "results" / f"s2_{safe_query}.yaml"
        args.output = str(default_output)

    # 构建搜索表达式列表
    search_expressions = []

    # Semantic Scholar 搜索
    expression = args.s2_query
    execution_time = datetime.now().isoformat()

    s2_articles = search_semantic_scholar(
        expression=expression,
        query=args.s2_query,
        year=args.year,
        venue=args.venue,
        fields_of_study=args.field,
        min_citation_count=args.min_citation,
        max_results=args.max_results,
        enable_ranking=not args.no_ranking,
        use_proxy=not args.no_proxy
    )

    search_expressions.append({
        "source": "semanticscholar",
        "expression": expression,
        "execution_time": execution_time,
        "total": len(s2_articles),
        "articles": s2_articles
    })

    # 保存结果
    output_data = {
        "search_expressions": search_expressions,
        "metadata": {
            "generated_at": datetime.now().isoformat(),
            "total_searches": len(search_expressions),
            "total_articles": sum(s["total"] for s in search_expressions)
        }
    }

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        yaml.dump(output_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

    print(f"\n=== 完成 ===")
    print(f"  总搜索次数: {len(search_expressions)}")
    print(f"  总论文数: {output_data['metadata']['total_articles']}")
    print(f"  结果已保存到: {output_path}")


if __name__ == '__main__':
    main()
