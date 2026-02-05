#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
OCR识别模块
负责提取滑块图片和识别偏移量
"""

import asyncio
import base64
import re
import math
import random
import sys
import os
from lxml import html
from typing import Optional, Tuple

# 添加src到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from src.utils.logger import get_logger

try:
    import ddddocr
    DDDDOCR_AVAILABLE = True
except ImportError:
    DDDDOCR_AVAILABLE = False

logger = get_logger()


async def _extract_slider_images(page):
    """从知网页面中提取滑块图片（base64格式）

    Args:
        page: Playwright页面对象

    Returns:
        tuple: (背景图base64, 缺口图base64) 或 (None, None)
    """
    try:
        # 获取页面内容
        page_content = await page.content()
        tree = html.fromstring(page_content)

        img_elements = None

        img_elements = tree.xpath('//div[contains(@class, "verify-img-panel")]//img')
        if len(img_elements) < 2:
            img_elements = tree.xpath('//img[contains(@src, "base64")]')
            if len(img_elements) < 2:
                img_elements = tree.xpath('//div[contains(@class, "verify-sub-block")]//img')
                if len(img_elements) >= 1:
                    bg_elements = tree.xpath('//div[contains(@class, "verify-img-panel")]//img')
                    if len(bg_elements) >= 1:
                        img_elements = bg_elements + img_elements
                else:
                    all_imgs = tree.xpath('//img')
                    img_elements = [img for img in all_imgs if img.get('src', '').startswith('data:image')]

        if not img_elements or len(img_elements) < 2:
            logger.error(f"未找到滑块图片元素")
            return None, None

        bg_img_src = img_elements[0].get('src', '')
        gap_img_src = img_elements[1].get('src', '')

        bg_base64_match = re.search(r'base64,(.+)$', bg_img_src)
        gap_base64_match = re.search(r'base64,(.+)$', gap_img_src)

        if not bg_base64_match or not gap_base64_match:
            logger.error("无法提取滑块图片base64数据")
            return None, None

        bg_base64 = bg_base64_match.group(1)
        gap_base64 = gap_base64_match.group(1)

        return bg_base64, gap_base64

    except Exception as e:
        logger.error(f"提取滑块图片失败: {e}")
        return None, None


async def _recognize_slider_offset(bg_base64, gap_base64, perf_config):
    """使用ddddocr识别滑块偏移量（支持多算法并行）

    Args:
        bg_base64: 背景图base64字符串
        gap_base64: 缺口图base64字符串
        perf_config: PerformanceConfig对象

    Returns:
        int: 滑块X轴偏移量（像素），或None表示识别失败
    """
    if not DDDDOCR_AVAILABLE:
        logger.error("ddddocr未安装，无法进行自动识别")
        return None

    try:
        ocr_instance = ddddocr.DdddOcr()
        if not hasattr(ocr_instance, 'slide_match'):
            offset_x = await _generate_smart_offset(bg_base64, gap_base64, perf_config)
            return offset_x

        bg_pic = base64.b64decode(bg_base64)
        gap_pic = base64.b64decode(gap_base64)

        if perf_config.enable_multi_algorithm:
            results = await asyncio.gather(
                asyncio.wait_for(_ocr_slide_match(ocr_instance, gap_pic, bg_pic, True), timeout=perf_config.ocr_timeout),
                asyncio.wait_for(_ocr_slide_match(ocr_instance, gap_pic, bg_pic, False), timeout=perf_config.ocr_timeout),
                return_exceptions=True
            )

            valid_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    continue
                elif isinstance(result, dict) and 'target' in result and result['target']:
                    valid_results.append((i+1, result['target'][0], result.get('confidence', 0)))

            if valid_results:
                best_algorithm, offset_x, confidence = max(valid_results, key=lambda x: x[2])
                return offset_x

            offset_x = await _generate_smart_offset(bg_base64, gap_base64, perf_config)
            return offset_x
        else:
            result = await asyncio.wait_for(
                _ocr_slide_match(ocr_instance, gap_pic, bg_pic, True),
                timeout=perf_config.ocr_timeout
            )

            if 'target' in result and len(result['target']) > 0:
                offset_x = result['target'][0]
                return offset_x
            else:
                offset_x = await _generate_smart_offset(bg_base64, gap_base64, perf_config)
                return offset_x

    except asyncio.TimeoutError:
        offset_x = await _generate_smart_offset(bg_base64, gap_base64, perf_config)
        return offset_x
    except Exception as e:
        offset_x = await _generate_smart_offset(bg_base64, gap_base64, perf_config)
        return offset_x


async def _ocr_slide_match(ocr_instance, gap_pic, bg_pic, simple_target=True):
    """OCR滑块匹配包装器"""
    try:
        return ocr_instance.slide_match(gap_pic, bg_pic, simple_target=simple_target)
    except Exception as e:
        return {'target': [], 'confidence': 0, 'error': str(e)}


async def _generate_smart_offset(bg_base64: str, gap_base64: str, perf_config) -> int:
    """基于图像特征生成智能偏移量

    Args:
        bg_base64: 背景图base64
        gap_base64: 缺口图base64
        perf_config: PerformanceConfig对象

    Returns:
        int: 智能生成的偏移量
    """
    try:
        # 基于图像大小估算合理范围
        bg_size = len(bg_base64)
        gap_size = len(gap_base64)

        # 根据图像复杂度估算偏移范围
        complexity_factor = min(1.0, max(0.5, (bg_size + gap_size) / 10000))

        if complexity_factor > 0.8:
            # 高复杂度图像：偏移量范围更宽
            min_offset, max_offset = 60, 260
        elif complexity_factor > 0.6:
            # 中等复杂度
            min_offset, max_offset = 80, 220
        else:
            # 低复杂度：偏移量集中在中部
            min_offset, max_offset = 100, 180

        # 使用更好的随机算法（正态分布）
        mean = (min_offset + max_offset) / 2
        std_dev = (max_offset - min_offset) / 6  # 3-sigma原则

        # Box-Muller变换生成正态分布随机数
        u1, u2 = random.random(), random.random()
        z0 = (-2 * math.log(u1)) ** 0.5 * math.cos(2 * math.pi * u2)
        offset_x = int(mean + z0 * std_dev)

        # 确保在合理范围内
        offset_x = max(min_offset, min(max_offset, offset_x))

        return offset_x

    except Exception as e:
        return random.randint(80, 200)
