import click
import asyncio
from pathlib import Path
from src.scraper.cnki_searcher import CNKISearcher
from src.storage.json_storage import JSONStorage
from src.utils.logger import get_logger
from src.cli.pdf_batch import pdf_batch
from src.cli.fix_yaml import fix_yaml

logger = get_logger()


@click.group()
@click.option('--headless/--no-headless', default=True, help='Run browser in headless mode')
@click.option('--output', '-o', default='citations.json', help='Output JSON file')
@click.pass_context
def cli(ctx, headless, output):
    """CNKI Citation Converter - Search articles and convert citations to BibTeX"""
    ctx.ensure_object(dict)
    ctx.obj['headless'] = headless
    ctx.obj['output'] = output


# Register commands
cli.add_command(pdf_batch)
cli.add_command(fix_yaml)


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


if __name__ == '__main__':
    cli()
