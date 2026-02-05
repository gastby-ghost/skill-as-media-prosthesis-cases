#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
页面池模块 - 实现并发页面管理和批处理
单浏览器上下文 + 多页面并发，避免频繁创建/销毁浏览器实例
"""

import asyncio
from typing import List, Callable, Optional, Any
from playwright.async_api import Page, BrowserContext
from src.utils.logger import get_logger

logger = get_logger()


class PagePool:
    """
    页面池管理器

    核心功能:
    - 单浏览器上下文，多个并发页面
    - 信号量控制并发数量
    - 页面复用，减少创建开销
    - 批处理，降低内存压力
    - 错误隔离，单点失败不影响整批
    """

    def __init__(self, context: BrowserContext, pool_size: int = 5, request_delay: float = 0.5):
        """
        初始化页面池

        Args:
            context: Playwright 浏览器上下文（持久）
            pool_size: 并发页面数（默认5）
            request_delay: 请求延迟（秒）
        """
        self.context = context
        self.pool_size = pool_size
        self.request_delay = request_delay
        self.semaphore = asyncio.Semaphore(pool_size)
        self.available_pages: asyncio.Queue[Page] = asyncio.Queue()
        self.all_pages: List[Page] = []
        self._initialized = False

    async def _initialize_pool(self):
        """初始化页面池，预创建页面"""
        if self._initialized:
            return

        logger.info(f"初始化页面池，大小: {self.pool_size}")
        for i in range(self.pool_size):
            try:
                page = await self.context.new_page()
                await self.available_pages.put(page)
                self.all_pages.append(page)
                logger.debug(f"创建页面 {i+1}/{self.pool_size}")
            except Exception as e:
                logger.error(f"创建页面失败: {e}")

        self._initialized = True
        logger.info(f"页面池初始化完成，共 {len(self.all_pages)} 个页面")

    async def get_page(self) -> Page:
        """
        从池中获取一个页面

        Returns:
            Page: 可用的页面对象
        """
        if not self._initialized:
            await self._initialize_pool()

        page = await self.available_pages.get()
        logger.debug(f"获取页面: {page.url[:50] if page.url else 'new'}")
        return page

    async def return_page(self, page: Page):
        """
        将页面返回池中

        Args:
            page: 要返回的页面
        """
        # 清理页面状态
        try:
            # 可选: 清理 cookies, localStorage 等
            # await page.context.clear_cookies()
            pass
        except Exception as e:
            logger.debug(f"清理页面状态失败: {e}")

        await self.available_pages.put(page)
        logger.debug(f"返回页面到池中")

    async def close_all(self):
        """关闭所有页面"""
        logger.info(f"关闭页面池，共 {len(self.all_pages)} 个页面")

        for page in self.all_pages:
            try:
                await page.close()
            except Exception as e:
                logger.debug(f"关闭页面失败: {e}")

        self.all_pages.clear()
        self._initialized = False
        logger.info("页面池已关闭")

    async def _execute_with_page(self, search_func: Callable, query: str) -> Any:
        """
        使用页面执行搜索（内部方法）

        Args:
            search_func: 搜索函数
            query: 查询参数

        Returns:
            搜索结果
        """
        async with self.semaphore:
            page = await self.get_page()
            try:
                # 添加请求延迟
                if self.request_delay > 0:
                    await asyncio.sleep(self.request_delay)

                # 执行搜索
                result = await search_func(page, query)
                return result
            except Exception as e:
                logger.error(f"搜索失败 [{query[:30]}...]: {e}")
                return {"query": query, "error": str(e)}
            finally:
                await self.return_page(page)

    async def search_batch(
        self,
        queries: List[str],
        search_func: Callable,
        batch_size: int = 10,
        show_progress: bool = False
    ) -> List[Any]:
        """
        批量并发搜索

        Args:
            queries: 查询列表
            search_func: 搜索函数 (signature: async def search_func(page: Page, query: str) -> dict)
            batch_size: 每批处理数量
            show_progress: 是否显示进度

        Returns:
            搜索结果列表
        """
        if not queries:
            return []

        total = len(queries)
        results = []
        success_count = 0
        error_count = 0

        logger.info(f"开始批量搜索: {total} 个查询，批大小: {batch_size}")

        # 分批处理
        for i in range(0, total, batch_size):
            batch = queries[i:i + batch_size]
            batch_num = i // batch_size + 1
            total_batches = (total + batch_size - 1) // batch_size

            logger.info(f"处理批次 {batch_num}/{total_batches}，大小: {len(batch)}")

            # 并发执行当前批次
            tasks = [self._execute_with_page(search_func, query) for query in batch]
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)

            # 处理批次结果
            for result in batch_results:
                if isinstance(result, Exception):
                    error_count += 1
                    results.append({"error": str(result)})
                elif isinstance(result, dict):
                    if result.get("error"):
                        error_count += 1
                    else:
                        success_count += 1
                    results.append(result)
                else:
                    results.append(result)

            # 显示进度
            completed = i + len(batch)
            if show_progress:
                rate = success_count / completed if completed > 0 else 0
                logger.info(
                    f"进度: [{completed}/{total}] "
                    f"成功: {success_count}, 失败: {error_count} "
                    f"成功率: {rate:.1%}"
                )

        logger.info(
            f"批量搜索完成: 总数 {total}, "
            f"成功 {success_count}, 失败 {error_count}, "
            f"成功率 {success_count/total:.1%}"
        )

        return results

    async def __aenter__(self):
        """异步上下文管理器入口"""
        await self._initialize_pool()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器退出"""
        await self.close_all()
