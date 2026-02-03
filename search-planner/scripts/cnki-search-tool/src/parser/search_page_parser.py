import lxml.html
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import re
from src.utils.logger import get_logger

logger = get_logger()

@dataclass
class SearchResult:
    """Search result data class"""
    title: str = ""
    url: str = ""
    authors: List[str] = None
    journal: str = ""
    year: str = ""
    date: str = ""
    citation_url: str = ""

    def __post_init__(self):
        if self.authors is None:
            self.authors = []


class SearchPageParser:
    """Parse CNKI search result pages using XPath"""

    # XPath patterns
    RESULT_TABLE = "//table[@class='result-table-list']"
    FIRST_ROW = f"{RESULT_TABLE}//tr[1]"
    TITLE = f"{FIRST_ROW}//a[contains(@class, 'fz14')]/text()"
    TITLE_HREF = f"{FIRST_ROW}//a[contains(@class, 'fz14')]/@href"
    AUTHORS = f"{FIRST_ROW}//td[@class='author']//a/text()"
    JOURNAL = f"{FIRST_ROW}//td[@class='source']//a/text()"
    JOURNAL_HREF = f"{FIRST_ROW}//td[@class='source']//a/@href"
    DATE = f"{FIRST_ROW}//td[@class='date']/text()"
    CITATION_BUTTON = f"{FIRST_ROW}//a[contains(@class, 'icon-quote')]"

    def __init__(self):
        pass

    def parse_first_result(self, html: str) -> Optional[SearchResult]:
        """Parse the first search result from HTML

        Args:
            html: Raw HTML content of search results page

        Returns:
            SearchResult object or None if no results
        """
        try:
            tree = lxml.html.fromstring(html)

            result = SearchResult()

            # Extract title
            title_elements = tree.xpath(self.TITLE)
            if title_elements:
                result.title = title_elements[0].strip()

            # Extract title URL
            href_elements = tree.xpath(self.TITLE_HREF)
            if href_elements:
                result.url = href_elements[0].strip()

            # Extract authors
            author_elements = tree.xpath(self.AUTHORS)
            if author_elements:
                result.authors = [a.strip() for a in author_elements]

            # Extract journal
            journal_elements = tree.xpath(self.JOURNAL)
            if journal_elements:
                result.journal = journal_elements[0].strip()

            # Extract date
            date_elements = tree.xpath(self.DATE)
            if date_elements:
                result.date = date_elements[0].strip()
                # Extract year from date
                year_match = re.search(r'(\d{4})', result.date)
                if year_match:
                    result.year = year_match.group(1)

            return result if result.title else None

        except Exception as e:
            logger.error(f"Failed to parse search results: {e}")
            return None

    def parse_citation_dialog(self, html: str) -> Optional[str]:
        """Parse citation text from citation dialog HTML

        Args:
            html: Raw HTML content of citation dialog

        Returns:
            GB/T 7714-2015 citation text or None
        """
        try:
            tree = lxml.html.fromstring(html)

            # XPath for GB/T 7714-2015 format citation
            gbt_elements = tree.xpath(
                "//td[contains(text(), 'GB/T 7714-2015 格式引文')]/following-sibling::td[@class='quote-r']/text()"
            )

            if gbt_elements:
                return gbt_elements[0].strip()

            return None

        except Exception as e:
            logger.error(f"Failed to parse citation dialog: {e}")
            return None

    def has_results(self, html: str) -> bool:
        """Check if search results exist"""
        try:
            tree = lxml.html.fromstring(html)

            rows = tree.xpath(f"{self.RESULT_TABLE}//tr")
            return len(rows) > 0

        except Exception:
            return False
