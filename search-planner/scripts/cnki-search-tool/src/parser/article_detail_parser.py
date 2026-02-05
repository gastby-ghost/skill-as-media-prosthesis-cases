#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文章详情解析器 - 从文章详情页提取完整信息
Adapted from cnkiCrawl/src/core/article_detail_extractor.py
"""

from typing import Dict, Any, Optional
from playwright.async_api import Page
from lxml import html as lxml_html
import re
from src.utils.logger import get_logger
from src.parser.citation_converter import CitationConverter

logger = get_logger()


class ArticleDetailParser:
    """
    文章详情解析器

    从Playwright页面对象中提取文章详情信息
    """

    def __init__(self):
        """初始化解析器"""
        self.citation_converter = CitationConverter()

    async def parse_from_page(self, page: Page) -> Dict[str, Any]:
        """
        从Playwright页面对象解析文章详情

        Args:
            page: Playwright页面对象

        Returns:
            文章详情字典
        """
        try:
            # 展开完整摘要（如果被折叠）
            await self._expand_full_abstract(page)

            # 获取页面HTML内容
            html_content = await page.content()

            # 使用lxml解析HTML
            tree = lxml_html.fromstring(html_content)

            # 提取详情
            detail = self._extract_details(tree)

            logger.debug(f"解析文章详情成功: {detail.get('title', 'N/A')[:30]}...")
            return detail

        except Exception as e:
            logger.error(f"解析文章详情失败: {e}")
            return {
                'error': str(e)
            }

    def _extract_details(self, tree) -> Dict[str, Any]:
        """
        从lxml HTML树中提取详情信息

        Args:
            tree: lxml HTML树对象

        Returns:
            文章详情字典
        """
        detail = {}

        # 1. 提取标题
        title_elem = tree.xpath('//h2[@class="title"]/text()')
        if title_elem:
            detail['title'] = title_elem[0].strip()

        # 2. 提取摘要
        abstract_elem = tree.xpath('//span[@id="ChDivSummary"]/text()')
        if abstract_elem:
            detail['abstract'] = abstract_elem[0].strip()
        else:
            abstract_hidden = tree.xpath('//input[@id="abstract_text"]/@value')
            if abstract_hidden:
                detail['abstract'] = abstract_hidden[0].strip()

        # 3. 提取关键词
        keywords = []
        keyword_elems = tree.xpath('//p[@class="keywords"]/a/text()')
        for kw in keyword_elems:
            kw_clean = kw.strip().rstrip(';')
            if kw_clean:
                keywords.append(kw_clean)
        if keywords:
            detail['keywords'] = keywords

        # 3.1 提取作者信息
        authors = []
        # 尝试多种可能的作者位置选择器
        author_selectors = [
            '//div[@class="author"]/a/text()',  # 作者链接
            '//div[@class="authors"]/a/text()',  # 复数作者区域
            '//h3[@class="title"]/following-sibling::div[@class="author"]/a/text()',  # 标题下的作者
            '//span[@id="enAuthorName"]/text()',  # 英文作者名
        ]
        for selector in author_selectors:
            author_elems = tree.xpath(selector)
            if author_elems:
                for elem in author_elems:
                    author_name = elem.strip()
                    if author_name and author_name not in authors:
                        authors.append(author_name)
                if authors:  # 如果找到了作者，就不再尝试其他选择器
                    break

        # 如果上述方法都没有找到，尝试从其他位置提取
        if not authors:
            # 尝试从标题后的文本中提取作者
            author_text_elems = tree.xpath('//h2[@class="title"]/following::text()[normalize-space()]')
            if author_text_elems:
                # 收集所有文本，直到遇到期刊信息
                text_parts = []
                for text in author_text_elems[:10]:  # 只看前10个文本节点
                    text = text.strip()
                    if text and '期刊' not in text and 'DOI' not in text:
                        text_parts.append(text)
                    elif '期刊' in text:
                        break
                # 尝试解析作者（通常用分号、空格等分隔）
                if text_parts:
                    combined_text = ' '.join(text_parts)
                    # 使用常见的分隔符分割
                    potential_authors = re.split(r'[;；,，]\s*', combined_text)
                    for pa in potential_authors:
                        pa = pa.strip()
                        # 过滤掉太短或太长的文本，以及明显不是作者的文本
                        if 2 <= len(pa) <= 10 and not re.search(r'\d{4}', pa):
                            if pa not in authors:
                                authors.append(pa)

        if authors:
            detail['authors'] = authors

        # 4. 提取DOI
        doi_elem = tree.xpath('//span[@class="rowtit"][contains(text(),"DOI")]/following-sibling::p/text()')
        if doi_elem:
            detail['doi'] = doi_elem[0].strip()

        # 4.1 提取期刊信息（年、卷、期、页码）
        # CNKI 文章详情页的期刊信息通常在特定的位置
        # 格式示例: "2024, 45(1): 100-110"
        journal_info_elem = tree.xpath('//div[@class="docsource"]/text()')
        if journal_info_elem:
            journal_info = journal_info_elem[0].strip()
            # 提取年份
            year_match = re.search(r'(\d{4})', journal_info)
            if year_match:
                detail['year'] = year_match.group(1)
            # 提取卷和期: 45(1) 或 45, 1
            vol_issue_match = re.search(r'(\d+)\(?(\d+)\)?', journal_info)
            if vol_issue_match:
                detail['volume'] = vol_issue_match.group(1)
                detail['number'] = vol_issue_match.group(2)
            # 提取页码: 100-110
            pages_match = re.search(r'(\d+)[\-—~](\d+)', journal_info)
            if pages_match:
                detail['pages'] = f"{pages_match.group(1)}--{pages_match.group(2)}"

        # 备选方案：从其他位置提取期刊信息
        if 'year' not in detail:
            # 尝试从标题下的信息行提取
            year_elem = tree.xpath('//span[@class="year"]/text() | //div[@class="top-space"]/text()')
            if year_elem:
                year_text = ''.join(year_elem)
                year_match = re.search(r'(\d{4})', year_text)
                if year_match:
                    detail['year'] = year_match.group(1)

        # 5. 提取下载量
        download_elem = tree.xpath('//p[@class="total-inform"]/span[contains(text(),"下载")]/text()')
        if download_elem:
            detail['download_count'] = download_elem[0].replace('下载：', '').strip()

        return detail

    async def _expand_full_abstract(self, page: Page):
        """
        展开完整的摘要（如果被折叠）

        CNKI 论文详情页当摘要过长时会自动折叠，需要点击"更多"按钮
        该方法检测并点击"更多"按钮以获取完整摘要

        Args:
            page: Playwright页面对象
        """
        try:
            # 多种可能的"更多"按钮选择器
            more_button_selectors = [
                'a:has-text("更多")',  # 包含"更多"文本的链接
                'a:has-text("展开")',  # 包含"展开"文本的链接
                'span:has-text("更多")',  # 包含"更多"文本的span
                'button:has-text("更多")',  # 包含"更多"文本的按钮
                '#ChDivSummaryMore',  # 可能的ID
                'a[onclick*="abstract"]',  # onclick包含abstract的链接
            ]

            for selector in more_button_selectors:
                try:
                    # 检查元素是否存在且可见
                    more_button = page.locator(selector).first
                    if await more_button.count() > 0:
                        # 检查按钮是否可见
                        is_visible = await more_button.is_visible()
                        if is_visible:
                            logger.debug(f"找到摘要展开按钮: {selector}，点击展开")
                            await more_button.click()
                            # 等待内容展开
                            await page.wait_for_timeout(500)
                            return
                except Exception as e:
                    # 该选择器未找到元素或不可点击，继续尝试下一个
                    logger.debug(f"选择器 {selector} 未找到或不可点击: {e}")
                    continue

            # 如果没有找到"更多"按钮，说明摘要未被折叠，不需要处理
            logger.debug("未找到摘要展开按钮，摘要可能已完整显示")

        except Exception as e:
            # 展开摘要失败不影响整体解析，只记录日志
            logger.debug(f"展开摘要时出现异常（非关键错误）: {e}")
