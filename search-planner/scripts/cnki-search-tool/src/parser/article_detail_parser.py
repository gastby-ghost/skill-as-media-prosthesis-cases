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

        # 4. 提取DOI
        doi_elem = tree.xpath('//span[@class="rowtit"][contains(text(),"DOI")]/following-sibling::p/text()')
        if doi_elem:
            detail['doi'] = doi_elem[0].strip()

        # 5. 提取下载量
        download_elem = tree.xpath('//p[@class="total-inform"]/span[contains(text(),"下载")]/text()')
        if download_elem:
            detail['download_count'] = download_elem[0].replace('下载：', '').strip()

        # 6. 尝试提取 GB/T 7714 引用并转换为 bibtex
        bibtex = self._extract_and_convert_citation(tree)
        if bibtex:
            detail['bibtex'] = bibtex

        return detail

    def _extract_and_convert_citation(self, tree) -> Optional[str]:
        """
        从页面提取 GB/T 7714 引用并转换为 BibTeX

        Args:
            tree: lxml HTML树对象

        Returns:
            BibTeX 格式字符串，失败返回 None
        """
        try:
            # 尝试查找页面中的 GB/T 7714 引用
            # CNKI 文章详情页通常有引用导出区域
            gbt_elements = tree.xpath('//div[@id="exportDiv"]//text()')
            if gbt_elements:
                for text in gbt_elements:
                    text = text.strip()
                    # 查找 GB/T 7714 格式的引用（通常以 [序号] 开头）
                    if text and text.startswith('[') and 'J' in text:
                        try:
                            bibtex = self.citation_converter.convert_to_bibtex(text)
                            if bibtex and not bibtex.startswith('% Error'):
                                return bibtex
                        except Exception as e:
                            logger.debug(f"转换引用失败: {e}")
                            continue

            # 如果无法从页面提取引用，返回空字符串（不影响整体解析）
            return None

        except Exception as e:
            logger.debug(f"提取引用失败: {e}")
            return None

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
