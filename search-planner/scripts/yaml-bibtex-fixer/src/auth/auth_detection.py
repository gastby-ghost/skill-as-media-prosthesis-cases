#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""认证检测模块 - 检测滑块验证和反爬虫保护"""
import asyncio
from lxml import html
from src.utils.logger import get_logger

logger = get_logger()

async def detect_slider_auth(page):
    try:
        await asyncio.sleep(0.5)
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=3000)
        except:
            pass
        try:
            page_content = await page.content()
            tree = html.fromstring(page_content)
            verifybox_top = tree.xpath('//div[contains(@class, "verifybox-top")]')
            if verifybox_top:
                text_content = verifybox_top[0].text_content() if len(verifybox_top) > 0 else ""
                if '请完成安全验证' in text_content:
                    return True
            return False
        except Exception as e:
            logger.error(f"认证检测失败: {e}")
            return False
    except Exception as e:
        logger.error(f"认证检测异常: {e}")
        return False

async def detect_anticrawl_protection(page):
    try:
        await asyncio.sleep(0.5)
        try:
            await page.wait_for_load_state('domcontentloaded', timeout=3000)
        except:
            pass
        try:
            page_content = await page.content()
            tree = html.fromstring(page_content)
            verify_bar = tree.xpath('//div[contains(@class, "verify-bar-area")]')
            if verify_bar:
                text_content = verify_bar[0].text_content() if len(verify_bar) > 0 else ""
                if '请依次点击' in text_content and '【' in text_content and '】' in text_content:
                    logger.warning(f"检测到文字点选验证: {text_content.strip()}")
                    return True, "click_verify"
            tencent_captcha = tree.xpath('//div[contains(@class, "tencent-captcha")]')
            if tencent_captcha:
                for element in tencent_captcha:
                    class_attr = element.get('class', '')
                    if 'tencent-captcha-dy__slider-type-wrap' in class_attr:
                        logger.warning("检测到腾讯滑块验证码")
                        return True, "tencent_captcha"
            return False, None
        except Exception as e:
            logger.error(f"反爬检测失败: {e}")
            return False, None
    except Exception as e:
        logger.error(f"反爬检测异常: {e}")
        return False, None

async def detect_anticrawl_all_pages(context):
    pages = context.pages
    for page in pages:
        try:
            await page.wait_for_timeout(500)
            is_anticrawl, anticrawl_type = await detect_anticrawl_protection(page)
            if is_anticrawl:
                logger.info(f"在页面 {page.url[:50]}... 中检测到反爬保护: {anticrawl_type}")
                return True, anticrawl_type, page
        except Exception as e:
            logger.debug(f"检测页面反爬时出错（忽略）: {e}")
            continue
    return False, None, None
