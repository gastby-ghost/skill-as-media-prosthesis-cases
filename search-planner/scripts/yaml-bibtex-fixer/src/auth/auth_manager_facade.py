#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一验证管理器 - Facade
整合滑块验证检测和处理的统一接口，提供更智能的验证策略

此文件现在作为Facade，重新导出所有子模块的接口以保持向后兼容性。
实际实现已拆分为以下模块：
- auth_manager_core: 核心管理器类
- verification_result: 验证结果数据结构
- auth_detection_strategy: 检测策略逻辑
- auth_anticrawl_handler: 反爬保护处理
- auth_statistics: 统计信息管理
- auth_manager_factory: 工厂函数和全局实例管理
"""

# Re-export all public interfaces for backward compatibility
from src.auth.verification_result import VerificationResult
from src.auth.auth_manager_core import UnifiedAuthManager
from src.auth.auth_manager_factory import (
    create_auth_manager,
    get_global_auth_manager,
    handle_verification_unified,
    reset_global_auth_manager
)

# For convenience, also export these at module level
__all__ = [
    'UnifiedAuthManager',
    'VerificationResult',
    'create_auth_manager',
    'get_global_auth_manager',
    'handle_verification_unified',
    'reset_global_auth_manager'
]
