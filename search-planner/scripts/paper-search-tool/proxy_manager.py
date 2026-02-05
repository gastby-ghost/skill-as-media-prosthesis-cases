#!/usr/bin/env python3
"""
代理池管理器
从 juliang_ip API 获取代理并管理其生命周期
"""
import os
import time
import httpx
import logging
from typing import Optional, Dict
from datetime import datetime, timedelta
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

logger = logging.getLogger('proxy_manager')


class ProxyManager:
    """代理池管理器"""

    def __init__(self, proxy_lifetime: int = 300, max_failures: int = 20):
        """
        初始化代理管理器

        :param proxy_lifetime: 代理生命周期（秒），默认 5 分钟
        :param max_failures: 最大失败次数，超过后获取新代理
        """
        self.proxy_lifetime = proxy_lifetime
        self.max_failures = max_failures
        self._current_proxy: Optional[Dict] = None
        self._proxy_expires_at: Optional[datetime] = None
        self._failure_count = 0
        self._api_url = os.getenv('juliang_api')

        if not self._api_url:
            logger.warning("未设置 juliang_api 环境变量，代理功能将不可用")

    def get_proxy(self) -> Optional[Dict]:
        """
        获取当前可用的代理

        如果当前代理过期或失败次数过多，会自动获取新代理

        :return: 代理字典，包含 server, port, proxy 等字段
        """
        # 如果没有配置 API，返回 None
        if not self._api_url:
            return None

        # 检查当前代理是否可用
        if self._is_proxy_valid():
            return self._current_proxy

        # 获取新代理
        return self._fetch_new_proxy()

    def _is_proxy_valid(self) -> bool:
        """检查当前代理是否仍然有效"""
        if not self._current_proxy:
            return False

        # 检查是否过期
        if self._proxy_expires_at and datetime.now() > self._proxy_expires_at:
            logger.info("代理已过期，需要获取新代理")
            return False

        # 检查失败次数
        if self._failure_count >= self.max_failures:
            logger.info(f"代理失败次数过多 ({self._failure_count}/{self.max_failures})，需要获取新代理")
            return False

        return True

    def _fetch_new_proxy(self) -> Optional[Dict]:
        """
        从 API 获取新代理

        API 返回格式：ip:port:username:password（账号密码认证）
        兼容旧格式：ip:port（IP白名单认证）

        :return: 代理字典或 None（如果获取失败）
        """
        if not self._api_url:
            logger.error("未配置代理 API URL")
            return None

        try:
            logger.info(f"正在从 {self._api_url} 获取新代理...")
            response = httpx.get(self._api_url, timeout=30)
            response.raise_for_status()

            # 解析响应
            proxy_text = response.text.strip()
            if not proxy_text:
                logger.error("API 返回空代理")
                return None

            # 解析代理信息
            parts = proxy_text.split(':')

            # 支持两种格式
            # 新格式（账号密码认证）：ip:port:username:password（4部分）
            # 旧格式（IP白名单认证）：ip:port（2部分）
            if len(parts) == 4:
                # 新格式：账号密码认证
                server, port, username, password = parts
                proxy_dict = {
                    'server': server,
                    'port': port,
                    'username': username,
                    'password': password,
                    'proxy': f"{server}:{port}"
                }
                logger.info(f"✓ 获取新代理成功（账号密码认证）: {server}:{port}")
            elif len(parts) == 2:
                # 旧格式：IP白名单认证
                server, port = parts[0], parts[1]
                proxy_dict = {
                    'server': server,
                    'port': port,
                    'proxy': f"{server}:{port}"
                }
                logger.info(f"✓ 获取新代理成功（IP白名单认证）: {server}:{port}")
            else:
                logger.error(f"无效的代理格式: {proxy_text}（期望 ip:port 或 ip:port:username:password）")
                return None

            # 更新当前代理
            self._current_proxy = proxy_dict
            self._proxy_expires_at = datetime.now() + timedelta(seconds=self.proxy_lifetime)
            self._failure_count = 0

            logger.info(f"  有效期 {self.proxy_lifetime} 秒")
            return proxy_dict

        except httpx.TimeoutException:
            logger.error("获取代理超时")
            return None
        except httpx.HTTPError as e:
            logger.error(f"获取代理失败: {e}")
            return None
        except Exception as e:
            logger.error(f"获取代理时发生未知错误: {e}")
            return None

    def mark_proxy_success(self):
        """标记代理使用成功，重置失败计数"""
        if self._failure_count > 0:
            logger.debug(f"代理使用成功，重置失败计数 (之前: {self._failure_count})")
        self._failure_count = 0

    def mark_proxy_failed(self, proxy_dict: Dict):
        """
        标记代理失败

        :param proxy_dict: 失败的代理字典
        """
        # 只标记当前代理的失败
        if self._current_proxy and proxy_dict == self._current_proxy:
            self._failure_count += 1
            logger.warning(f"代理失败计数: {self._failure_count}/{self.max_failures}")

    def force_refresh(self):
        """强制刷新代理"""
        logger.info("强制刷新代理")
        self._current_proxy = None
        self._proxy_expires_at = None
        self._failure_count = 0

    @property
    def is_enabled(self) -> bool:
        """检查代理是否已启用"""
        return bool(self._api_url)


# 测试代码
if __name__ == '__main__':
    # 设置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    print("=== 代理管理器测试 ===\n")

    # 创建代理管理器
    manager = ProxyManager(proxy_lifetime=300, max_failures=20)

    if not manager.is_enabled:
        print("❌ 代理未启用（未设置 juliang_api 环境变量）")
        exit(1)

    # 获取代理
    print("\n1. 获取新代理:")
    proxy = manager.get_proxy()
    if proxy:
        print(f"✓ 代理信息: {proxy}")
    else:
        print("❌ 获取代理失败")
        exit(1)

    # 测试重用代理
    print("\n2. 再次获取代理（应该重用同一个）:")
    proxy2 = manager.get_proxy()
    if proxy2 == proxy:
        print(f"✓ 重用代理成功: {proxy2}")
    else:
        print(f"❌ 代理不一致: {proxy} vs {proxy2}")

    # 模拟多次失败
    print("\n3. 模拟代理失败:")
    for i in range(1, 22):
        manager.mark_proxy_failed(proxy)
        print(f"  失败次数: {i}/20")
        if i >= 20:
            new_proxy = manager.get_proxy()
            if new_proxy != proxy:
                print(f"✓ 失败次数达到限制，获取新代理: {new_proxy}")
                break
            else:
                print(f"❌ 未能获取新代理")

    # 测试成功重置
    print("\n4. 测试成功重置:")
    manager.mark_proxy_success()
    print(f"✓ 失败计数已重置: {manager._failure_count}")

    # 测试强制刷新
    print("\n5. 测试强制刷新:")
    manager.force_refresh()
    print(f"✓ 代理已刷新: {manager._current_proxy}")

    print("\n=== 测试完成 ===")
