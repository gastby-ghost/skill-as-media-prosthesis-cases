#!/usr/bin/env python3
"""
Semantic Scholar 搜索器
使用官方 semanticscholar Python 库
"""
import sys
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

# 设置路径以使用本地 semanticscholar 库（paper-search-tool 下的版本）
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'semanticscholar'))
# 添加当前目录以导入 proxy_manager
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from semanticscholar import SemanticScholar
from journal_ranker import get_journal_ranking
from proxy_manager import ProxyManager


@dataclass
class Article:
    """论文数据结构"""
    title: str
    url: str
    authors: List[str] = field(default_factory=list)  # 仅用于生成 BibTeX
    journal: str = ""
    year: str = ""
    abstract: str = ""
    keywords: List[str] = field(default_factory=list)
    venue: str = ""
    citation_count: int = 0
    paper_id: str = ""
    doi: str = ""  # DOI 号（用于从 CrossRef 获取完整 BibTeX）
    journal_ranking: Dict[str, Any] = field(default_factory=dict)
    arxiv_id: str = ""  # arXiv ID（用于版本匹配）
    version_mapping: Dict[str, str] = field(default_factory=dict)  # arXiv 与正式版本映射

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        result = {
            "title": self.title,
            "url": self.url,
            "journal": self.journal,
            "detail": {
                "abstract": self.abstract,
                "keywords": self.keywords,
                "venue": self.venue,
                "citation_count": self.citation_count,
                "year": self.year
            },
            "paper_id": self.paper_id
        }

        # 添加期刊分区信息（如果有）
        if self.journal_ranking:
            result["journal_ranking"] = self.journal_ranking

        # 添加 arXiv ID（如果有）
        if self.arxiv_id:
            result["arxiv_id"] = self.arxiv_id

        # 添加版本映射（如果有）
        if self.version_mapping:
            result["version_mapping"] = self.version_mapping

        return result


class SemanticScholarSearcher:
    """Semantic Scholar 搜索器"""

    API_URL = "https://api.semanticscholar.org"

    def __init__(self, api_key: Optional[str] = None, enable_ranking: bool = True, use_proxy: bool = True):
        """
        初始化 Semantic Scholar 搜索器

        :param api_key: 可选的 API 密钥（用于提高请求限制）
        :param enable_ranking: 是否启用期刊分区查询
        :param use_proxy: 是否使用代理（默认 True）
        """
        # 创建代理管理器（如果启用）
        proxy_manager = None
        if use_proxy:
            proxy_manager = ProxyManager(proxy_lifetime=300, max_failures=20)
            if proxy_manager.is_enabled:
                print(f"✓ 代理已启用")
            else:
                print(f"⚠ 代理未配置，将使用直连")

        self.sch = SemanticScholar(api_key=api_key, proxy_manager=proxy_manager)
        self.enable_ranking = enable_ranking
        self.proxy_manager = proxy_manager

    def search(
        self,
        query: str,
        year: Optional[str] = None,
        publication_types: Optional[List[str]] = None,
        venue: Optional[List[str]] = None,
        fields_of_study: Optional[List[str]] = None,
        min_citation_count: Optional[int] = None,
        limit: int = 100,
        max_results: int = 100
    ) -> List[Article]:
        """
        搜索论文

        :param query: 搜索查询字符串
        :param year: 年份范围（如 "2010-2020" 或 "2020"）
        :param publication_types: 发表类型列表
        :param venue: 期刊/会议列表
        :param fields_of_study: 研究领域列表
        :param min_citation_count: 最小引用数
        :param limit: 每次请求返回的最大结果数（最多 100）
        :param max_results: 总共要获取的最大结果数
        :return: 论文列表
        """
        # 定义要返回的字段
        fields = [
            'title',
            'authors',
            'abstract',
            'year',
            'venue',
            'url',
            'citationCount',
            'fieldsOfStudy',
            'paperId',
            'externalIds',
            'publicationDate',
            'journal'
        ]

        articles = []
        results = self.sch.search_paper(
            query=query,
            year=year,
            publication_types=publication_types,
            venue=venue,
            fields_of_study=fields_of_study,
            min_citation_count=min_citation_count,
            fields=fields,
            limit=limit
        )

        print(f"  总共找到 {results.total} 篇论文")

        # 获取所有结果（处理分页）
        total = 0
        for paper in results.items:
            if total >= max_results:
                break

            article = self._paper_to_article(paper)
            articles.append(article)
            total += 1

        return articles

    def get_paper(self, paper_id: str) -> Optional[Article]:
        """
        获取单篇论文的详细信息

        :param paper_id: 论文 ID（DOI, ArXivId, CorpusId 等）
        :return: 论文对象
        """
        fields = [
            'title',
            'authors',
            'abstract',
            'year',
            'venue',
            'url',
            'citationCount',
            'fieldsOfStudy',
            'paperId',
            'externalIds',
            'publicationDate',
            'journal',
            'keywords'
        ]

        try:
            paper = self.sch.get_paper(paper_id, fields=fields)
            return self._paper_to_article(paper)
        except Exception as e:
            print(f"    获取论文 {paper_id} 失败: {e}")
            return None

    def _paper_to_article(self, paper) -> Article:
        """将 Semantic Scholar 的 Paper 对象转换为 Article"""
        # 提取作者
        authors = []
        if hasattr(paper, 'authors') and paper.authors:
            authors = [a.name for a in paper.authors if hasattr(a, 'name')]

        # 提取关键词
        keywords = []
        if hasattr(paper, 'fieldsOfStudy') and paper.fieldsOfStudy:
            keywords = paper.fieldsOfStudy

        # 提取期刊信息
        journal = ""
        if hasattr(paper, 'journal') and paper.journal:
            if hasattr(paper.journal, 'name'):
                journal = paper.journal.name
        elif hasattr(paper, 'venue'):
            journal = paper.venue

        # 提取 URL
        url = ""
        if hasattr(paper, 'url') and paper.url:
            url = paper.url
        elif hasattr(paper, 'paperId'):
            url = f"https://www.semanticscholar.org/paper/{paper.paperId}"

        # 提取年份
        year = ""
        if hasattr(paper, 'year') and paper.year:
            year = str(paper.year)
        elif hasattr(paper, 'publicationDate') and paper.publicationDate:
            year = paper.publicationDate[:4]

        # 提取引用数
        citation_count = 0
        if hasattr(paper, 'citationCount'):
            citation_count = paper.citationCount

        # 提取摘要
        abstract = ""
        if hasattr(paper, 'abstract') and paper.abstract:
            abstract = paper.abstract

        # 提取 paperId
        paper_id = ""
        if hasattr(paper, 'paperId'):
            paper_id = paper.paperId

        # 提取 DOI（用于从 CrossRef 获取完整 BibTeX）
        doi = ""
        arxiv_id = ""
        version_mapping = {}
        if hasattr(paper, 'externalIds') and paper.externalIds:
            doi = paper.externalIds.get('DOI', '')
            arxiv_id = paper.externalIds.get('ArXiv', '')

            # 构建版本映射：arXiv 论文可能已正式发表
            if arxiv_id:
                if doi:
                    # 同时有 arXiv ID 和正式 DOI，说明已正式发表
                    version_mapping = {
                        'arxiv_id': arxiv_id,
                        'arxiv_doi': f'10.48550/arXiv.{arxiv_id}',
                        'official_doi': doi,
                        'status': 'published'
                    }
                else:
                    # 只有 arXiv ID，是预印本
                    version_mapping = {
                        'arxiv_id': arxiv_id,
                        'arxiv_doi': f'10.48550/arXiv.{arxiv_id}',
                        'status': 'preprint'
                    }

        # 查询期刊分区信息
        journal_ranking = {}
        if self.enable_ranking and journal:
            ranking = get_journal_ranking(journal)
            if ranking and (ranking.get('jcr') or ranking.get('cas')):
                journal_ranking = ranking

        return Article(
            title=paper.title if hasattr(paper, 'title') else "N/A",
            url=url,
            authors=authors,
            journal=journal,
            year=year,
            abstract=abstract,
            keywords=keywords,
            citation_count=citation_count,
            paper_id=paper_id,
            doi=doi,
            journal_ranking=journal_ranking,
            arxiv_id=arxiv_id,
            version_mapping=version_mapping
        )


