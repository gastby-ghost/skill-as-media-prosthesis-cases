#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
超时配置模块（简化版，适配 CNKI Citation Converter）
提供统一的超时和重试配置
"""

from dataclasses import dataclass


@dataclass
class TimeoutConfig:
    """超时和重试配置"""
    # 页面加载超时
    search_page_timeout: int = 30000  # 搜索页面加载超时（毫秒）
    result_page_timeout: int = 20000  # 结果页面加载超时（毫秒）
    citation_dialog_timeout: int = 10000  # 引用对话框超时（毫秒）

    # 重试配置
    max_retries: int = 3  # 最大重试次数
    request_delay: float = 0.5  # 请求延迟（秒）

    # 并发配置
    pool_size: int = 5  # 并发页面池大小
    batch_size: int = 10  # 批处理大小

    # 反爬配置
    auth_scenario: str = "aggressive"  # 反爬场景
    auto_solve_auth: bool = True  # 自动解决验证码


# 全局默认配置实例
timeout_config = TimeoutConfig()
