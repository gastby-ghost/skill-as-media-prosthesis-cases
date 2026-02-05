#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级搜索结果解析器 - 解析搜索结果列表页
"""

from typing import Dict, Any, List, Optional
import lxml.html
from dataclasses import dataclass
from src.utils.logger import get_logger

logger = get_logger()


@dataclass
class ArticleListItem:
    """搜索结果列表项"""
    title: str = ""
    detail_page_url: str = ""  # 文章详情页URL
    authors: List[str] = None
    journal: str = ""
    journal_url: str = ""
    year: str = ""
    date: str = ""

    def __post_init__(self):
        if self.authors is None:
            self.authors = []


class AdvancedSearchParser:
    """
    高级搜索结果解析器

    解析CNKI专业检索的结果列表页，提取文章URL和基本信息
    """

    # XPath patterns
    RESULT_TABLE = "//table[@class='result-table-list']"
    ARTICLE_ROWS = f"{RESULT_TABLE}//tr[td[@class='name']]"

    def __init__(self):
        """初始化解析器"""
        pass

    def has_results(self, html: str) -> bool:
        """
        检查是否有搜索结果

        Args:
            html: 搜索结果页面的HTML内容

        Returns:
            是否有结果
        """
        try:
            tree = lxml.html.fromstring(html)
            rows = tree.xpath(self.ARTICLE_ROWS)
            return len(rows) > 0
        except Exception as e:
            logger.error(f"检查搜索结果失败: {e}")
            return False

    def get_total_count(self, html: str) -> int:
        """
        获取搜索结果总数

        Args:
            html: 搜索结果页面的HTML内容

        Returns:
            结果总数
        """
        try:
            tree = lxml.html.fromstring(html)

            # 尝试多种可能的总数定位方式
            # 方式1: 从页面标题栏
            count_elem = tree.xpath("//span[@class='count']/text()")
            if count_elem:
                count_text = count_elem[0].strip()
                # 提取数字
                import re
                match = re.search(r'(\d+)', count_text.replace(',', ''))
                if match:
                    return int(match.group(1))

            # 方式2: 从pager元素
            pager_elem = tree.xpath("//div[@class='pagerBox']//text()")
            for text in pager_elem:
                if '共' in text and '条' in text:
                    import re
                    match = re.search(r'(\d+)', text.replace(',', ''))
                    if match:
                        return int(match.group(1))

            return 0

        except Exception as e:
            logger.error(f"获取结果总数失败: {e}")
            return 0

    def parse_article_urls(self, html: str, limit: int = 50) -> List[ArticleListItem]:
        """
        解析搜索结果列表，提取文章URL

        Args:
            html: 搜索结果页面的HTML内容
            limit: 最多提取的数量

        Returns:
            文章列表项列表
        """
        try:
            tree = lxml.html.fromstring(html)

            articles = []

            # 获取所有文章行
            rows = tree.xpath(self.ARTICLE_ROWS)[:limit]

            logger.info(f"解析搜索结果，找到 {len(rows)} 篇文章")

            # 调试：检查是否有链接元素
            all_links = tree.xpath("//a[@class='fz14']")
            logger.debug(f"页面中的 fz14 链接数量: {len(all_links)}")
            if len(all_links) > 0 and len(all_links) < 10:
                for i, link in enumerate(all_links[:3]):
                    href = link.get('href', '')
                    text = link.text_content()[:50] if link.text_content() else ''
                    logger.debug(f"  链接{i+1}: href='{href[:80]}', text='{text}'")

            for row in rows:
                article = self._parse_article_row(row)
                if article and article.detail_page_url:
                    articles.append(article)

            # 如果解析出的文章数远小于找到的行数，记录警告
            if len(rows) > 0 and len(articles) == 0:
                logger.warning(f"找到 {len(rows)} 行但提取了 0 个URL，可能是页面加载不完整或HTML结构变化")

            logger.debug(f"成功解析 {len(articles)} 篇文章URL")
            return articles

        except Exception as e:
            logger.error(f"解析文章URL失败: {e}")
            return []

    def _parse_article_row(self, row) -> Optional[ArticleListItem]:
        """
        解析单行文章信息

        Args:
            row: lxml行元素

        Returns:
            ArticleListItem对象
        """
        try:
            article = ArticleListItem()

            # 提取标题和URL
            title_elems = row.xpath(".//a[@class='fz14']")
            if title_elems:
                title_elem = title_elems[0]
                # 使用 text_content() 获取完整标题（包括子元素的文本）
                article.title = title_elem.text_content().strip() if title_elem is not None else ""
                article.detail_page_url = title_elem.get('href', '').strip()

                # 调试：记录URL提取情况
                if not article.detail_page_url:
                    logger.debug(f"标题元素存在但URL为空: title='{article.title}', href='{title_elem.get('href', 'missing')}'")

            # 提取作者
            author_elems = row.xpath(".//td[@class='author']//a/text()")
            if author_elems:
                article.authors = [a.strip() for a in author_elems if a.strip()]

            # 提取期刊和URL
            journal_elems = row.xpath(".//td[@class='source']//a")
            if journal_elems:
                journal_elem = journal_elems[0]
                article.journal = journal_elem.text.strip() if journal_elem.text else ""
                article.journal_url = journal_elem.get('href', '').strip()

            # 提取日期和年份
            date_elems = row.xpath(".//td[@class='date']/text()")
            if date_elems:
                article.date = date_elems[0].strip()
                # 尝试提取年份
                import re
                year_match = re.search(r'(\d{4})', article.date)
                if year_match:
                    article.year = year_match.group(1)

            return article if article.detail_page_url else None

        except Exception as e:
            logger.debug(f"解析文章行失败: {e}")
            return None

    def parse_from_page_content(self, page_content: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        从页面内容解析文章信息（返回字典格式，便于后续处理）

        Args:
            page_content: 页面HTML内容
            limit: 最多提取的数量

        Returns:
            文章信息字典列表
        """
        articles = self.parse_article_urls(page_content, limit)

        return [
            {
                'title': article.title,
                'url': article.detail_page_url,
                'authors': article.authors,
                'journal': article.journal,
                'year': article.year  # 添加年份信息
            }
            for article in articles
        ]