def search_semantic_scholar(
    query: str,
    year: Optional[str] = None,
    venue: Optional[List[str]] = None,
    fields_of_study: Optional[List[str]] = None,
    min_citation_count: Optional[int] = None,
    limit: int = 100,
    max_results: int = 100,
    enable_ranking: bool = True,
    use_proxy: bool = True
) -> List[Article]:
    """
    搜索 Semantic Scholar 的便捷函数

    :param query: 搜索查询字符串
    :param year: 年份范围
    :param venue: 期刊/会议列表
    :param fields_of_study: 研究领域列表
    :param min_citation_count: 最小引用数
    :param limit: 每次请求返回的最大结果数
    :param max_results: 总共要获取的最大结果数
    :param enable_ranking: 是否启用期刊分区查询
    :param use_proxy: 是否使用代理（默认 True）
    :return: 论文列表
    """
    searcher = SemanticScholarSearcher(enable_ranking=enable_ranking, use_proxy=use_proxy)
    articles = searcher.search(
        query=query,
        year=year,
        venue=venue,
        fields_of_study=fields_of_study,
        min_citation_count=min_citation_count,
        limit=limit,
        max_results=max_results
    )
    return articles


if __name__ == '__main__':
    # 测试代码
    if len(sys.argv) < 2:
        print("用法: python s2_searcher.py <搜索查询>")
        print("示例: python s2_searcher.py 'artificial intelligence'")
        print("示例: python s2_searcher.py 'deep learning' --year 2020-2024")
        sys.exit(1)

    query = sys.argv[1]
    print(f"搜索 Semantic Scholar: {query}")

    articles = search_semantic_scholar(query, max_results=20)

    print(f"\n找到 {len(articles)} 篇论文")
    for i, article in enumerate(articles[:5], 1):
        print(f"\n论文 {i}:")
        print(f"  标题: {article.title}")
        print(f"  年份: {article.year}")
        print(f"  期刊: {article.journal}")
        if article.journal_ranking:
            print(f"  期刊分区信息:")
            if article.journal_ranking.get('jcr'):
                jcr = article.journal_ranking['jcr']
                print(f"    JCR影响因子: {jcr.get('impact_factor', 'N/A')}")
                print(f"    JCR分区: {jcr.get('quartile', 'N/A')}")
            if article.journal_ranking.get('cas'):
                cas = article.journal_ranking['cas']
                print(f"    中科院分区: {cas.get('main_category')} {cas.get('main_zone')}区")
        if article.abstract:
            print(f"  摘要: {article.abstract[:100]}...")
