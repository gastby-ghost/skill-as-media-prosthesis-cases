#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF批处理命令 - 从PDF目录批量提取引用
支持从文件名提取标题，使用页面池并发搜索
"""

import asyncio
import click
from pathlib import Path
from typing import List
from src.scraper.cnki_searcher import CNKISearcher
from src.utils.logger import get_logger

logger = get_logger()


def extract_title_from_pdf(pdf_path: str) -> str:
    """
    从PDF文件名提取标题

    文件名格式: 2015_No.01_新质生产力赋能乡村文化振兴.pdf
    提取: 新质生产力赋能乡村文化振兴

    Args:
        pdf_path: PDF文件路径

    Returns:
        提取的标题字符串
    """
    filename = Path(pdf_path).stem
    parts = filename.split('_', 2)

    if len(parts) >= 3:
        # 格式: YYYY_No.XX_Title
        return parts[2]
    elif len(parts) == 2:
        # 格式: YYYY_Title 或 No.XX_Title
        return parts[1]
    else:
        # 回退: 返回整个文件名（不含扩展名）
        return filename


def scan_pdf_directory(pdf_dir: str) -> List[Path]:
    """
    扫描PDF目录，返回所有PDF文件路径

    Args:
        pdf_dir: PDF目录路径

    Returns:
        PDF文件路径列表
    """
    pdf_path = Path(pdf_dir)
    if not pdf_path.exists():
        raise click.ClickException(f"Directory not found: {pdf_dir}")

    if not pdf_path.is_dir():
        raise click.ClickException(f"Not a directory: {pdf_dir}")

    # 递归查找所有PDF文件
    pdf_files = list(pdf_path.glob('**/*.pdf'))
    logger.info(f"Found {len(pdf_files)} PDF files in {pdf_dir}")

    return pdf_files


@click.command()
@click.argument('pdf_dir', type=click.Path(exists=True))
@click.option('--pool-size', '-s', default=5, help='并发页面数 (默认: 5)')
@click.option('--output', '-o', default='citations.json', help='输出文件路径 (默认: citations.json)')
@click.option('--headless/--no-headless', default=True, help='是否使用无头模式 (默认: 是)')
def pdf_batch(pdf_dir: str, pool_size: int, output: str, headless: bool):
    """
    批量处理PDF目录，提取CNKI引用

    PDF文件名格式: YYYY_No.XX_Title.pdf

    示例:

        # 处理单个目录
        python main.py pdf-batch /path/to/pdfs

        # 自定义并发数
        python main.py pdf-batch /path/to/pdfs --pool-size 10

        # 非无头模式（调试用）
        python main.py pdf-batch /path/to/pdfs --no-headless

        # 指定输出文件
        python main.py pdf-batch /path/to/pdfs -o results.json
    """
    click.echo(f"PDF批量处理模式")
    click.echo(f"目录: {pdf_dir}")
    click.echo(f"并发页面数: {pool_size}")
    click.echo(f"输出文件: {output}")
    click.echo(f"无头模式: {headless}")
    click.echo()

    # 扫描PDF文件
    click.echo(f"扫描PDF文件...")
    pdf_files = scan_pdf_directory(pdf_dir)

    if not pdf_files:
        click.echo("未找到PDF文件", err=True)
        return

    click.echo(f"找到 {len(pdf_files)} 个PDF文件")

    # 提取标题
    click.echo(f"从文件名提取标题...")
    queries = [extract_title_from_pdf(f) for f in pdf_files]

    # 显示前几个示例
    click.echo("\n文件名提取示例:")
    for i in range(min(3, len(pdf_files))):
        click.echo(f"  {pdf_files[i].name} -> {queries[i]}")
    click.echo()

    # 执行批量搜索
    click.echo(f"开始批量搜索...")
    click.echo(f"浏览器配置: 单实例 + {pool_size}页面并发")
    click.echo()

    searcher = CNKISearcher(headless=headless, output_file=output)

    # 运行异步搜索
    results = asyncio.run(searcher.search_multiple(queries, pool_size=pool_size))

    # 统计结果
    total = len(results)
    success = sum(1 for r in results if r and r.get('bibtex'))
    errors = sum(1 for r in results if r and r.get('error'))
    failed = total - success - errors

    # 显示结果摘要
    click.echo()
    click.echo("=" * 60)
    click.echo("结果摘要:")
    click.echo(f"  总PDF数: {total}")
    click.echo(f"  成功提取引用: {success}")
    click.echo(f"  失败: {failed}")
    click.echo(f"  错误: {errors}")
    if total > 0:
        click.echo(f"  成功率: {success/total:.1%}")
    click.echo("=" * 60)
    click.echo(f"\n结果已保存到: {output}")

    # 显示失败的文件（如果有）
    if errors > 0:
        click.echo("\n失败的文件:")
        for i, (pdf, result) in enumerate(zip(pdf_files, results)):
            if result and result.get('error'):
                error_msg = result.get('error', 'Unknown error')
                click.echo(f"  [{i+1}] {pdf.name}: {error_msg}")
                if i >= 9:  # 只显示前10个
                    remaining = sum(1 for r in results if r and r.get('error')) - 10
                    if remaining > 0:
                        click.echo(f"  ... 还有 {remaining} 个失败")
                    break


# 如果直接运行此文件
if __name__ == '__main__':
    pdf_batch()
