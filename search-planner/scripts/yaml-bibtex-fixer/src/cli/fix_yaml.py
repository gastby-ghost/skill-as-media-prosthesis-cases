#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YAML BibTeX 修复命令

读取 YAML 文件，找到中文文章，通过 CNKI 搜索补全 BibTeX 信息
"""

import click
import yaml
import asyncio
import re
from pathlib import Path
from src.scraper.cnki_searcher import CNKISearcher
from src.utils.logger import get_logger

logger = get_logger()


def is_chinese_article(article: dict) -> bool:
    """
    判断是否为中文文章

    Args:
        article: 文章字典

    Returns:
        是否为中文文章
    """
    # 检查标题是否包含中文字符
    title = article.get('title', '')
    if title and re.search(r'[\u4e00-\u9fff]', title):
        return True

    # 检查作者是否包含中文字符
    authors = article.get('authors', [])
    if authors:
        for author in authors:
            if re.search(r'[\u4e00-\u9fff]', author):
                return True

    return False


def is_bibtex_incomplete(bibtex: str) -> bool:
    """
    判断 BibTeX 是否不完整

    Args:
        bibtex: BibTeX 字符串

    Returns:
        是否不完整
    """
    if not bibtex or bibtex.startswith('%'):
        return True

    # 检查是否缺少关键字段
    required_fields = ['year', 'pages']
    for field in required_fields:
        if field not in bibtex.lower():
            return True

    return False


@click.command()
@click.argument('yaml_file', type=click.Path(exists=True))
@click.option('--headless/--no-headless', default=True, help='Run browser in headless mode')
@click.option('--dry-run', is_flag=True, help='只显示会修改什么，不实际修改文件')
def fix_yaml(yaml_file, headless, dry_run):
    """
    修复 YAML 文件中的 BibTeX 信息（统一格式）

    读取 YAML 文件，找到中文文章且 BibTeX 不完整的条目，
    通过 CNKI 搜索补全 BibTeX 信息（year, number, pages, doi）

    统一格式：
    - year/bibtex 在顶层
    - detail 仅包含 abstract/keywords
    """
    async def fix():
        # Convert to Path object
        yaml_file_path = Path(yaml_file)
        logger.info(f"正在处理文件: {yaml_file_path}")

        # 读取 YAML 文件
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        if not isinstance(data, list):
            logger.error("YAML 文件格式错误：根节点应该是列表")
            return

        # 统计
        total_articles = len(data)
        chinese_articles = []
        incomplete_articles = []

        for i, article in enumerate(data):
            if is_chinese_article(article):
                chinese_articles.append(i)
                bibtex = article.get('bibtex', '')
                if is_bibtex_incomplete(bibtex):
                    incomplete_articles.append(i)

        logger.info(f"总文章数: {total_articles}")
        logger.info(f"中文文章数: {len(chinese_articles)}")
        logger.info(f"BibTeX 不完整的中文文章: {len(incomplete_articles)}")

        if dry_run:
            logger.info("\n=== Dry Run 模式 ===")
            logger.info("以下文章将被修复:")
            for idx in incomplete_articles:
                article = data[idx]
                logger.info(f"  [{idx}] {article.get('title', 'N/A')[:50]}...")
            logger.info("\n使用 --no-dry-run 参数执行实际修复")
            return

        # 如果没有需要修复的文章
        if not incomplete_articles:
            logger.info("没有需要修复的文章")
            return

        # 初始化搜索器
        searcher = CNKISearcher(headless=headless, output_file='temp_fix.json')

        # 修复每篇文章
        fixed_count = 0
        for idx in incomplete_articles:
            article = data[idx]
            title = article.get('title', '')

            logger.info(f"\n[{idx+1}/{len(incomplete_articles)}] 正在搜索: {title[:50]}...")

            # 搜索文章
            result = await searcher.search(title)

            if result and result.get('bibtex'):
                old_bibtex = article.get('bibtex', '')
                result_bibtex = result['bibtex']

                # 检查 BibTeX 是否包含年份
                has_year_in_bibtex = 'year' in result_bibtex.lower()

                # 如果 BibTeX 中没有年份，但 result 中有年份和作者，重新生成完整的 BibTeX
                if not has_year_in_bibtex and (result.get('year') or result.get('authors')):
                    from src.parser.citation_converter import CitationConverter

                    converter = CitationConverter()
                    enhanced_bibtex = converter.create_bibtex_from_metadata(
                        title=result.get('title', article.get('title', '')),
                        authors=result.get('authors', []),
                        journal=result.get('journal', article.get('journal', '')),
                        year=result.get('year', ''),
                    )

                    # 使用增强的 BibTeX（如果生成成功且非空）
                    if enhanced_bibtex and not enhanced_bibtex.startswith('%'):
                        result_bibtex = enhanced_bibtex
                        logger.info(f"  增强了 BibTeX（添加年份/作者）")

                # 更新 bibtex（统一格式：在顶层）
                article['bibtex'] = result_bibtex

                # 同时更新其他字段（统一格式：year/authors 在顶层）
                # 更新 year（如果有值且原文章没有）
                result_year = result.get('year', '')
                if result_year and not article.get('year'):
                    article['year'] = result_year

                # 更新 authors（如果有值且原文章没有）
                result_authors = result.get('authors', [])
                if result_authors and not article.get('authors'):
                    article['authors'] = result_authors

                # 更新 journal（如果有值且原文章没有）
                result_journal = result.get('journal', '')
                if result_journal and not article.get('journal'):
                    article['journal'] = result_journal

                logger.info(f"  ✓ 已更新 BibTeX")
                logger.info(f"  旧: {old_bibtex[:50] if old_bibtex else 'N/A'}...")
                logger.info(f"  新: {result['bibtex'][:100]}...")
                fixed_count += 1
            else:
                logger.warning(f"  ✗ 搜索失败: {title[:50]}...")

        # 保存修复后的文件
        if fixed_count > 0:
            # 备份原文件
            backup_file = yaml_file_path.with_suffix('.yaml.bak')
            with open(backup_file, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True)
            logger.info(f"\n已备份原文件到: {backup_file}")

            # 保存修复后的文件
            with open(yaml_file_path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True)
            logger.info(f"已更新文件: {yaml_file_path}")
            logger.info(f"成功修复: {fixed_count} 篇文章")
        else:
            logger.info("没有成功修复任何文章")

    asyncio.run(fix())


# 将命令添加到现有的 CLI
def register_fix_command(cli):
    """注册 fix-yaml 命令到 CLI"""
    cli.add_command(fix_yaml)
    return fix_yaml
