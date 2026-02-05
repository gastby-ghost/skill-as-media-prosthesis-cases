#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证结果数据模型
定义验证操作的返回结果结构
"""

from typing import Optional


class VerificationResult:
    """验证结果"""
    is_required: bool = False
    is_success: bool = False
    method_used: str = "none"  # none, auto, manual
    duration: float = 0.0
    error_message: Optional[str] = None
    retry_count: int = 0

    def __init__(self,
                 is_required: bool = False,
                 is_success: bool = False,
                 method_used: str = "none",
                 duration: float = 0.0,
                 error_message: Optional[str] = None,
                 retry_count: int = 0):
        """
        Args:
            is_required: 是否需要验证
            is_success: 验证是否成功
            method_used: 使用的验证方法 (none, auto, manual)
            duration: 验证耗时
            error_message: 错误信息
            retry_count: 重试次数
        """
        self.is_required = is_required
        self.is_success = is_success
        self.method_used = method_used
        self.duration = duration
        self.error_message = error_message
        self.retry_count = retry_count
