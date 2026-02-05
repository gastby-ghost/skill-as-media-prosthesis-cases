#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
验证检测策略模块
实现智能的验证检测决策逻辑，包括自适应检测间隔
"""

import time
from typing import Tuple


class DetectionStrategy:
    """验证检测策略处理器

    负责决策何时进行验证检测，支持多种策略：
    - smart: 智能策略，基于历史检测频率调整
    - aggressive: 激进策略，每次都检测
    - minimal: 最小策略，仅在必要时检测
    """

    def __init__(self,
                 strategy: str = "smart",
                 base_interval: float = 3.0,
                 max_interval: float = 15.0,
                 min_interval: float = 1.0):
        """
        Args:
            strategy: 检测策略 ("smart", "aggressive", "minimal")
            base_interval: 基础检测间隔
            max_interval: 最大检测间隔
            min_interval: 最小检测间隔
        """
        self.strategy = strategy
        self.base_interval = base_interval
        self.max_interval = max_interval
        self.min_interval = min_interval

        # 状态跟踪
        self.consecutive_detections = 0
        self.consecutive_non_detections = 0
        self.last_check_time = 0

    def should_check(self, force_check: bool = False) -> Tuple[bool, float]:
        """
        智能决策是否需要进行验证检测

        Args:
            force_check: 是否强制检测（忽略自适应间隔）

        Returns:
            Tuple[bool, float]: (是否应该检测, 当前使用的检测间隔)
        """
        if force_check:
            return True, self.base_interval

        current_time = time.time()
        time_since_last_check = current_time - self.last_check_time

        # 基于策略的检测决策
        if self.strategy == "smart":
            # 智能策略：基于历史检测频率调整
            if self.consecutive_detections > 2:
                # 连续检测到验证，提高检测频率
                interval = max(self.base_interval * 0.5, self.min_interval)
            elif self.consecutive_non_detections > 5:
                # 连续未检测到验证，降低检测频率
                interval = min(self.base_interval * 2, self.max_interval)
            else:
                interval = self.base_interval

            return time_since_last_check >= interval, interval

        elif self.strategy == "aggressive":
            # 激进策略：每次都检测
            return True, self.base_interval

        elif self.strategy == "minimal":
            # 最小策略：仅在必要时检测
            return time_since_last_check >= self.max_interval, self.max_interval

        # 默认策略
        return True, self.base_interval

    def update_detection_result(self, detection_found: bool):
        """
        更新检测结果统计

        Args:
            detection_found: 是否检测到验证
        """
        if detection_found:
            self.consecutive_detections += 1
            self.consecutive_non_detections = 0
        else:
            self.consecutive_non_detections += 1
            self.consecutive_detections = 0

        self.last_check_time = time.time()

    def reset(self):
        """重置策略状态"""
        self.consecutive_detections = 0
        self.consecutive_non_detections = 0
        self.last_check_time = 0

    def get_stats(self) -> dict:
        """
        获取策略统计信息

        Returns:
            dict: 包含连续检测次数和连续未检测次数的统计
        """
        return {
            'consecutive_detections': self.consecutive_detections,
            'consecutive_non_detections': self.consecutive_non_detections
        }

    def update_strategy(self, new_strategy: str):
        """
        更新检测策略

        Args:
            new_strategy: 新的检测策略
        """
        self.strategy = new_strategy
