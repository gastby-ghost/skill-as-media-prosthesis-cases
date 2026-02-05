#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证配置模块
存放所有重试策略、性能优化和滑块尝试记录的配置类
"""

import math
import random
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class RetryConfig:
    """重试策略配置"""
    max_retries: int = 3  # 最大重试次数
    base_delay: float = 2.0  # 基础等待时间（秒）
    backoff_factor: float = 1.5  # 退避系数
    jitter: bool = True  # 是否添加随机抖动
    retry_on_slider_fail: bool = True  # 是否在滑块失败时重试
    adjust_offset_on_retry: bool = True  # 是否在重试时调整偏移量


@dataclass
class PerformanceConfig:
    """性能优化配置

    所有配置默认启用双OCR算法并行识别，以提高识别准确率：
    - 算法1: simple_target=True (简化目标模式，速度快)
    - 算法2: simple_target=False (精确模式，准确率高)
    系统会同时运行两种算法，选择置信度更高的结果
    """
    # 识别参数
    ocr_timeout: float = 5.0  # OCR识别超时时间
    enable_multi_algorithm: bool = True  # ✓ 默认启用双算法并行识别
    confidence_threshold: float = 0.7  # 置信度阈值

    # 拖拽参数
    drag_strategy: str = "adaptive"  # 拖拽策略: normal, slow, fast, adaptive
    human_like_movement: bool = True  # 是否启用人类模拟移动
    mouse_move_steps: int = 3  # 鼠标移动步数

    # 验证参数
    verify_interval: float = 2.0  # 验证间隔
    max_verify_time: float = 5.0  # 最大验证等待时间

    # 图片提取参数
    image_extraction_timeout: float = 3.0  # 图片提取超时
    enable_cache: bool = True  # 启用图片缓存


@dataclass
class SliderAttempt:
    """滑块尝试记录"""
    attempt_num: int
    start_time: float
    offset: Optional[int] = None
    success: bool = False
    duration: Optional[float] = None
    error_msg: Optional[str] = None


def create_optimized_config(scenario="default"):
    """创建优化的配置方案

    Args:
        scenario: 场景类型 ("default", "aggressive", "stable", "fast")

    Returns:
        Tuple[RetryConfig, PerformanceConfig]: 配置元组

    Example:
        retry_config, perf_config = create_optimized_config("aggressive")
        await wait_for_slider_completion(page, retry_config=retry_config, perf_config=perf_config)
    """
    configs = {
        "default": (
            RetryConfig(max_retries=3, backoff_factor=1.5),
            PerformanceConfig(drag_strategy="adaptive", enable_multi_algorithm=True)
        ),
        "aggressive": (
            RetryConfig(max_retries=5, base_delay=1.0, backoff_factor=1.3),
            PerformanceConfig(
                drag_strategy="fast",
                enable_multi_algorithm=True,
                verify_interval=1.5,
                max_verify_time=3.0
            )
        ),
        "stable": (
            RetryConfig(max_retries=5, base_delay=3.0, backoff_factor=1.8),
            PerformanceConfig(
                drag_strategy="slow",
                enable_multi_algorithm=True,
                verify_interval=2.5,
                max_verify_time=7.0,
                human_like_movement=True
            )
        ),
        "fast": (
            RetryConfig(max_retries=3, base_delay=1.5, backoff_factor=1.2),
            PerformanceConfig(
                drag_strategy="fast",
                enable_multi_algorithm=True,  # ✓ 默认启用多算法
                verify_interval=1.0,
                max_verify_time=3.0,
                ocr_timeout=3.0
            )
        )
    }

    return configs.get(scenario, configs["default"])


def _generate_human_jitter(jitter_range: float) -> float:
    """生成人类手抖效果

    Args:
        jitter_range: 抖动范围

    Returns:
        float: 抖动值
    """
    # 使用正态分布生成更自然的手抖
    u1, u2 = random.random(), random.random()
    z0 = (-2 * math.log(u1 + 0.001)) ** 0.5 * math.cos(2 * math.pi * u2)
    jitter = z0 * (jitter_range / 3)  # 3-sigma
    return max(-jitter_range/2, min(jitter_range/2, jitter))


def _calculate_success_rate(history: List[SliderAttempt]) -> float:
    """计算成功率

    Args:
        history: 尝试历史

    Returns:
        float: 成功率 (0.0 - 1.0)
    """
    if not history:
        return 0.0

    success_count = sum(1 for att in history if att.success)
    return success_count / len(history)

