#!/usr/bin/env python3
"""
YAML 格式转换工具
将旧格式（CNKI/Semantic Scholar）转换为统一格式
"""
import argparse
import shutil
import yaml
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Tuple


class YAMLFormatConverter:
    """YAML 格式转换器"""

    def __init__(self, backup: bool = True, dry_run: bool = False):
        """
        初始化转换器

        Args:
            backup: 是否备份原文件
            dry_run: 是否仅显示转换计划而不实际执行
        """
        self.backup = backup
        self.dry_run = dry_run
        self.stats = {
            'total': 0,
            'converted': 0,
            'skipped': 0,
            'errors': 0
        }

    def detect_format(self, data: Dict[str, Any]) -> str:
        """
        检测 YAML 文件格式

        Returns:
            'cnki_old', 's2_old', 'unified', 或 'unknown'
        """
        if 'metadata' not in data:
            return 'unknown'

        metadata = data['metadata']

        # 检测统一格式
        if 'generated_at' in metadata and 'total_searches' in metadata:
            return 'unified'

        # 检测 CNKI 旧格式
        if 'scraped_at' in metadata and 'total_expressions' in metadata:
            return 'cnki_old'

        # 检测 Semantic Scholar 旧格式
        if 'total_searches' in metadata and 'total_articles' in metadata:
            # 检查 articles 字段结构
            if 'search_expressions' in data and len(data['search_expressions']) > 0:
                expr = data['search_expressions'][0]
                if 'articles' in expr and len(expr['articles']) > 0:
                    article = expr['articles'][0]
                    # 如果 bibtex 在顶层，可能是旧格式
                    if 'bibtex' in article and 'detail' in article:
                        # 检查 authors 是否在 detail 内（旧格式特征）
                        detail = article.get('detail', {})
                        if 'authors' not in article and 'authors' not in detail:
                            # S2 旧格式：authors 在 bibtex 字符串中，不在独立字段
                            return 's2_old'

        return 'unknown'

    def convert_cnki_old_to_unified(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        转换 CNKI 旧格式到统一格式

        转换规则：
        - metadata.scraped_at → metadata.generated_at
        - metadata.total_expressions → metadata.total_searches
        - search_expressions[].scraped_count → search_expressions[].total
        - 添加 source: 'cnki'
        - articles: 保持结构（CNKI 已经是 authors/detail 分离）
        """
        unified = {
            'search_expressions': [],
            'metadata': {
                'generated_at': data['metadata'].get('scraped_at', datetime.now().isoformat()),
                'total_searches': data['metadata'].get('total_expressions', len(data.get('search_expressions', []))),
                'total_articles': 0  # 稍后计算
            }
        }

        total_articles = 0
        for expr in data.get('search_expressions', []):
            unified_expr = {
                'source': 'cnki',
                'expression': expr.get('expression', ''),
                'execution_time': expr.get('execution_time', datetime.now().isoformat()),
                'total': expr.get('scraped_count', len(expr.get('articles', []))),
                'articles': self._normalize_cnki_articles(expr.get('articles', []))
            }
            unified['search_expressions'].append(unified_expr)
            total_articles += unified_expr['total']

        unified['metadata']['total_articles'] = total_articles
        return unified

    def _normalize_cnki_articles(self, articles: List[Dict]) -> List[Dict]:
        """标准化 CNKI 文章数据"""
        normalized = []
        for article in articles:
            normalized_article = {}

            # 顶层字段
            for key in ['title', 'url', 'journal', 'grade', 'reason']:
                if key in article:
                    normalized_article[key] = article[key]

            # 处理 detail
            detail = article.get('detail', {})
            new_detail = {}

            # abstract 和 keywords 保留在 detail 中
            if 'abstract' in detail:
                new_detail['abstract'] = detail['abstract']
            if 'keywords' in detail:
                new_detail['keywords'] = detail['keywords']

            # authors 移到顶层（优先从顶层获取，否则从 detail 获取）
            if 'authors' in article:
                normalized_article['authors'] = article['authors']
            elif 'authors' in detail:
                normalized_article['authors'] = detail['authors']

            # year 移到顶层（优先从顶层获取，否则从 detail 获取）
            if 'year' in article:
                normalized_article['year'] = article['year']
            elif 'year' in detail:
                normalized_article['year'] = detail['year']

            # bibtex 移到顶层（优先从顶层获取，否则从 detail 获取）
            if 'bibtex' in article:
                normalized_article['bibtex'] = article['bibtex']
            elif 'bibtex' in detail:
                normalized_article['bibtex'] = detail['bibtex']

            # 保留其他 detail 字段
            for key, value in detail.items():
                if key not in ['abstract', 'keywords', 'authors', 'year', 'bibtex']:
                    new_detail[key] = value

            if new_detail:
                normalized_article['detail'] = new_detail

            normalized.append(normalized_article)

        return normalized

    def convert_s2_old_to_unified(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        转换 Semantic Scholar 旧格式到统一格式

        转换规则：
        - 保持 metadata 结构（已经是 total_searches/total_articles）
        - 添加 source: 'semanticscholar'
        - articles: 从 bibtex 提取 authors，将 year 移到顶层
        """
        unified = {
            'search_expressions': [],
            'metadata': {
                'generated_at': data['metadata'].get('generated_at', datetime.now().isoformat()),
                'total_searches': data['metadata'].get('total_searches', len(data.get('search_expressions', []))),
                'total_articles': data['metadata'].get('total_articles', 0)
            }
        }

        for expr in data.get('search_expressions', []):
            unified_expr = {
                'source': 'semanticscholar',
                'expression': expr.get('expression', ''),
                'execution_time': expr.get('execution_time', datetime.now().isoformat()),
                'total': expr.get('total', len(expr.get('articles', []))),
                'articles': self._normalize_s2_articles(expr.get('articles', []))
            }
            unified['search_expressions'].append(unified_expr)

        return unified

    def _normalize_s2_articles(self, articles: List[Dict]) -> List[Dict]:
        """标准化 Semantic Scholar 文章数据"""
        normalized = []
        for article in articles:
            normalized_article = {}

            # 顶层字段
            for key in ['title', 'url', 'journal', 'bibtex', 'grade', 'reason']:
                if key in article:
                    normalized_article[key] = article[key]

            # 从 bibtex 提取 authors（如果还没有）
            if 'authors' not in article and 'bibtex' in article:
                authors = self._extract_authors_from_bibtex(article['bibtex'])
                if authors:
                    normalized_article['authors'] = authors

            # 处理 detail
            detail = article.get('detail', {})
            new_detail = {}

            # abstract 和 keywords 保留在 detail 中
            if 'abstract' in detail:
                new_detail['abstract'] = detail['abstract']
            if 'keywords' in detail:
                new_detail['keywords'] = detail['keywords']

            # year 从 detail 移到顶层
            if 'year' in detail:
                normalized_article['year'] = detail['year']

            # 如果 authors 还在 detail 中，也移到顶层
            if 'authors' not in normalized_article and 'authors' in detail:
                normalized_article['authors'] = detail['authors']

            if new_detail:
                normalized_article['detail'] = new_detail

            normalized.append(normalized_article)

        return normalized

    def _extract_authors_from_bibtex(self, bibtex: str) -> List[str]:
        """从 BibTeX 字符串提取作者列表"""
        import re

        # 提取 author 字段
        match = re.search(r'author\s*=\s*\{([^}]+)\}', bibtex)
        if match:
            authors_str = match.group(1)
            # 分割作者（通常用 " and " 连接）
            authors = [a.strip() for a in authors_str.split(' and ')]
            return authors

        return []

    def convert_file(self, yaml_file: Path) -> Tuple[bool, str]:
        """
        转换单个 YAML 文件

        Returns:
            (是否转换成功, 消息)
        """
        try:
            with open(yaml_file, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            format_type = self.detect_format(data)

            if format_type == 'unified':
                return False, '已是统一格式，跳过'

            if format_type == 'unknown':
                return False, '无法识别格式，跳过'

            # 转换
            if format_type == 'cnki_old':
                unified_data = self.convert_cnki_old_to_unified(data)
            elif format_type == 's2_old':
                unified_data = self.convert_s2_old_to_unified(data)
            else:
                return False, f'不支持的格式类型: {format_type}'

            # 备份原文件
            if self.backup and not self.dry_run:
                backup_file = yaml_file.with_suffix('.yaml.bak')
                shutil.copy2(yaml_file, backup_file)

            # 写入新格式
            if not self.dry_run:
                with open(yaml_file, 'w', encoding='utf-8') as f:
                    yaml.dump(unified_data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

            return True, f'转换成功: {format_type} → unified'

        except Exception as e:
            return False, f'转换失败: {str(e)}'

    def convert_directory(self, directory: Path, pattern: str = "*.yaml") -> Dict[str, Any]:
        """
        转换目录下所有 YAML 文件

        Args:
            directory: 目录路径
            pattern: 文件匹配模式

        Returns:
            转换统计信息
        """
        yaml_files = list(directory.rglob(pattern))

        print(f"\n找到 {len(yaml_files)} 个 YAML 文件")
        print(f"{'='*60}\n")

        for yaml_file in yaml_files:
            relative_path = yaml_file.relative_to(directory)

            print(f"处理: {relative_path}")

            converted, message = self.convert_file(yaml_file)

            self.stats['total'] += 1

            if converted:
                self.stats['converted'] += 1
                print(f"  ✓ {message}")
            else:
                if '跳过' in message:
                    self.stats['skipped'] += 1
                else:
                    self.stats['errors'] += 1
                print(f"  ○ {message}")

        return self.stats


def main():
    parser = argparse.ArgumentParser(
        description='YAML 格式转换工具 - 将旧格式转换为统一格式',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 转换目录下所有 YAML 文件
  %(prog)s --dir topics/人机物共进化传播史/planning

  # 不备份原文件
  %(prog)s --dir topics/人机物共进化传播史/planning --no-backup

  # 仅显示转换计划（不实际执行）
  %(prog)s --dir topics/人机物共进化传播史/planning --dry-run

  # 转换单个文件
  %(prog)s --file path/to/file.yaml
        """
    )

    parser.add_argument(
        '--dir', '-d',
        help='要转换的目录路径'
    )

    parser.add_argument(
        '--file', '-f',
        help='要转换单个文件路径'
    )

    parser.add_argument(
        '--no-backup',
        action='store_true',
        help='不备份原文件（默认会备份）'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='仅显示转换计划，不实际修改文件'
    )

    args = parser.parse_args()

    # 验证参数
    if not args.dir and not args.file:
        parser.error('必须指定 --dir 或 --file 参数')

    converter = YAMLFormatConverter(
        backup=not args.no_backup,
        dry_run=args.dry_run
    )

    print("="*60)
    print("YAML 格式转换工具")
    print("="*60)
    print(f"备份原文件: {not args.no_backup}")
    print(f"仅预览: {args.dry_run}")
    print("="*60)

    if args.dry_run:
        print("\n⚠️  预览模式 - 不会实际修改文件\n")

    # 执行转换
    if args.file:
        print(f"\n转换单个文件: {args.file}")
        converted, message = converter.convert_file(Path(args.file))
        if converted:
            print(f"\n✓ {message}")
        else:
            print(f"\n○ {message}")
    else:
        stats = converter.convert_directory(Path(args.dir))

        # 打印统计信息
        print(f"\n{'='*60}")
        print("转换统计")
        print(f"{'='*60}")
        print(f"总文件数: {stats['total']}")
        print(f"已转换: {stats['converted']}")
        print(f"已跳过: {stats['skipped']}")
        print(f"错误数: {stats['errors']}")
        print(f"{'='*60}\n")


if __name__ == '__main__':
    main()
