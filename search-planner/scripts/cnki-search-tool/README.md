# CNKI Citation Converter

Search CNKI for articles, convert citations from GB/T 7714-2015 format to BibTeX, and execute advanced professional search expressions.

## Features

- **Simple Search**: Search by article title and extract citation
- **Advanced Search**: Execute professional search expressions (TI, KY, AU, etc.)
- **Batch Processing**: Search multiple queries at once
- **Citation Export**: Convert GB/T 7714-2015 to BibTeX format
- **Concurrent Scraping**: Fast article detail extraction with connection pooling

## Installation

```bash
pip install -r requirements.txt
playwright install
```

## Usage

### Simple Search

Search for a single article by title:

```bash
python main.py search "论文标题"
python main.py search "新质生产力赋能乡村文化振兴"
```

### Advanced Search

Execute professional search expressions to find and extract article details:

```bash
# Single expression
python main.py adv "TI='人工智能' AND KY='深度学习'"

# Multiple expressions
python main.py adv "TI='人工智能'" "TI='机器学习'" "TI='深度学习'"

# With year range
python main.py adv "TI='人工智能' AND (YE>=2020 AND YE<=2024)"

# More articles per expression
python main.py adv "TI='大数据'" --articles 10

# With custom pool size (higher concurrency)
python main.py adv "TI='云计算'" --pool-size 10 --no-headless
```

**Field Codes:**
- `TI` = 标题 (Title)
- `KY` = 关键词 (Keywords)
- `AU` = 作者 (Author)
- `SU` = 主题 (Subject)
- `YE` = 年份 (Year)
- `AB` = 摘要 (Abstract)

**Operators:** `AND`, `OR`, `NOT`, `>=`, `<=`

**Advanced Search Options:**
- `-n, --articles INTEGER`: Number of articles per expression (default: 5)
- `-p, --pool-size INTEGER`: Concurrent pool size (default: 5)
- `-o, --output TEXT`: Output YAML file (default: `advanced_search_results.yaml`)

### Batch Search

Search multiple queries from a file:

```bash
python main.py batch queries.txt
```

Where `queries.txt` contains one query per line.

### Export to BibTeX

Export JSON citations to BibTeX format:

```bash
python main.py export citations.json -o output.bib
```

## Output Formats

### Simple Search (JSON)

```json
{
  "query": "search query",
  "title": "article title",
  "url": "article URL",
  "authors": ["author1", "author2"],
  "journal": "journal name",
  "year": "2024",
  "gbt7714": "[1]Author.Title[J/OL].Journal,1-10[2024-01-01].doi",
  "bibtex": "@article{...}",
  "extracted_at": "2024-01-01T12:00:00"
}
```

### Advanced Search (YAML)

```yaml
search_expressions:
  - expression: "TI='人工智能' AND KY='深度学习'"
    execution_time: "2026-02-02T15:30:00"
    total_found: 127
    scraped_count: 5
    articles:
      - title: "人工智能在深度学习中的应用研究"
        url: "https://kns.cnki.net/kcms2/article/..."
        year: "2024"
        authors: ["张三", "李四"]
        detail:
          abstract: "本文研究了人工智能..."
          keywords: ["人工智能", "深度学习"]
          authors_detail: [...]
          institutions: [...]
          funds: [...]

metadata:
  scraped_at: "2026-02-02T15:35:00"
  total_expressions: 3
  total_articles: 15
  success_count: 15
  error_count: 0
```

## Troubleshooting

### Frequent CAPTCHAs triggered

Reduce concurrent pool size:
```bash
python main.py adv "TI='人工智能'" --pool-size 3
```

### No search results found

Check your search expression syntax:
- Use single quotes for string values: `TI='人工智能'`
- Use proper operators: `AND`, `OR`, `NOT`
- Check year range format: `(YE>=2020 AND YE<=2024)`

### Network timeouts

The scraper includes automatic retry logic. If issues persist, try running in non-headless mode to see what's happening:
```bash
python main.py adv "TI='人工智能'" --no-headless
```
