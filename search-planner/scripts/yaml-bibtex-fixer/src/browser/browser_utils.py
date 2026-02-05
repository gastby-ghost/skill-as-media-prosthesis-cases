import asyncio
from src.utils.logger import get_logger

logger = get_logger()

async def close_browser_resources(browser, context):
    """Safe browser resource cleanup"""
    try:
        await asyncio.sleep(0.5)
        if context:
            try:
                pages = context.pages
                for page in pages:
                    try:
                        if not page.is_closed():
                            await page.close()
                    except:
                        pass
            except:
                pass
        if context:
            try:
                await context.close()
            except:
                pass
        await asyncio.sleep(0.3)
        if browser:
            try:
                await browser.close()
            except:
                pass
    except Exception as e:
        logger.warning(f"Error closing browser: {e}")
