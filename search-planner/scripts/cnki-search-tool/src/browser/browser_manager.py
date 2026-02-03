import asyncio
from playwright.async_api import async_playwright
from src.utils.logger import get_logger

logger = get_logger()

class BrowserManager:
    """Browser manager with anti-crawler handling from cnkiCrawl"""

    def __init__(self, headless: bool = False):
        self.headless = headless
        self.browser = None
        self.context = None
        self.playwright = None

    async def start(self):
        """Start browser and context with anti-bot parameters"""
        self.playwright = await async_playwright().start()

        # 使用Chromium（已预装），禁用沙箱
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
            args=[
                '--no-sandbox',                      # 禁用沙箱
                '--disable-setuid-sandbox',          # 禁用setuid沙箱
                '--disable-dev-shm-usage',           # 解决共享内存问题
                '--disable-blink-features=AutomationControlled',  # 减少自动化检测
            ]
        )

        # Create context with anti-bot parameters
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            locale='zh-CN',
            timezone_id='Asia/Shanghai',
        )
        logger.info(f"Browser started: Chromium (headless={self.headless}, no-sandbox)")

    async def new_page(self):
        """Create a new page"""
        if not self.context:
            raise RuntimeError("Browser not started")
        return await self.context.new_page()

    async def get_context(self):
        """Get the persistent browser context"""
        if not self.context:
            raise RuntimeError("Browser not started")
        return self.context

    async def close(self):
        """Close browser resources"""
        from src.browser.browser_utils import close_browser_resources
        await close_browser_resources(self.browser, self.context)
        if self.playwright:
            await self.playwright.stop()
        logger.info("Browser closed")

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
