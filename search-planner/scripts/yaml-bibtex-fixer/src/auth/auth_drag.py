#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
拖拽模块
负责滑块拖拽和验证功能
"""

import asyncio
import time
from typing import Dict, Tuple

from src.auth.auth_config import _generate_human_jitter
from src.utils.logger import get_logger

logger = get_logger()


async def _drag_slider(page, target_offset, attempt_num=1, perf_config=None):
    """模拟人类拖拽滑块（支持自适应策略）

    Args:
        page: Playwright页面对象
        target_offset: 目标偏移量（像素）
        attempt_num: 尝试次数（第1次、第2次等）
        perf_config: PerformanceConfig对象

    Returns:
        bool: 拖拽是否成功
    """
    try:
        await page.wait_for_selector('.verify-move-block', timeout=5000)

        slider_element = await page.query_selector('.verify-move-block')
        slider_box = await slider_element.bounding_box()

        if not slider_box:
            return False

        start_x = slider_box['x'] + slider_box['width'] / 2
        start_y = slider_box['y'] + slider_box['height'] / 2

        drag_params = _get_drag_strategy(attempt_num, target_offset, perf_config)

        await page.mouse.move(start_x, start_y)
        await asyncio.sleep(0.1)
        await page.mouse.down()
        await asyncio.sleep(0.05)

        current_x = start_x
        remaining_distance = target_offset

        while remaining_distance > 0:
            step = min(remaining_distance, drag_params['step_size'])
            current_x += step
            remaining_distance -= step

            if perf_config.human_like_movement:
                jitter = _generate_human_jitter(drag_params['jitter_range'])
                await page.mouse.move(current_x, start_y + jitter, steps=perf_config.mouse_move_steps)
            else:
                await page.mouse.move(current_x, start_y, steps=perf_config.mouse_move_steps)

            delay = drag_params['move_delay']
            if perf_config.drag_strategy == "adaptive" and attempt_num > 1:
                progress = 1 - (remaining_distance / target_offset)
                delay *= (0.8 + 0.4 * progress)

            await asyncio.sleep(delay)

        if perf_config.human_like_movement:
            for _ in range(3):
                jitter = _generate_human_jitter(drag_params['jitter_range'] * 0.5)
                await page.mouse.move(current_x + jitter, start_y, steps=2)
                await asyncio.sleep(0.05)
        else:
            await page.mouse.move(current_x, start_y, steps=2)
            await asyncio.sleep(0.1)

        await page.mouse.up()

        await asyncio.sleep(perf_config.verify_interval)

        return True

    except Exception as e:
        try:
            await page.mouse.up()
        except:
            pass
        return False


def _get_drag_strategy(attempt_num: int, target_offset: int, perf_config) -> Dict:
    """获取拖拽策略参数

    Args:
        attempt_num: 尝试次数
        target_offset: 目标偏移量
        perf_config: PerformanceConfig对象

    Returns:
        Dict: 拖拽参数
    """
    if perf_config.drag_strategy == "adaptive":
        # 自适应策略：根据偏移量和尝试次数动态调整
        if target_offset > 200:
            # 长距离：更慢更稳定
            return {
                'name': '自适应-长距离',
                'move_delay': 0.04 + (attempt_num - 1) * 0.02,
                'jitter_range': 2.0,
                'step_size': 12
            }
        elif target_offset > 120:
            # 中距离：正常
            return {
                'name': '自适应-中距离',
                'move_delay': 0.03 + (attempt_num - 1) * 0.015,
                'jitter_range': 1.5,
                'step_size': 15
            }
        else:
            # 短距离：更快
            return {
                'name': '自适应-短距离',
                'move_delay': 0.02 + (attempt_num - 1) * 0.01,
                'jitter_range': 1.0,
                'step_size': 18
            }

    elif perf_config.drag_strategy == "slow":
        return {
            'name': '慢速-稳定',
            'move_delay': 0.05,
            'jitter_range': 1.0,
            'step_size': 10
        }
    elif perf_config.drag_strategy == "fast":
        return {
            'name': '快速-激进',
            'move_delay': 0.015,
            'jitter_range': 2.5,
            'step_size': 20
        }
    else:  # normal
        if attempt_num == 1:
            return {
                'name': '正常-第1次',
                'move_delay': 0.03,
                'jitter_range': 1.5,
                'step_size': 15
            }
        elif attempt_num == 2:
            return {
                'name': '正常-第2次',
                'move_delay': 0.05,
                'jitter_range': 0.8,
                'step_size': 12
            }
        else:
            return {
                'name': '正常-第3次+',
                'move_delay': 0.015,
                'jitter_range': 2.0,
                'step_size': 18
            }


async def _verify_slider_result(page, perf_config) -> Tuple[bool, float]:
    """验证滑块结果

    Args:
        page: Playwright页面对象
        perf_config: PerformanceConfig对象

    Returns:
        Tuple[bool, float]: (是否成功, 验证耗时)
    """
    from src.auth.auth_detection import detect_slider_auth

    start_time = time.time()
    max_wait = perf_config.max_verify_time

    while time.time() - start_time < max_wait:
        await asyncio.sleep(perf_config.verify_interval)

        # 检查是否还在验证页面
        is_still_auth = await detect_slider_auth(page)

        if not is_still_auth:
            duration = time.time() - start_time
            logger.info(f"验证通过")
            return True, duration

    duration = time.time() - start_time
    logger.error(f"验证超时")
    return False, duration
