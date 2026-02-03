#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一认证管理器核心模块
实现主要的验证检测和处理逻辑
"""

import time
import sys
import os
from typing import Optional, Dict, Any, Callable
from playwright.async_api import Page

# 添加src到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.auth import detect_slider_auth, wait_for_slider_completion, create_optimized_config, RetryConfig, PerformanceConfig
from src.utils.logger import get_logger
from .verification_result import VerificationResult
from .auth_detection_strategy import DetectionStrategy
from .auth_anticrawl_handler import AnticrawlHandler
from .auth_statistics import VerificationStatistics

logger = get_logger()


class UnifiedAuthManager:
    """统一认证管理器

    提供智能的验证检测和处理策略，包括：
    1. 自适应检测频率
    2. 智能重试机制
    3. 性能优化的验证处理
    4. 统一的验证状态管理
    """

    def __init__(self,
                 auto_solve: bool = True,
                 detection_strategy: str = "smart",
                 performance_mode: str = "default",
                 restart_callback: Optional[Callable] = None):
        """
        Args:
            auto_solve: 是否自动解决验证
            detection_strategy: 检测策略 ("smart", "aggressive", "minimal")
            performance_mode: 性能模式 ("default", "fast", "stable")
            restart_callback: 反爬检测时的重启回调函数
        """
        self.auto_solve = auto_solve
        self.detection_strategy = detection_strategy
        self.performance_mode = performance_mode
        self.restart_callback = restart_callback

        # 配置管理
        self.retry_config, self.perf_config = create_optimized_config(performance_mode)

        # 初始化子组件
        self.detection = DetectionStrategy(
            strategy=detection_strategy,
            base_interval=3.0,
            max_interval=15.0,
            min_interval=1.0
        )

        self.anticrawl = AnticrawlHandler(
            restart_callback=restart_callback,
            max_restarts=5
        )

        self.statistics = VerificationStatistics()

        logger.info(f"认证管理器初始化: 自动解决={auto_solve}, 检测策略={detection_strategy}, 性能模式={performance_mode}")

    async def check_and_handle_verification(self,
                                          page: Page,
                                          context: str = "general",
                                          force_check: bool = False) -> VerificationResult:
        """
        检查并处理验证（主入口方法）

        Args:
            page: Playwright页面对象
            context: 上下文描述（用于日志）
            force_check: 是否强制检测（忽略自适应间隔）

        Returns:
            VerificationResult: 验证结果
        """
        start_time = time.time()
        result = VerificationResult()

        try:
            # 首先检测反爬保护状态
            await self.anticrawl.check_and_handle(page, context)

            # 智能检测决策
            should_check, interval = self.detection.should_check(force_check)

            if not should_check:
                logger.debug(f"[{context}] 跳过验证检测")
                return result

            logger.debug(f"[{context}] 开始验证检测...")

            # 执行验证检测
            is_verification_required = await self._detect_verification(page, context)
            result.is_required = is_verification_required

            if not is_verification_required:
                self.detection.update_detection_result(False)
                logger.debug(f"[{context}] 未检测到验证")
                return result

            # 检测到验证，进行处理
            self.detection.update_detection_result(True)
            logger.info(f"[{context}] 检测到验证，开始处理...")

            # 执行验证处理
            success_result = await self._handle_verification(page, context)

            # 更新结果
            result.is_success = success_result['success']
            result.method_used = success_result['method']
            result.retry_count = success_result['retry_count']
            result.error_message = success_result.get('error')

            result.duration = time.time() - start_time

            # 记录验证历史
            self.statistics.add_result(result)

            if result.is_success:
                logger.info(f"[{context}] 验证成功完成 ({result.duration:.1f}s, 方法: {result.method_used})")
            else:
                logger.error(f"[{context}] 验证失败: {result.error_message}")

            return result

        except Exception as e:
            result.duration = time.time() - start_time
            result.error_message = str(e)
            logger.error(f"[{context}] 验证处理异常: {e}")
            return result

    async def _detect_verification(self, page: Page, context: str) -> bool:
        """执行验证检测"""
        try:
            # 执行检测
            is_required = await detect_slider_auth(page)
            return is_required

        except Exception as e:
            logger.warning(f"[{context}] 验证检测异常: {e}")
            return False

    async def _handle_verification(self, page: Page, context: str) -> Dict[str, Any]:
        """处理验证"""
        try:
            if self.auto_solve:
                # 尝试自动解决
                success = await wait_for_slider_completion(
                    page=page,
                    auto_solve=True,
                    retry_config=self.retry_config,
                    perf_config=self.perf_config,
                    check_interval=3,
                    max_wait_time=600
                )

                return {
                    'success': success,
                    'method': 'auto',
                    'retry_count': self.retry_config.max_retries
                }
            else:
                # 手动模式
                success = await wait_for_slider_completion(
                    page=page,
                    auto_solve=False,
                    check_interval=3,
                    max_wait_time=600
                )

                return {
                    'success': success,
                    'method': 'manual',
                    'retry_count': 0
                }

        except Exception as e:
            return {
                'success': False,
                'method': 'error',
                'retry_count': 0,
                'error': str(e)
            }

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取验证统计信息

        Returns:
            dict: 统计信息字典
        """
        stats = self.statistics.get_statistics()

        # 添加检测策略统计
        detection_stats = self.detection.get_stats()
        stats.update(detection_stats)

        return stats

    def reset_statistics(self):
        """重置统计信息"""
        self.statistics.clear()
        self.detection.reset()
        self.anticrawl.reset()

    def update_config(self,
                     auto_solve: Optional[bool] = None,
                     detection_strategy: Optional[str] = None,
                     performance_mode: Optional[str] = None):
        """
        更新配置

        Args:
            auto_solve: 是否自动解决验证
            detection_strategy: 检测策略
            performance_mode: 性能模式
        """
        if auto_solve is not None:
            self.auto_solve = auto_solve

        if detection_strategy is not None:
            self.detection_strategy = detection_strategy
            self.detection.update_strategy(detection_strategy)

        if performance_mode is not None:
            self.performance_mode = performance_mode
            self.retry_config, self.perf_config = create_optimized_config(performance_mode)

        logger.info(f"配置已更新: auto_solve={self.auto_solve}, "
                   f"detection_strategy={self.detection_strategy}, "
                   f"performance_mode={self.performance_mode}")
