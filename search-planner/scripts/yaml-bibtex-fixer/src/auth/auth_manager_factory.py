#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证管理器工厂模块
提供创建和管理认证管理器实例的便捷接口
"""

from playwright.async_api import Page
from .auth_manager_core import UnifiedAuthManager
from .verification_result import VerificationResult


# 全局验证管理器实例（可选）
_global_auth_manager = None


def create_auth_manager(scenario: str = "default") -> UnifiedAuthManager:
    """
    创建预配置的验证管理器

    Args:
        scenario: 场景类型
            - "default": 默认配置，平衡性能和准确性
            - "aggressive": 积极检测，适合高验证频率环境
            - "minimal": 最小检测，适合低验证频率环境
            - "manual": 手动模式，不自动解决验证
            - "auto_only": 仅自动模式，失败时不等待手动

    Returns:
        UnifiedAuthManager: 配置好的验证管理器
    """
    scenarios = {
        "default": {
            "auto_solve": True,
            "detection_strategy": "smart",
            "performance_mode": "default"
        },
        "aggressive": {
            "auto_solve": True,
            "detection_strategy": "aggressive",
            "performance_mode": "fast"
        },
        "minimal": {
            "auto_solve": True,
            "detection_strategy": "minimal",
            "performance_mode": "stable"
        },
        "manual": {
            "auto_solve": False,
            "detection_strategy": "smart",
            "performance_mode": "default"
        },
        "auto_only": {
            "auto_solve": True,
            "detection_strategy": "aggressive",
            "performance_mode": "aggressive"
        }
    }

    config = scenarios.get(scenario, scenarios["default"])
    return UnifiedAuthManager(**config)


def get_global_auth_manager() -> UnifiedAuthManager:
    """获取全局验证管理器实例"""
    global _global_auth_manager
    if _global_auth_manager is None:
        _global_auth_manager = create_auth_manager("default")
    return _global_auth_manager


async def handle_verification_unified(page: Page,
                                    context: str = "general",
                                    scenario: str = "default",
                                    force_check: bool = False) -> VerificationResult:
    """
    便捷函数：使用统一验证处理

    Args:
        page: Playwright页面对象
        context: 上下文描述
        scenario: 场景类型
        force_check: 是否强制检测

    Returns:
        VerificationResult: 验证结果
    """
    manager = get_global_auth_manager()

    # 如果指定了不同的场景，临时更新配置
    if scenario != "default":
        original_mode = manager.performance_mode
        manager.update_config(performance_mode=scenario)
        result = await manager.check_and_handle_verification(page, context, force_check)
        manager.update_config(performance_mode=original_mode)  # 恢复原配置
        return result
    else:
        return await manager.check_and_handle_verification(page, context, force_check)


def reset_global_auth_manager():
    """重置全局验证管理器实例"""
    global _global_auth_manager
    _global_auth_manager = None
