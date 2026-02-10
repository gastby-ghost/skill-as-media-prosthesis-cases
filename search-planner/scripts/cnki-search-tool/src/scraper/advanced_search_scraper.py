#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级搜索爬虫 - 执行专业检索表达式并提取文章详情
"""

import asyncio
from typing import Dict, Any, List, Optional
from playwright.async_api import Page, BrowserContext
from src.browser.browser_manager import BrowserManager
from src.browser.page_pool import PagePool
from src.auth.auth_manager_facade import UnifiedAuthManager
from src.parser.advanced_search_parser import AdvancedSearchParser
from src.parser.article_detail_parser import ArticleDetailParser
from src.parser.citation_converter import CitationConverter
from src.storage.yaml_storage import YAMLStorage
from src.utils.logger import get_logger
from datetime import datetime

logger = get_logger()


class AdvancedSearchScraper:
    """
    CNKI高级搜索爬虫

    功能:
    - 执行专业检索表达式 (如: TI='人工智能' AND KY='深度学习')
    - 提取搜索结果列表
    - 并发爬取文章详情
    - 导出为YAML格式
    """

    # URL常量
    HOMEPAGE_URL = "https://www.cnki.net/"
    ADVANCED_SEARCH_URL = "https://kns.cnki.net/starter/advanced?rt=crossdb&rc=CJFQ,CDMD,CIPD,CCND,CISD,SNAD,BDZK,CCJD,CCVD,CJFN"

    # XPath/CSS选择器
    HIGH_SEARCH_BTN = "#highSearch"
    MAJOR_SEARCH_TAB = "//li[@name='majorSearch']"
    TEXTAREA_INPUT = "//textarea[contains(@class, 'majorSearch')]"
    SEARCH_BUTTON = "//input[@class='btn-search']"
    RESULT_TABLE = "table.result-table-list"
    CHINESE_CORE_FILTER = "label:has-text('中文核心') input[type='checkbox']"

    def __init__(
        self,
        headless: bool = False,
        pool_size: int = 5,
        articles_per_expression: int = 5,
        output_file: str = "advanced_search_results.yaml"
    ):
        """
        初始化爬虫

        Args:
            headless: 是否使用无头模式
            pool_size: 并发页面池大小
            articles_per_expression: 每个表达式提取的文章数量
            output_file: 输出YAML文件
        """
        self.headless = headless
        self.pool_size = pool_size
        self.articles_per_expression = articles_per_expression
        self.output_file = output_file

        # 核心组件
        self.browser_manager = BrowserManager(headless=headless)
        self.auth_manager = UnifiedAuthManager()
        self.search_parser = AdvancedSearchParser()
        self.detail_parser = ArticleDetailParser()
        self.citation_converter = CitationConverter()
        self.storage = YAMLStorage(output_file)

        # 运行时状态
        self.context: Optional[BrowserContext] = None
        self.page_pool: Optional[PagePool] = None
        self._initialized = False

    async def start(self):
        """启动浏览器和页面池"""
        if self._initialized:
            return

        logger.info("启动高级搜索爬虫...")
        await self.browser_manager.start()
        self.context = await self.browser_manager.get_context()

        # 创建页面池
        self.page_pool = PagePool(
            self.context,
            pool_size=self.pool_size,
            request_delay=0.5
        )

        self._initialized = True
        logger.info(f"爬虫已启动，池大小: {self.pool_size}")

    async def close(self):
        """关闭资源"""
        if self.page_pool:
            await self.page_pool.close_all()
        await self.browser_manager.close()
        self._initialized = False
        logger.info("爬虫已关闭")

    async def execute_search_expression(self, expression: str) -> Dict[str, Any]:
        """
        执行单个搜索表达式

        Args:
            expression: 专业检索表达式 (如: TI='人工智能' AND KY='深度学习')

        Returns:
            搜索结果字典
        """
        if not self._initialized:
            await self.start()

        logger.info(f"执行搜索表达式: {expression}")
        result = {
            'expression': expression,
            'execution_time': datetime.now().isoformat(),
            'articles': [],
            'error': None
        }

        page = None
        try:
            # 获取一个新页面
            page = await self.context.new_page()

            # 1. 导航到高级搜索页面
            await self._navigate_to_advanced_search(page)

            # 2. 切换到专业检索模式
            await self._switch_to_professional_mode(page)

            # 3. 输入搜索表达式
            await self._input_search_expression(page, expression)

            # 4. 执行搜索
            await self._execute_search(page)

            # 5. 等待搜索结果完全加载（初始结果）
            await page.wait_for_selector(self.RESULT_TABLE, timeout=15000)
            await asyncio.sleep(1)  # 等待页面稳定

            # 6. 智能勾选来源筛选（在结果列表页面上，按优先级选择）
            filter_applied = await self._check_chinese_core_filter(page, self.articles_per_expression)

            # 7. 等待筛选后的结果重新加载
            if filter_applied:
                # 等待结果表格重新加载
                await asyncio.sleep(1)
                # 确保文章链接出现
                await page.wait_for_selector("a.fz14", timeout=10000)
                logger.info("来源筛选已应用，等待结果更新...")
            else:
                # 如果没有应用筛选，仍然需要等待文章链接出现
                await page.wait_for_selector("a.fz14", timeout=10000)

            await asyncio.sleep(2)  # 额外等待确保完全加载

            # 8. 获取搜索结果页面内容
            html_content = await page.content()
            logger.debug(f"获取的HTML内容长度: {len(html_content)} 字符")

            # 9. 检查是否有结果
            if not self.search_parser.has_results(html_content):
                logger.warning(f"搜索表达式 '{expression}' 没有找到结果")
                result['total_found'] = 0
                result['scraped_count'] = 0
                return result

            # 10. 获取结果总数
            total_found = self.search_parser.get_total_count(html_content)
            result['total_found'] = total_found
            logger.info(f"找到 {total_found} 篇文章")

            # 11. 解析文章URL
            article_urls = self.search_parser.parse_from_page_content(
                html_content,
                limit=self.articles_per_expression
            )
            logger.info(f"提取 {len(article_urls)} 篇文章URL")

            # 11.5 在搜索结果页点击引用按钮，获取完整的 GB/T 7714 引用
            article_urls = await self._extract_citations_from_results_page(page, article_urls)

            # 12. 并发爬取文章详情
            articles = await self._scrape_articles_concurrent(article_urls)

            result['articles'] = articles
            result['scraped_count'] = len(articles)
            logger.info(f"成功爬取 {len(articles)}/{len(article_urls)} 篇文章")

            return result

        except Exception as e:
            logger.error(f"执行搜索表达式失败 [{expression}]: {e}")
            result['error'] = str(e)
            return result

        finally:
            if page:
                await page.close()

    async def execute_multiple_expressions(
        self,
        expressions: List[str]
    ) -> List[Dict[str, Any]]:
        """
        执行多个搜索表达式（顺序执行，避免会话冲突）

        Args:
            expressions: 搜索表达式列表

        Returns:
            搜索结果列表
        """
        if not self._initialized:
            await self.start()

        results = []
        total = len(expressions)

        logger.info(f"开始执行 {total} 个搜索表达式...")

        for i, expression in enumerate(expressions, 1):
            logger.info(f"处理表达式 {i}/{total}: {expression}")

            result = await self.execute_search_expression(expression)
            results.append(result)

            # 在表达式之间添加延迟，避免频繁请求
            if i < total:
                delay = 2
                logger.info(f"等待 {delay} 秒后处理下一个表达式...")
                await asyncio.sleep(delay)

        return results

    async def _navigate_to_advanced_search(self, page: Page):
        """导航到高级搜索页面"""
        try:
            # 直接导航到高级搜索页面（避免处理新标签页）
            await page.goto(self.ADVANCED_SEARCH_URL, timeout=30000)
            await page.wait_for_load_state("domcontentloaded")

            # 检查反爬
            await self._handle_auth_check(page, "advanced_search_page")

            logger.debug("已导航到高级搜索页面")

        except Exception as e:
            logger.error(f"导航到高级搜索页面失败: {e}")
            raise

    async def _switch_to_professional_mode(self, page: Page):
        """切换到专业检索模式"""
        try:
            # 点击"专业检索"标签
            await page.click(self.MAJOR_SEARCH_TAB)
            logger.debug("已切换到专业检索模式")

            # 等待textarea出现
            await page.wait_for_selector(self.TEXTAREA_INPUT, timeout=5000)
            await asyncio.sleep(0.5)

        except Exception as e:
            logger.error(f"切换到专业检索模式失败: {e}")
            raise

    async def _input_search_expression(self, page: Page, expression: str):
        """输入搜索表达式"""
        try:
            # 先清空textarea
            await page.fill(self.TEXTAREA_INPUT, "")
            # 输入表达式
            await page.fill(self.TEXTAREA_INPUT, expression)
            logger.debug(f"已输入表达式: {expression[:50]}...")

        except Exception as e:
            logger.error(f"输入搜索表达式失败: {e}")
            raise

    async def _execute_search(self, page: Page):
        """执行搜索"""
        try:
            # 点击检索按钮
            await page.click(self.SEARCH_BUTTON)
            logger.debug("已点击检索按钮")

            # 等待加载
            await page.wait_for_load_state("domcontentloaded")

            # 检查反爬
            await self._handle_auth_check(page, "search")

        except Exception as e:
            logger.error(f"执行搜索失败: {e}")
            raise

    async def _check_chinese_core_filter(self, page: Page, required_count: int = 5) -> bool:
        """
        智能勾选来源筛选（按优先级选择）

        优先级：AMI > CSSCI > 北大核心
        规则：
        1. 按优先级选择，只要满足所需数量就勾选
        2. 如果高级别选项数量不足，尝试次优选项
        3. 至少勾选一个"北大核心"（保底选项）

        Args:
            page: Playwright页面对象
            required_count: 需要的文章数量（默认为5）

        Returns:
            bool: 是否成功应用了筛选（如果无筛选框则返回False）
        """
        # 来源优先级配置（value值对应CNKI的筛选选项）
        SOURCE_PRIORITY = [
            {'value': 'P13', 'name': 'AMI', 'priority': 1},
            {'value': 'P0209', 'name': 'CSSCI', 'priority': 2},
            {'value': 'P01', 'name': '北大核心', 'priority': 3, 'is_fallback': True},  # 保底选项
            {'value': 'P0210', 'name': 'CSCD', 'priority': 4},
            {'value': 'P12', 'name': 'WJCI', 'priority': 5},
        ]

        try:
            # 等待来源类别筛选框加载（可能是折叠的，也可能不存在）
            logger.debug("检查是否存在来源类别筛选框...")
            found_filter = False

            try:
                # 方法1: 等待折叠的来源类别（带groupid="LYBSM"的dl元素）
                await page.wait_for_selector('dl[groupid="LYBSM"]', timeout=3000)
                logger.debug("找到来源类别区域（可能是折叠的）")
                found_filter = True
            except Exception:
                # 方法2: 尝试等待dt标题
                try:
                    await page.wait_for_selector('dt[groupid="LYBSM"]', timeout=3000)
                    logger.debug("找到来源类别标题")
                    found_filter = True
                except Exception:
                    logger.info("未找到来源类别筛选框，可能检索结果较少或无类别选项")
                    return False

            # 点击展开来源类别（必须成功）
            category_dt = page.locator('dt[groupid="LYBSM"]').first
            if await category_dt.count() > 0:
                logger.info("展开来源类别...")

                # 点击箭头图标
                try:
                    arrow_icon = category_dt.locator('.icon-arrow').first
                    if await arrow_icon.count() > 0:
                        await arrow_icon.click()
                        logger.debug("点击箭头图标")
                except:
                    await category_dt.click()
                    logger.debug("点击dt标题")

                # 等待dd展开（变为可见）
                await asyncio.sleep(1.0)

            # 直接用XPath获取所有来源checkbox
            source_checkboxes = await page.locator('//dd[@field="LYBSM"]//input[@type="checkbox"]').all()

            logger.info(f"找到 {len(source_checkboxes)} 个来源checkbox")

            if not source_checkboxes:
                raise Exception("未找到任何来源筛选checkbox")

            # 解析每个来源的信息
            available_sources = []
            for i, checkbox in enumerate(source_checkboxes):
                try:
                    # 获取checkbox的属性
                    value = await checkbox.get_attribute('value')
                    text = await checkbox.get_attribute('text')  # 中文名称
                    title = await checkbox.get_attribute('title')

                    # 通过JavaScript获取兄弟元素的内容
                    source_info = await checkbox.evaluate('''el => {
                        // 找到父级li元素
                        const li = el.closest('li');
                        if (!li) return null;

                        // 获取<a>标签的文本
                        const link = li.querySelector('a');
                        const name = link ? link.textContent.trim() : '';

                        // 获取<span>标签的数量
                        const span = li.querySelector('span');
                        let count = 0;
                        if (span) {
                            const text = span.textContent.trim();
                            const match = text.match(/\\((\\d+)\\)/);
                            if (match) count = parseInt(match[1]);
                        }

                        return { name, count };
                    }''')

                    if source_info and value:
                        available_sources.append({
                            'checkbox': checkbox,
                            'value': value,
                            'name': source_info['name'],
                            'count': source_info['count']
                        })
                        logger.debug(f"  来源 {i+1}: {source_info['name']} (value={value}, count={source_info['count']})")

                except Exception as e:
                    logger.debug(f"解析来源checkbox {i} 失败: {e}")
                    continue

            if not available_sources:
                raise Exception("未能解析任何来源筛选选项")

            # 按优先级排序可用的来源
            prioritized_sources = []
            for source_config in SOURCE_PRIORITY:
                for available in available_sources:
                    if available['value'] == source_config['value']:
                        # 添加优先级信息
                        available.update(source_config)
                        prioritized_sources.append(available)
                        break

            logger.info(f"找到 {len(prioritized_sources)} 个来源选项:")
            for source in prioritized_sources:
                fallback_mark = " [保底]" if source.get('is_fallback') else ""
                logger.info(f"  - {source['name']}: {source['count']} 篇 (优先级: {source['priority']}{fallback_mark})")

            # 智能选择：按优先级找到第一个满足数量要求的
            selected_source = None
            for source in prioritized_sources:
                if source['count'] >= required_count:
                    selected_source = source
                    logger.info(f"✓ 选择 {source['name']} (数量: {source['count']} >= {required_count})")
                    break
                elif source.get('is_fallback'):
                    # 保底选项：即使数量不够也要勾选
                    selected_source = source
                    logger.info(f"✓ 选择保底选项 {source['name']} (数量: {source['count']} < {required_count})")
                    break

            if not selected_source:
                # 如果没有选择任何来源（包括保底），选择第一个可用的
                selected_source = prioritized_sources[0]
                logger.warning(f"⚠ 所有来源数量均不足，选择第一个可用: {selected_source['name']}")

            # 勾选选中的来源
            checkbox = selected_source['checkbox']
            is_checked = await checkbox.is_checked()

            if not is_checked:
                # checkbox可能不可见（hidden），用JavaScript直接设置checked属性
                logger.debug(f"使用JavaScript勾选 {selected_source['name']}...")

                # 方法1: 用JavaScript直接点击
                try:
                    await checkbox.evaluate('el => el.click()')
                    await asyncio.sleep(0.3)
                except Exception as e:
                    logger.debug(f"JavaScript点击失败: {e}")

                    # 方法2: 直接设置checked属性
                    await checkbox.evaluate('el => el.checked = true')
                    await asyncio.sleep(0.3)

                # 验证勾选
                is_checked_after = await checkbox.is_checked()
                if not is_checked_after:
                    raise Exception(f"勾选{selected_source['name']}后验证失败")

            logger.info(f"✓ 成功勾选来源筛选: {selected_source['name']} (优先级: {selected_source['priority']})")
            return True

        except Exception as e:
            error_msg = f"智能来源筛选失败: {e}"
            logger.error(error_msg)
            raise Exception(error_msg)

    async def _scrape_articles_concurrent(
        self,
        article_urls: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        并发爬取文章详情

        Args:
            article_urls: 文章URL信息列表

        Returns:
            文章详情列表
        """
        if not article_urls:
            return []

        # 提取URL列表
        urls = [a['url'] for a in article_urls]

        # 使用页面池并发爬取
        results = await self.page_pool.search_batch(
            queries=urls,
            search_func=self._scrape_article_detail,
            batch_size=10,
            show_progress=True
        )

        # 合并基本信息和详情
        articles = []
        for i, result in enumerate(results):
            if result and not result.get('error'):
                basic_info = article_urls[i]

                # 优先使用从搜索结果页提取的 GB/T 7714 引用
                if 'gbt7714' in basic_info and basic_info['gbt7714']:
                    # 使用完整的 GB/T 7714 引用生成 bibtex（包含卷期页码）
                    result['bibtex'] = self.citation_converter.convert_to_bibtex(basic_info['gbt7714'])
                    logger.debug(f"使用搜索结果页的 GB/T 7714 引用生成 BibTeX")

                    # 同时解析 GB/T 7714 引用，提取完整的期刊信息到 detail 中
                    parsed = self.citation_converter._parse(basic_info['gbt7714'])
                    if parsed.volume and 'volume' not in result:
                        result['volume'] = parsed.volume
                    if parsed.number and 'number' not in result:
                        result['number'] = parsed.number
                    if parsed.pages and 'pages' not in result:
                        result['pages'] = parsed.pages
                    if parsed.year and 'year' not in result:
                        result['year'] = parsed.year
                elif 'bibtex' not in result or not result['bibtex']:
                    # 如果没有 GB/T 7714 引用，从元数据生成
                    detail_info = result

                    result['bibtex'] = self.citation_converter.create_bibtex_from_metadata(
                        title=detail_info.get('title') or basic_info.get('title', ''),
                        authors=detail_info.get('authors') or basic_info.get('authors', []),
                        journal=detail_info.get('journal') or basic_info.get('journal', ''),
                        year=detail_info.get('year') or basic_info.get('year', ''),
                        volume=detail_info.get('volume', ''),
                        number=detail_info.get('number', ''),
                        pages=detail_info.get('pages', ''),
                        doi=detail_info.get('doi', ''),
                        url=basic_info.get('url', '')
                    )

                # 合并列表信息和详情
                article = {
                    **basic_info,
                    'detail': result
                }
                articles.append(article)
            else:
                # 失败的情况，保留基本信息
                articles.append({
                    **article_urls[i],
                    'error': result.get('error', 'Unknown error') if result else 'No result'
                })

        return articles

    async def _scrape_article_detail(self, page: Page, url: str) -> Optional[Dict[str, Any]]:
        """
        爬取单篇文章详情（由页面池调用）

        Args:
            page: 页面对象（由池提供）
            url: 文章详情URL

        Returns:
            文章详情字典
        """
        try:
            # 反爬检查（导航前）
            await self._handle_auth_check(page, f"before_detail_{url[:30]}")

            # 导航到文章详情页
            await page.goto(url, timeout=30000)
            await page.wait_for_load_state("domcontentloaded")

            # 反爬检查（导航后）
            await self._handle_auth_check(page, f"after_detail_{url[:30]}")

            # 等待内容加载
            await asyncio.sleep(0.5)

            # 解析详情
            detail = await self.detail_parser.parse_from_page(page)

            return detail

        except Exception as e:
            logger.error(f"爬取文章详情失败 [{url[:50]}...]: {e}")
            return {'error': str(e)}

    async def _handle_auth_check(self, page: Page, context: str):
        """处理反爬验证"""
        try:
            from src.auth.auth_manager_facade import handle_verification_unified

            verification_result = await handle_verification_unified(
                page,
                context=context,
                scenario="default"
            )

            if verification_result.is_required and not verification_result.is_success:
                logger.warning(f"验证处理失败: {context}")

        except Exception as e:
            logger.debug(f"反爬检查异常（非关键）: {e}")

    async def _extract_citations_from_results_page(
        self,
        page: Page,
        article_urls: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        在搜索结果页点击引用按钮，获取完整的 GB/T 7714 引用

        Args:
            page: 搜索结果页的 Playwright 页面对象
            article_urls: 文章 URL 列表（从搜索结果解析）

        Returns:
            添加了 gbt7714 字段的文章 URL 列表
        """
        try:
            logger.info("开始在搜索结果页提取引用信息...")

            # 引用按钮选择器
            citation_button_selector = "a.icon-quote"

            # 获取所有引用按钮
            citation_buttons = page.locator(citation_button_selector)
            button_count = await citation_buttons.count()

            if button_count == 0:
                logger.warning("未找到引用按钮")
                return article_urls

            logger.debug(f"找到 {button_count} 个引用按钮")

            # 只处理前 N 个按钮（N = article_urls 的数量）
            num_to_process = min(button_count, len(article_urls))

            for i in range(num_to_process):
                try:
                    # 重新获取按钮引用（因为页面可能已变化）
                    button = page.locator(citation_button_selector).nth(i)

                    # 点击引用按钮
                    await button.click()
                    logger.debug(f"点击第 {i+1} 个引用按钮")

                    # 等待弹窗出现
                    await asyncio.sleep(0.5)

                    # 查找弹窗
                    dialog_selectors = [
                        'div.layui-layer-content',
                        'div[style*="display"]:has-text("GB/T 7714")',
                    ]

                    dialog_found = False
                    for dialog_selector in dialog_selectors:
                        try:
                            dialog = page.locator(dialog_selector).first
                            if await dialog.count() > 0:
                                # 获取弹窗内容
                                dialog_html = await dialog.inner_html()

                                # 解析 GB/T 7714 引用
                                from lxml import html as lxml_html
                                tree = lxml_html.fromstring(dialog_html)

                                # XPath for GB/T 7714-2015 format citation
                                gbt_elements = tree.xpath(
                                    "//td[contains(text(), 'GB/T 7714-2015 格式引文')]/following-sibling::td[@class='quote-r']/text()"
                                )

                                if gbt_elements:
                                    gbt_citation = gbt_elements[0].strip()
                                    # 将 GB/T 7714 引用添加到对应的文章信息中
                                    article_urls[i]['gbt7714'] = gbt_citation
                                    logger.debug(f"成功提取第 {i+1} 篇文章的 GB/T 7714 引用: {gbt_citation[:50]}...")
                                    dialog_found = True
                                    break
                        except Exception as e:
                            logger.debug(f"弹窗选择器 {dialog_selector} 失败: {e}")
                            continue

                    if not dialog_found:
                        logger.debug(f"第 {i+1} 个引用弹窗未找到 GB/T 7714 引用")

                    # 关闭弹窗
                    try:
                        close_button_selectors = [
                            'a.layui-layer-close',
                            'button:has-text("关闭")',
                            '.close',
                        ]
                        for close_selector in close_button_selectors:
                            try:
                                close_btn = page.locator(close_selector).first
                                if await close_btn.count() > 0:
                                    await close_btn.click()
                                    await asyncio.sleep(0.2)
                                    break
                            except:
                                continue
                    except Exception as e:
                        logger.debug(f"关闭弹窗失败（非关键）: {e}")

                except Exception as e:
                    logger.warning(f"处理第 {i+1} 个引用按钮失败: {e}")
                    continue

            logger.info(f"成功提取 {sum(1 for a in article_urls if 'gbt7714' in a)} 个 GB/T 7714 引用")
            return article_urls

        except Exception as e:
            logger.error(f"提取引用信息失败: {e}")
            return article_urls

    def _timestamp(self) -> str:
        """获取当前时间戳"""
        return datetime.now().isoformat()

    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.close()
