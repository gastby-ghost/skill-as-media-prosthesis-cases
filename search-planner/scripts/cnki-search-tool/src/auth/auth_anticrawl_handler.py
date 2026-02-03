#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
反爬保护处理器
负责检测和处理反爬虫保护机制，包括自动重启逻辑
"""

import asyncio
import sys
import os
from typing import Optional, Callable, Tuple
from playwright.async_api import Page

# 添加src到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.auth import detect_anticrawl_protection
from src.utils.logger import get_logger

logger = get_logger()


class AnticrawlHandler:
    """反爬保护处理器

    负责：
    1. 检测反爬虫保护状态
    2. 管理重启逻辑
    3. 限制重启次数防止无限循环
    """

    def __init__(self,
                 restart_callback: Optional[Callable] = None,
                 max_restarts: int = 5):
        """
        Args:
            restart_callback: 反爬检测时的重启回调函数
            max_restarts: 最大重启次数
        """
        self.restart_callback = restart_callback
        self.max_restarts = max_restarts

        # 状态跟踪
        self.anticrawl_detected = False
        self.restart_count = 0

    async def check_and_handle(self, page: Page, context: str = "general") -> bool:
        """
        检查反爬虫保护状态，如果检测到则处理

        Args:
            page: Playwright页面对象
            context: 上下文描述（用于日志）

        Returns:
            bool: 是否检测到反爬保护
        """
        try:
            # 执行反爬检测
            is_anticrawl, anticrawl_type = await detect_anticrawl_protection(page)

            if is_anticrawl:
                self.anticrawl_detected = True
                self.restart_count += 1

                logger.warning("="*60)
                logger.warning(f"检测到反爬虫保护！类型: {anticrawl_type}")
                logger.warning(f"重启次数: {self.restart_count}/{self.max_restarts}")
                logger.warning("="*60)

                # 检查是否超过最大重启次数
                if self.restart_count > self.max_restarts:
                    logger.error(f"超过最大重启次数 ({self.max_restarts})，停止爬取")
                    from src.auth.slider_auth_api import AnticrawlRestartException
                    raise AnticrawlRestartException(f"反爬虫保护重启次数超限，已停止爬取")

                # 如果有重启回调，调用它
                if self.restart_callback:
                    logger.info("正在重启爬虫...")
                    await self.restart_callback(anticrawl_type, self.restart_count)
                else:
                    # 默认行为：等待固定时间（不递增）
                    wait_time = 30  # 固定等待30秒，不递增
                    logger.info(f"等待 {wait_time} 秒后重启...")
                    await asyncio.sleep(wait_time)

                return True

            # 重置检测状态
            self.anticrawl_detected = False
            return False

        except Exception as e:
            # 如果是重启次数超限的异常，重新抛出
            if "重启次数超限" in str(e):
                from src.auth.slider_auth_api import AnticrawlRestartException
                raise AnticrawlRestartException(str(e))

            logger.error(f"反爬检测异常: {e}")
            return False

    def get_stats(self) -> dict:
        """
        获取反爬处理统计信息

        Returns:
            dict: 包含反爬检测状态和重启次数的统计
        """
        return {
            'anticrawl_detected': self.anticrawl_detected,
            'restart_count': self.restart_count,
            'max_restarts': self.max_restarts
        }

    def reset(self):
        """重置反爬处理状态"""
        self.anticrawl_detected = False
        self.restart_count = 0

    def update_config(self, max_restarts: Optional[int] = None):
        """
        更新配置

        Args:
            max_restarts: 新的最大重启次数
        """
        if max_restarts is not None:
            self.max_restarts = max_restarts
