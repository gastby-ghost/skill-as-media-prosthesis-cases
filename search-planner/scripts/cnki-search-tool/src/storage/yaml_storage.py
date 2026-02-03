#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YAML存储模块 - 用于存储高级搜索结果
支持中文编码和增量追加
"""

import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger()


class YAMLStorage:
    """
    YAML存储管理器

    支持保存和加载高级搜索结果，自动处理中文编码
    """

    def __init__(self, filepath: str):
        """
        初始化存储器

        Args:
            filepath: YAML文件路径
        """
        self.filepath = Path(filepath)
        logger.debug(f"初始化YAML存储: {self.filepath}")

    def save(self, data: Dict[str, Any]) -> bool:
        """
        保存数据到YAML文件

        Args:
            data: 要保存的数据字典

        Returns:
            是否成功保存
        """
        try:
            # 确保目录存在
            self.filepath.parent.mkdir(parents=True, exist_ok=True)

            # 使用allow_unicode=True确保中文正确编码
            with open(self.filepath, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

            logger.info(f"数据已保存到: {self.filepath}")
            return True

        except Exception as e:
            logger.error(f"保存YAML失败: {e}")
            return False

    def load(self) -> Optional[Dict[str, Any]]:
        """
        从YAML文件加载数据

        Returns:
            加载的数据字典，失败返回None
        """
        try:
            if not self.filepath.exists():
                logger.warning(f"文件不存在: {self.filepath}")
                return None

            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            logger.info(f"数据已从 {self.filepath} 加载")
            return data

        except Exception as e:
            logger.error(f"加载YAML失败: {e}")
            return None

    def append_results(self, new_expressions: List[Dict[str, Any]]) -> bool:
        """
        追加新的搜索结果到现有数据

        Args:
            new_expressions: 新的搜索表达式结果列表

        Returns:
            是否成功追加
        """
        try:
            # 加载现有数据
            data = self.load()
            if data is None:
                # 创建新数据结构
                data = {
                    'search_expressions': [],
                    'metadata': self._create_metadata()
                }

            # 追加新结果
            data['search_expressions'].extend(new_expressions)

            # 更新元数据
            data['metadata'] = self._update_metadata(data['metadata'], new_expressions)

            # 保存更新后的数据
            return self.save(data)

        except Exception as e:
            logger.error(f"追加结果失败: {e}")
            return False

    def save_search_results(
        self,
        search_expressions: List[Dict[str, Any]],
        success_count: int = 0,
        error_count: int = 0
    ) -> bool:
        """
        保存完整的搜索结果

        Args:
            search_expressions: 搜索表达式结果列表
            success_count: 成功数量
            error_count: 错误数量

        Returns:
            是否成功保存
        """
        try:
            data = {
                'search_expressions': search_expressions,
                'metadata': {
                    'scraped_at': datetime.now().isoformat(),
                    'total_expressions': len(search_expressions),
                    'total_articles': sum(expr.get('scraped_count', 0) for expr in search_expressions),
                    'success_count': success_count,
                    'error_count': error_count
                }
            }

            return self.save(data)

        except Exception as e:
            logger.error(f"保存搜索结果失败: {e}")
            return False

    def _create_metadata(self) -> Dict[str, Any]:
        """创建初始元数据"""
        return {
            'scraped_at': datetime.now().isoformat(),
            'total_expressions': 0,
            'total_articles': 0,
            'success_count': 0,
            'error_count': 0
        }

    def _update_metadata(
        self,
        existing_metadata: Dict[str, Any],
        new_expressions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """更新元数据"""
        return {
            'scraped_at': datetime.now().isoformat(),
            'total_expressions': existing_metadata.get('total_expressions', 0) + len(new_expressions),
            'total_articles': existing_metadata.get('total_articles', 0) + sum(
                expr.get('scraped_count', 0) for expr in new_expressions
            ),
            'success_count': existing_metadata.get('success_count', 0) + sum(
                1 for expr in new_expressions if not expr.get('error')
            ),
            'error_count': existing_metadata.get('error_count', 0) + sum(
                1 for expr in new_expressions if expr.get('error')
            )
        }

    def get_statistics(self) -> Optional[Dict[str, Any]]:
        """
        获取存储文件的统计信息

        Returns:
            统计信息字典
        """
        data = self.load()
        if data is None:
            return None

        metadata = data.get('metadata', {})
        return {
            'total_expressions': metadata.get('total_expressions', 0),
            'total_articles': metadata.get('total_articles', 0),
            'success_count': metadata.get('success_count', 0),
            'error_count': metadata.get('error_count', 0),
            'scraped_at': metadata.get('scraped_at', '')
        }
