import asyncio
import re
from typing import Dict, Any, Optional
from playwright.async_api import Page
from src.browser.browser_manager import BrowserManager
from src.browser.auth_handler import AuthHandler
from src.parser.search_page_parser import SearchPageParser, SearchResult
from src.parser.citation_converter import CitationConverter
from src.storage.json_storage import JSONStorage
from src.utils.logger import get_logger

logger = get_logger()


class CNKISearcher:
    """CNKI search and citation extraction"""

    SEARCH_URL = "https://www.cnki.net/"

    # Selectors
    SEARCH_INPUT = "input#txt_SearchText"
    SEARCH_BUTTON = "input.search-btn[value='检索']"
    RESULT_TABLE = "table.result-table-list"
    CITATION_BUTTON = "a.icon-quote"
    CITATION_DIALOG = "div.layui-layer-content"

    def __init__(self,
                 headless: bool = True,
                 output_file: str = "citations.json",
                 auto_solve_auth: bool = False):
        """
        Args:
            headless: Run browser in headless mode
            output_file: JSON file to store results
            auto_solve_auth: Auto-handle authentication
        """
        self.headless = headless
        self.output_file = output_file
        self.auto_solve_auth = auto_solve_auth

        self.browser_manager = BrowserManager(headless=headless)
        self.auth_handler = AuthHandler(auto_solve=auto_solve_auth)
        self.search_parser = SearchPageParser()
        self.citation_converter = CitationConverter()
        self.storage = JSONStorage(output_file)

    async def search(self, query: str) -> Optional[Dict[str, Any]]:
        """Search for article and extract citation

        Args:
            query: Search query (article title)

        Returns:
            Citation data dictionary or None
        """
        page = None
        try:
            # Start browser
            await self.browser_manager.start()
            page = await self.browser_manager.new_page()

            logger.info(f"Searching for: {query}")

            # Navigate to search page
            await page.goto(self.SEARCH_URL, timeout=60000)
            await page.wait_for_load_state("domcontentloaded", timeout=30000)

            # Check for verification immediately after page load
            from src.auth.auth_manager_factory import handle_verification_unified
            verification_result = await handle_verification_unified(
                page, context=f"page_load_{query[:20]}", scenario="aggressive"
            )
            if verification_result.is_required and not verification_result.is_success:
                logger.warning(f"Verification failed at page load for: {query[:30]}...")
                return None

            # Fill search query
            await page.fill(self.SEARCH_INPUT, query)
            logger.debug("Filled search input")

            # Click search button
            await page.click(self.SEARCH_BUTTON)
            logger.debug("Clicked search button")

            # Wait for page navigation/load
            await page.wait_for_load_state("domcontentloaded", timeout=30000)
            await asyncio.sleep(2)  # Extra wait for page to settle

            # Check current URL - if it's verification page, handle it
            if "verify" in page.url or "captcha" in page.url:
                logger.warning(f"Redirected to verification page: {page.url}")
                verification_result = await handle_verification_unified(
                    page, context=f"after_search_{query[:20]}", scenario="aggressive"
                )
                if verification_result.is_required and not verification_result.is_success:
                    logger.warning(f"Verification failed after search for: {query[:30]}...")
                    return None
                # If verification succeeded, wait for navigation to results
                await asyncio.sleep(2)

            # Wait for results table
            try:
                await page.wait_for_selector(self.RESULT_TABLE, timeout=10000)
            except Exception as e:
                # Debug: Check page state on failure
                logger.error(f"Failed to find result table: {e}")
                logger.error(f"Current URL: {page.url}")
                # Check if we're on a different page (error page, auth page, etc.)
                page_content = await page.content()
                if "验证" in page_content or "verify" in page_content.lower():
                    logger.error("Still on verification page!")
                elif "error" in page_content.lower() or "错误" in page_content:
                    logger.error("Error page detected!")
                else:
                    logger.error("Unknown page state - dumping page content...")
                    # Save HTML for debugging
                    with open('/tmp/debug_page.html', 'w', encoding='utf-8') as f:
                        f.write(page_content)
                    logger.error("Page content saved to /tmp/debug_page.html")
                return None

            # Get page content for parsing
            html = await page.content()

            # Check if we have results
            if not self.search_parser.has_results(html):
                logger.warning("No results found")
                return None

            # Try to parse first result (may fail, but we can still get citation)
            result = self.search_parser.parse_first_result(html)
            title = result.title if result else query
            logger.info(f"Found: {title[:50]}")

            # Click citation button (even if parsing failed)
            try:
                citation_button = page.locator(self.CITATION_BUTTON).first
                await citation_button.click()
                logger.debug("Clicked citation button")
            except Exception as e:
                logger.error(f"Failed to click citation button: {e}")
                return None

            # Wait for dialog
            try:
                await page.wait_for_selector(self.CITATION_DIALOG, timeout=5000)
                await asyncio.sleep(0.5)  # Wait for animation
            except Exception as e:
                logger.error(f"Failed to wait for citation dialog: {e}")
                return None

            # Get dialog content
            dialog_html = await page.locator(self.CITATION_DIALOG).inner_html()

            # Parse citation
            gbt_citation = self.search_parser.parse_citation_dialog(dialog_html)
            if not gbt_citation:
                logger.error("Failed to extract citation")
                return None

            logger.info(f"Extracted GB/T 7714 citation: {gbt_citation[:50]}...")

            # Convert to BibTeX
            bibtex = self.citation_converter.convert_to_bibtex(gbt_citation)

            # Build result
            citation_data = {
                "query": query,
                "title": title,
                "url": result.url if result else "",
                "authors": result.authors if result else [],
                "journal": result.journal if result else "",
                "year": result.year if result else "",
                "gbt7714": gbt_citation,
                "bibtex": bibtex,
                "extracted_at": self._timestamp()
            }

            # Save to storage
            self.storage.append(citation_data)

            return citation_data

        except Exception as e:
            logger.error(f"Search failed: {e}")
            return None

        finally:
            if page:
                await page.close()
            await self.browser_manager.close()

    async def _search_single(self, page: Page, query: str) -> Optional[Dict[str, Any]]:
        """
        Single search operation (called by page pool)

        Args:
            page: Playwright page (provided by pool, not created here)
            query: Search query (article title)

        Returns:
            Citation data dictionary or None
        """
        try:
            logger.debug(f"Searching for: {query}")

            # Anti-crawler detection (before search)
            from src.auth.auth_manager_factory import handle_verification_unified
            verification_result = await handle_verification_unified(
                page, context=f"search_{query[:20]}", scenario="aggressive"
            )
            if verification_result.is_required and not verification_result.is_success:
                logger.warning(f"Auth failed before search for: {query[:30]}...")
                return {"query": query, "error": "Auth required"}

            # Navigate to search page
            await page.goto(self.SEARCH_URL, timeout=30000)
            await page.wait_for_load_state("domcontentloaded", timeout=10000)

            # Fill search query
            await page.fill(self.SEARCH_INPUT, query)
            logger.debug("Filled search input")

            # Click search button
            await page.click(self.SEARCH_BUTTON)
            logger.debug("Clicked search button")

            # Wait for results
            await page.wait_for_load_state("domcontentloaded", timeout=10000)

            # Anti-crawler detection (after search)
            verification_result = await handle_verification_unified(
                page, context=f"result_{query[:20]}", scenario="aggressive"
            )
            if verification_result.is_required and not verification_result.is_success:
                logger.warning(f"Auth failed after search for: {query[:30]}...")
                return {"query": query, "error": "Auth required after search"}

            # Wait for results table
            try:
                await page.wait_for_selector(self.RESULT_TABLE, timeout=10000)
            except Exception as e:
                logger.warning(f"No search results found for '{query[:30]}...': {e}")
                return {"query": query, "error": "No results found"}

            # Get page content for parsing
            html = await page.content()

            # Check if we have results
            if not self.search_parser.has_results(html):
                logger.warning(f"No results found for '{query[:30]}...'")
                return {"query": query, "error": "No results"}

            # Parse first result
            result = self.search_parser.parse_first_result(html)
            if not result:
                logger.error(f"Failed to parse first result for '{query[:30]}...'")
                return {"query": query, "error": "Parse failed"}

            logger.info(f"Found: {result.title}")

            # Click citation button
            citation_button = page.locator(self.CITATION_BUTTON).first
            await citation_button.click()
            logger.debug("Clicked citation button")

            # Wait for dialog
            await page.wait_for_selector(self.CITATION_DIALOG, timeout=5000)
            await asyncio.sleep(0.5)  # Wait for animation

            # Get dialog content
            dialog_html = await page.locator(self.CITATION_DIALOG).inner_html()

            # Parse citation
            gbt_citation = self.search_parser.parse_citation_dialog(dialog_html)
            if not gbt_citation:
                logger.error(f"Failed to extract citation for '{query[:30]}...'")
                return {"query": query, "error": "Citation extraction failed"}

            logger.info(f"Extracted GB/T 7714 citation: {gbt_citation[:50]}...")

            # Convert to BibTeX
            bibtex = self.citation_converter.convert_to_bibtex(gbt_citation)

            # Build result
            citation_data = {
                "query": query,
                "title": result.title,
                "url": result.url,
                "authors": result.authors,
                "journal": result.journal,
                "year": result.year,
                "gbt7714": gbt_citation,
                "bibtex": bibtex,
                "extracted_at": self._timestamp()
            }

            return citation_data

        except Exception as e:
            logger.error(f"Search failed for '{query[:30]}...': {e}")
            return {"query": query, "error": str(e)}

    async def search_multiple(self, queries: list, pool_size: int = 5) -> list:
        """
        Search for multiple articles using concurrent page pool

        Args:
            queries: List of search queries
            pool_size: Number of concurrent pages

        Returns:
            List of citation data dictionaries
        """
        # Start browser once
        await self.browser_manager.start()
        context = await self.browser_manager.get_context()

        # Create page pool
        from src.browser.page_pool import PagePool
        pool = PagePool(context, pool_size=pool_size, request_delay=0.5)

        try:
            # Batch concurrent search
            results = await pool.search_batch(
                queries=queries,
                search_func=self._search_single,
                batch_size=10,
                show_progress=True
            )

            # Save successful results
            for result in results:
                if result and result.get('bibtex'):
                    self.storage.append(result)

            return results
        finally:
            await pool.close_all()
            await self.browser_manager.close()

    def _timestamp(self):
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
