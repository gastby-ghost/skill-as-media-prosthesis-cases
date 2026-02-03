#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证模块
提供滑块验证检测和处理功能
"""

# 从主模块导入所有公共接口
from src.auth.slider_auth_api import (
    AnticrawlRestartException,
    detect_slider_auth,
    detect_anticrawl_protection,
    detect_anticrawl_all_pages,
    wait_for_slider_completion,
    wait_for_slider_with_config,
    create_optimized_config,
    RetryConfig,
    PerformanceConfig,
    SliderAttempt
)

__all__ = [
    'AnticrawlRestartException',
    'detect_slider_auth',
    'detect_anticrawl_protection',
    'detect_anticrawl_all_pages',
    'wait_for_slider_completion',
    'wait_for_slider_with_config',
    'create_optimized_config',
    'RetryConfig',
    'PerformanceConfig',
    'SliderAttempt'
]
