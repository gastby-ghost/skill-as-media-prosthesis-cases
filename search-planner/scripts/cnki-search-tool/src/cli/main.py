import click
import asyncio
from pathlib import Path
from src.scraper.cnki_searcher import CNKISearcher
from src.scraper.advanced_search_scraper import AdvancedSearchScraper
from src.storage.json_storage import JSONStorage
from src.utils.logger import get_logger
from src.cli.pdf_batch import pdf_batch

logger = get_logger()


@click.group()
@click.option('--headless/--no-headless', default=True, help='Run browser in headless mode (default: YES)')
@click.option('--output', '-o', default='citations.json', help='Output JSON file')
@click.pass_context
def cli(ctx, headless, output):
    """CNKI Citation Converter - Search articles and convert citations to BibTeX"""
    ctx.ensure_object(dict)
    ctx.obj['headless'] = headless
    ctx.obj['output'] = output


# Register pdf-batch command
cli.add_command(pdf_batch)


@cli.command()
@click.argument('query')
@click.pass_context
def search(ctx, query):
    """Search for an article and extract citation"""
    headless = ctx.obj['headless']
    output = ctx.obj['output']

    async def run_search():
        searcher = CNKISearcher(headless=headless, output_file=output)
        result = await searcher.search(query)

        if result:
            click.echo(f"\nTitle: {result.get('title', 'N/A')}")
            click.echo(f"Journal: {result.get('journal', 'N/A')}")
            click.echo(f"Year: {result.get('year', 'N/A')}")
            click.echo(f"\nBibTeX:\n{result.get('bibtex', 'N/A')}")
            click.echo(f"\nSaved to: {output}")
        else:
            click.echo("No citation found", err=True)

    asyncio.run(run_search())


@cli.command()
@click.argument('input_file', type=click.File('r', encoding='utf-8'))
@click.pass_context
def batch(ctx, input_file):
    """Batch search from a file (one query per line)"""
    headless = ctx.obj['headless']
    output = ctx.obj['output']

    queries = [line.strip() for line in input_file if line.strip()]

    if not queries:
        click.echo("No queries found in input file")
        return

    async def run_batch():
        searcher = CNKISearcher(headless=headless, output_file=output)
        results = await searcher.search_multiple(queries)

        found = sum(1 for r in results if r.get('bibtex'))
        click.echo(f"\nCompleted: {len(queries)} queries, {found} citations found")
        click.echo(f"Results saved to: {output}")

    asyncio.run(run_batch())


@cli.command()
@click.argument('input_file', type=click.File('r', encoding='utf-8'))
@click.option('--output', '-o', default='citations.bib', help='Output BibTeX file')
@click.pass_context
def export(ctx, input_file, output):
    """Export JSON citations to BibTeX format"""
    storage = JSONStorage(input_file.name)
    data = storage.load()

    bibtex_entries = [item.get('bibtex', '') for item in data if item.get('bibtex')]

    with open(output, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(bibtex_entries))

    click.echo(f"Exported {len(bibtex_entries)} entries to {output}")


@cli.command()
@click.argument('expressions', nargs=-1, required=True)
@click.option('--articles', '-n', default=5, help='Number of articles per expression (default: 5)')
@click.option('--pool-size', '-p', default=7, help='Concurrent pool size (default: 7)')
@click.option('--output', '-o', default='advanced_search_results.yaml', help='Output YAML file')
@click.pass_context
def adv(ctx, expressions, articles, pool_size, output):
    """Advanced Search - Execute professional search expressions

    \b
    Examples:
        # Single expression
        python main.py adv "TI='人工智能' AND KY='深度学习'"

        # Multiple expressions
        python main.py adv "TI='人工智能'" "TI='机器学习'" "TI='深度学习'"

        # With year range
        python main.py adv "TI='人工智能' AND (YE>=2020 AND YE<=2024)"

        # More articles per expression
        python main.py adv "TI='大数据'" --articles 10

    \b
    Field Codes:
        TI = 标题 (Title)
        KY = 关键词 (Keywords)
        AU = 作者 (Author)
        SU = 主题 (Subject)
        YE = 年份 (Year)
        AB = 摘要 (Abstract)

    \b
    Operators:
        AND, OR, NOT
        >=, <= (for year ranges)
    """
    headless = ctx.obj.get('headless', True)

    async def run_advanced_search():
        results = []

        async with AdvancedSearchScraper(
            headless=headless,
            pool_size=pool_size,
            articles_per_expression=articles,
            output_file=output
        ) as scraper:
            results = await scraper.execute_multiple_expressions(list(expressions))

        # 统计结果
        total_expressions = len(results)
        total_articles = sum(r.get('scraped_count', 0) for r in results)
        success_count = sum(1 for r in results if not r.get('error'))
        error_count = total_expressions - success_count

        # 保存到YAML
        scraper.storage.save_search_results(
            results,
            success_count=success_count,
            error_count=error_count
        )

        # 显示结果摘要
        click.echo(f"\n{'='*60}")
        click.echo(f"高级搜索完成!")
        click.echo(f"{'='*60}")
        click.echo(f"搜索表达式数量: {total_expressions}")
        click.echo(f"成功爬取文章: {total_articles}")
        click.echo(f"成功/失败: {success_count}/{error_count}")
        click.echo(f"结果已保存到: {output}")
        click.echo(f"\n各表达式结果:")
        for i, result in enumerate(results, 1):
            expr = result.get('expression', 'N/A')[:40]
            total = result.get('total_found', 0)
            scraped = result.get('scraped_count', 0)
            error = result.get('error', '')
            status = "✓" if not error else "✗"
            click.echo(f"  {i}. [{status}] {expr}... (找到:{total}, 爬取:{scraped})")
            if error:
                click.echo(f"      错误: {error}")

    asyncio.run(run_advanced_search())


if __name__ == '__main__':
    cli()
