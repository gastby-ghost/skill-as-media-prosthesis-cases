#!/usr/bin/env python3
"""
学术论文搜索工具
使用 Semantic Scholar API 检索论文
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

import yaml

# 添加本地模块路径
sys.path.insert(0, str(Path(__file__).parent))

from s2_searcher import SemanticScholarSearcher, Article as S2Article


def article_to_bibtex(article) -> str:
    """将论文转换为 BibTeX 格式"""
    authors = " and ".join(article.authors)
    journal = article.journal if hasattr(article, 'journal') and article.journal else ""
    year = article.year if hasattr(article, 'year') and article.year else ""
    title = article.title if hasattr(article, 'title') and article.title else ""
    url = article.url if hasattr(article, 'url') and article.url else ""

    bibtex = f"@article{{{{\\n  author = {{{authors}}},\\n  journal = {{{journal}}},\\n  year = {{{year}}},\\n  title = {{{title}}},\\n  url = {{{url}}},\\n}}"
    return bibtex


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
