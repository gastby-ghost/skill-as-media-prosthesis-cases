import asyncio
from playwright.async_api import Page
from src.utils.logger import get_logger

logger = get_logger()

class AuthHandler:
    """Authentication and anti-crawler handler (simplified from cnkiCrawl)"""

    # XPath patterns for verification detection
    SLIDER_SELECTOR = "//div[contains(@class, 'verifybox-top')]"
    CAPTCHA_SELECTOR = "//div[contains(@class, 'tencent-captcha')]"

    def __init__(self, auto_solve: bool = False):
        self.auto_solve = auto_solve

    async def check_and_handle(self, page: Page, context: str = "general") -> bool:
        """Check for and handle authentication/verification

        Args:
            page: Playwright page
            context: Operation context for logging

        Returns:
            True if verification was handled, False otherwise
        """
        try:
            # Check for slider verification
            if await self._detect_verification(page):
                logger.info(f"[{context}] Detected verification, handling...")
                await self._handle_verification(page)
                return True
            return False
        except Exception as e:
            logger.warning(f"[{context}] Auth check error: {e}")
            return False

    async def _detect_verification(self, page: Page) -> bool:
        """Detect if verification is required"""
        try:
            # Check for slider verification
            slider = await page.query_selector(self.SLIDER_SELECTOR)
            if slider:
                return True
            # Check for other verification signals
            content = await page.content()
            if "请完成安全验证" in content or "请依次点击" in content:
                return True
            return False
        except Exception:
            return False

    async def _handle_verification(self, page: Page):
        """Handle verification (manual mode - wait for user)"""
        logger.warning("Verification detected! Please complete manually.")
        logger.warning("Waiting 1800 seconds (30 minutes) for manual completion...")

        # Wait for verification to complete
        for i in range(180):
            await asyncio.sleep(10)
            if not await self._detect_verification(page):
                logger.info("Verification completed!")
                return
        logger.error("Verification timeout")
