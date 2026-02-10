#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证主模块
整合所有认证检测和处理功能，提供统一的公共接口
"""

import asyncio
import time
import random
import sys
import os
from typing import Optional, List

# 添加src到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.utils.logger import get_logger

# 导入所有功能模块
from src.auth.auth_detection import (
    detect_slider_auth,
    detect_anticrawl_protection,
    detect_anticrawl_all_pages
)
from src.auth.auth_ocr import (
    _extract_slider_images,
    _recognize_slider_offset
)
from src.auth.auth_drag import (
    _drag_slider,
    _verify_slider_result
)
from src.auth.auth_config import (
    RetryConfig,
    PerformanceConfig,
    SliderAttempt,
    create_optimized_config,
    _calculate_success_rate
)

logger = get_logger()


# 反爬重启异常 - 独立模块，避免循环导入
class AnticrawlRestartException(Exception):
    """反爬保护检测时抛出的重启异常"""
    pass


async def wait_for_slider_completion(
    page,
    auto_solve=True,
    retry_config=None,
    perf_config=None,
    check_interval=3,
    max_wait_time=600
):
    """等待滑块验证完成（智能重试+性能优化）

    检测到滑块验证后，自动处理或等待用户完成操作

    Args:
        page: Playwright页面对象
        auto_solve: 是否自动解决滑块验证，默认True
        retry_config: 重试策略配置
        perf_config: 性能优化配置
        check_interval: 检查间隔（秒），默认3秒
        max_wait_time: 最大等待时间（秒），默认10分钟

    Returns:
        bool: 验证是否成功完成
    """
    if retry_config is None:
        retry_config = RetryConfig()
    if perf_config is None:
        perf_config = PerformanceConfig()

    logger.warning("检测到滑块验证")

    if auto_solve:
        try:
            import ddddocr
            await _auto_solve_slider(page, retry_config, perf_config)
        except ImportError:
            logger.warning("ddddocr未安装，回退到手动模式")

    return await _manual_solve_slider(page, retry_config, check_interval, max_wait_time)


async def _auto_solve_slider(page, retry_config, perf_config):
    """自动解决滑块验证"""
    attempt_history = []
    retry_count = 0

    while retry_count < retry_config.max_retries:
        attempt = SliderAttempt(attempt_num=retry_count + 1, start_time=time.time())
        retry_count += 1

        try:
            if retry_config.jitter and retry_count > 1:
                delay = retry_config.base_delay * (retry_config.backoff_factor ** (retry_count - 1))
                jitter = random.uniform(0.5, 1.5)
                wait_time = delay * jitter
                await asyncio.sleep(wait_time)

            bg_base64, gap_base64 = await asyncio.wait_for(
                _extract_slider_images(page),
                timeout=perf_config.image_extraction_timeout
            )
            if not bg_base64 or not gap_base64:
                attempt.error_msg = "图片提取失败"
                attempt_history.append(attempt)
                continue

            offset = await _recognize_slider_offset(bg_base64, gap_base64, perf_config)
            if offset is None:
                attempt.error_msg = "偏移识别失败"
                attempt_history.append(attempt)
                continue

            attempt.offset = offset

            if retry_config.adjust_offset_on_retry and retry_count > 1 and attempt_history:
                offset = await _smart_adjust_offset(offset, attempt_history, retry_count)

            success = await _drag_slider(page, offset, retry_count, perf_config)
            if not success:
                attempt.error_msg = "拖拽失败"
                attempt_history.append(attempt)
                continue

            is_success, verify_duration = await _verify_slider_result(page, perf_config)
            attempt.duration = time.time() - attempt.start_time

            if is_success:
                attempt.success = True
                attempt_history.append(attempt)
                return
            else:
                attempt.error_msg = f"验证失败 ({verify_duration:.1f}s)"
                attempt_history.append(attempt)

                if retry_count < retry_config.max_retries:
                    should_retry = _should_retry(attempt_history, retry_config)
                    if not should_retry:
                        break
                    await asyncio.sleep(1)
                    continue

        except asyncio.TimeoutError:
            attempt.error_msg = "超时"
            attempt_history.append(attempt)
            if retry_count < retry_config.max_retries:
                await asyncio.sleep(1)
                continue
        except Exception as e:
            attempt.error_msg = str(e)
            attempt_history.append(attempt)
            if retry_count < retry_config.max_retries:
                await asyncio.sleep(1)
                continue


async def _smart_adjust_offset(base_offset: int, history: List[SliderAttempt], current_attempt: int) -> int:
    """基于历史成功率智能调整偏移量

    Args:
        base_offset: 基础偏移量
        history: 尝试历史
        current_attempt: 当前尝试次数

    Returns:
        int: 调整后的偏移量
    """
    if len(history) < 2:
        return base_offset

    # 分析历史偏移量与成功的关系
    recent_attempts = history[-3:]  # 最近3次

    # 如果最近偏移量都偏大/偏小，进行调整
    if all(att.offset and att.offset > base_offset * 1.1 for att in recent_attempts if not att.success):
        # 最近都偏大，减小
        return int(base_offset * 0.9)
    elif all(att.offset and att.offset < base_offset * 0.9 for att in recent_attempts if not att.success):
        # 最近都偏小，增大
        return int(base_offset * 1.1)

    # 根据成功案例调整
    successful_attempts = [att for att in history if att.success and att.offset]
    if successful_attempts:
        avg_successful = sum(att.offset for att in successful_attempts) / len(successful_attempts)
        adjustment = 0.3 * avg_successful + 0.7 * base_offset
        return int(adjustment)

    # 默认调整：交替增减
    if current_attempt % 2 == 0:
        return int(base_offset * 1.1)
    else:
        return int(base_offset * 0.9)


def _should_retry(history: List[SliderAttempt], retry_config: RetryConfig) -> bool:
    """智能决策是否继续重试

    Args:
        history: 尝试历史
        retry_config: RetryConfig对象

    Returns:
        bool: 是否继续重试
    """
    if len(history) < 2:
        return True

    success_rate = _calculate_success_rate(history)

    # 如果成功率过低，停止重试
    if success_rate < 0.3 and len(history) >= 3:
        return False

    # 如果最近2次都失败，且成功率低于50%，停止重试
    if len(history) >= 2:
        last_two_failed = all(not att.success for att in history[-2:])
        if last_two_failed and success_rate < 0.5:
            return False

    return retry_config.retry_on_slider_fail


def _log_performance_stats(history: List[SliderAttempt]):
    """记录性能统计

    Args:
        history: 尝试历史
    """
    if not history:
        return

    success_count = sum(1 for att in history if att.success)
    success_rate = success_count / len(history)

    logger.info(f"滑块验证统计: {success_count}/{len(history)} 成功")


async def _manual_solve_slider(page, retry_config, check_interval, max_wait_time) -> bool:
    """等待滑块验证完成

    Args:
        page: Playwright页面对象
        retry_config: RetryConfig对象
        check_interval: 检查间隔
        max_wait_time: 最大等待时间

    Returns:
        bool: 验证是否成功
    """
    logger.info("检测到滑块验证，正在等待验证完成...")

    start_time = time.time()

    while time.time() - start_time < max_wait_time:
        try:
            await asyncio.sleep(check_interval)

            # 检查是否还在验证页面
            is_still_auth = await detect_slider_auth(page)

            if not is_still_auth:
                elapsed = int(time.time() - start_time)
                logger.info(f"验证完成，耗时: {elapsed} 秒")
                return True

        except KeyboardInterrupt:
            choice = input("继续等待? (y/n): ").strip().lower()
            if choice not in ['y', 'yes']:
                return False

        except Exception as e:
            logger.error(f"检测异常: {e}")
            await asyncio.sleep(check_interval)

    logger.error(f"验证等待超时")
    choice = input("是否继续? (y/n): ").strip().lower()
    return choice in ['y', 'yes']


async def wait_for_slider_with_config(page, auto_solve=True, max_retries=3, drag_strategy="adaptive", enable_multi_algo=True):
    """便捷函数：使用自定义配置等待滑块验证完成

    Args:
        page: Playwright页面对象
        auto_solve: 是否自动解决滑块验证
        max_retries: 最大重试次数（1-10次）
        drag_strategy: 拖拽策略 ("adaptive", "slow", "fast", "normal")
        enable_multi_algo: 是否启用多算法并行识别

    Returns:
        bool: 验证是否成功完成

    Example:
        # 使用默认配置
        await wait_for_slider_with_config(page)

        # 自定义配置：5次重试，快速拖拽，多算法识别
        await wait_for_slider_with_config(page, max_retries=5, drag_strategy="fast", enable_multi_algo=True)
    """
    # 验证参数
    max_retries = max(1, min(10, max_retries))

    # 创建配置
    retry_config = RetryConfig(
        max_retries=max_retries,
        base_delay=2.0,
        backoff_factor=1.5,
        jitter=True,
        retry_on_slider_fail=True,
        adjust_offset_on_retry=True
    )

    perf_config = PerformanceConfig(
        ocr_timeout=5.0,
        enable_multi_algorithm=enable_multi_algo,
        confidence_threshold=0.7,
        drag_strategy=drag_strategy,
        human_like_movement=True,
        mouse_move_steps=3,
        verify_interval=2.0,
        max_verify_time=5.0,
        image_extraction_timeout=3.0,
        enable_cache=True
    )

    return await wait_for_slider_completion(
        page=page,
        auto_solve=auto_solve,
        retry_config=retry_config,
        perf_config=perf_config,
        check_interval=3,
        max_wait_time=600
    )
