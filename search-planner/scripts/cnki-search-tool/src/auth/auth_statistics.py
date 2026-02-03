#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证统计模块
负责收集、计算和管理验证操作的统计数据
"""

from typing import List, Dict, Any
from .verification_result import VerificationResult
from src.utils.logger import get_logger

logger = get_logger()


class VerificationStatistics:
    """验证统计管理器

    负责：
    1. 收集验证历史记录
    2. 计算统计指标
    3. 提供统计查询接口
    """

    def __init__(self):
        """初始化统计管理器"""
        self.verification_history: List[VerificationResult] = []

    def add_result(self, result: VerificationResult):
        """
        添加验证结果到历史记录

        Args:
            result: 验证结果对象
        """
        self.verification_history.append(result)

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取验证统计信息

        Returns:
            dict: 包含各种统计指标的字典
        """
        if not self.verification_history:
            return {
                'total_verifications': 0,
                'success_rate': 0,
                'avg_duration': 0,
                'auto_success_rate': 0,
                'manual_success_rate': 0
            }

        total = len(self.verification_history)
        successful = sum(1 for v in self.verification_history if v.is_success)
        auto_attempts = sum(1 for v in self.verification_history if v.method_used == 'auto')
        auto_successful = sum(1 for v in self.verification_history
                            if v.is_success and v.method_used == 'auto')
        manual_attempts = sum(1 for v in self.verification_history if v.method_used == 'manual')
        manual_successful = sum(1 for v in self.verification_history
                              if v.is_success and v.method_used == 'manual')

        total_duration = sum(v.duration for v in self.verification_history)

        return {
            'total_verifications': total,
            'success_rate': successful / total if total > 0 else 0,
            'avg_duration': total_duration / total if total > 0 else 0,
            'auto_success_rate': auto_successful / auto_attempts if auto_attempts > 0 else 0,
            'manual_success_rate': manual_successful / manual_attempts if manual_attempts > 0 else 0,
        }

    def get_history(self) -> List[VerificationResult]:
        """
        获取验证历史记录

        Returns:
            List[VerificationResult]: 验证历史记录列表
        """
        return self.verification_history.copy()

    def clear(self):
        """清空所有统计信息"""
        self.verification_history.clear()
        logger.info("验证统计信息已重置")

    def get_recent_results(self, count: int = 10) -> List[VerificationResult]:
        """
        获取最近的验证结果

        Args:
            count: 要获取的结果数量

        Returns:
            List[VerificationResult]: 最近的验证结果列表
        """
        return self.verification_history[-count:] if self.verification_history else []

    def get_success_rate_by_method(self) -> Dict[str, float]:
        """
        按方法计算成功率

        Returns:
            Dict[str, float]: 每种方法的成功率
        """
        method_stats = {}

        # 统计每种方法
        methods = set(v.method_used for v in self.verification_history)

        for method in methods:
            method_results = [v for v in self.verification_history if v.method_used == method]
            total = len(method_results)
            successful = sum(1 for v in method_results if v.is_success)
            method_stats[method] = successful / total if total > 0 else 0

        return method_stats
