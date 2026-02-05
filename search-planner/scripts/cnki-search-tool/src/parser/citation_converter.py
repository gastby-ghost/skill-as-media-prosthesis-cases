import re
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from src.utils.logger import get_logger

logger = get_logger()

@dataclass
class BibTeXEntry:
    """BibTeX entry data class"""
    entry_type: str = "article"
    citation_key: str = ""
    title: str = ""
    author: str = ""
    journal: str = ""
    year: str = ""
    volume: str = ""
    number: str = ""
    pages: str = ""
    doi: str = ""
    url: str = ""
    publisher: str = ""
    note: str = ""

    def to_bibtex(self) -> str:
        """Convert to BibTeX format"""
        lines = [f"@{self.entry_type}{{{self.citation_key},"]

        if self.title:
            lines.append(f'  title = {{{self.title}}},')
        if self.author:
            lines.append(f'  author = {{{self.author}}},')
        if self.journal:
            lines.append(f'  journal = {{{self.journal}}},')
        if self.year:
            lines.append(f'  year = {{{self.year}}},')
        if self.volume:
            lines.append(f'  volume = {{{self.volume}}},')
        if self.number:
            lines.append(f'  number = {{{self.number}}},')
        if self.pages:
            lines.append(f'  pages = {{{self.pages}}},')
        if self.doi:
            lines.append(f'  doi = {{{self.doi}}},')
        if self.url:
            lines.append(f'  url = {{{self.url}}},')
        if self.publisher:
            lines.append(f'  publisher = {{{self.publisher}}},')
        if self.note:
            lines.append(f'  note = {{{self.note}}},')

        lines.append("}")
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.entry_type,
            "citation_key": self.citation_key,
            "title": self.title,
            "author": self.author,
            "journal": self.journal,
            "year": self.year,
            "volume": self.volume,
            "number": self.number,
            "pages": self.pages,
            "doi": self.doi,
            "url": self.url,
            "publisher": self.publisher,
            "note": self.note,
        }


class CitationConverter:
    """Convert GB/T 7714-2015 citations to BibTeX format"""

    def __init__(self, base_citation_key: str = ""):
        self.base_citation_key = base_citation_key

    def create_bibtex_from_metadata(
        self,
        title: str = "",
        authors: List[str] = None,
        journal: str = "",
        year: str = "",
        volume: str = "",
        number: str = "",
        pages: str = "",
        doi: str = "",
        url: str = ""
    ) -> str:
        """
        从元数据直接创建 BibTeX 条目

        Args:
            title: 文章标题
            authors: 作者列表
            journal: 期刊名称
            year: 年份
            volume: 卷号
            number: 期号
            pages: 页码
            doi: DOI
            url: URL

        Returns:
            BibTeX 格式字符串
        """
        if authors is None:
            authors = []

        # 生成 citation key (基于作者和年份)
        citation_key = self._generate_citation_key(authors, year)

        # 转换作者格式 (中文作者保持原样，或可添加拼音转换)
        author_str = " and ".join(authors) if authors else ""

        # 创建 BibTeX 条目
        entry = BibTeXEntry(
            entry_type="article",
            citation_key=citation_key,
            title=title,
            author=author_str,
            journal=journal,
            year=year,
            volume=volume,
            number=number,
            pages=pages,
            doi=doi,
            url=url
        )

        return entry.to_bibtex()

    def _generate_citation_key(self, authors: List[str], year: str) -> str:
        """
        生成 BibTeX citation key

        Args:
            authors: 作者列表
            year: 年份

        Returns:
            citation key (如: cnki2025, cnki2025a, zhang2024)
        """
        if not authors:
            return f"cnki{year}" if year else "cnki"

        # 取第一作者姓名
        first_author = authors[0].strip()

        # 尝试从作者名中提取拼音部分（如果有）
        # 检查是否包含英文字母（拼音）
        pinyin_match = re.search(r'[a-zA-Z]+', first_author)
        if pinyin_match:
            # 使用拼音作为基础
            key_base = pinyin_match.group(0).lower()
            # 移除特殊字符，只保留字母数字
            key_base = re.sub(r'[^a-z0-9]', '', key_base)
        else:
            # 如果没有拼音，使用通用格式
            key_base = "cnki"

        # 添加年份
        if year:
            # 如果 key_base 是 "cnki" 且有多个作者，添加序号后缀
            if key_base == "cnki" and len(authors) > 1:
                # 生成基于作者数量的后缀
                suffix = chr(97 + min(len(authors) - 1, 25))  # a, b, c, ...
                return f"{key_base}{year}{suffix}"
            return f"{key_base}{year}"

        # 如果没有年份，添加序号后缀避免重复
        if key_base == "cnki":
            return f"{key_base}_{id(self) % 10000:04d}"
        return key_base

    def convert(self, gbt_text: str) -> Dict[str, Any]:
        """Convert GB/T 7714-2015 citation to BibTeX entry

        Args:
            gbt_text: GB/T 7714-2015 format citation text

        Returns:
            BibTeX entry as dictionary
        """
        try:
            entry = self._parse(gbt_text)
            return entry.to_dict()
        except Exception as e:
            logger.error(f"Failed to parse citation: {e}")
            return {"error": str(gbt_text)}

    def convert_to_bibtex(self, gbt_text: str) -> str:
        """Convert GB/T 7714-2015 citation to BibTeX string

        Args:
            gbt_text: GB/T 7714-2015 format citation text

        Returns:
            BibTeX formatted string
        """
        try:
            entry = self._parse(gbt_text)
            return entry.to_bibtex()
        except Exception as e:
            logger.error(f"Failed to convert citation: {e}")
            return f"% Error parsing: {gbt_text}"

    def _parse(self, gbt_text: str) -> BibTeXEntry:
        """Parse GB/T 7714-2015 citation text"""
        # Clean up the text
        text = gbt_text.strip().rstrip('.')

        # Extract citation number for key
        citation_match = re.match(r'\[(\d+)\]', text)
        citation_num = citation_match.group(1) if citation_match else "1"

        # 初始化 entry，使用占位符 key（稍后会更新）
        entry = BibTeXEntry(citation_key=f"cnki{citation_num}")

        # Extract authors
        author_match = re.match(r'\[?\d+\]?(.+?)\.', text)
        if author_match:
            author_text = author_match.group(1).strip()
            # Convert Chinese separators to "and"
            author_text = author_text.replace(';', ' and ')
            author_text = author_text.replace('，', ' and ')
            entry.author = author_text

        # Extract title - pattern: after author, ends with [J or [OL or [J/OL]
        title_match = re.search(r'\.(.+?)\[(?:J|OL|J\/OL)\]', text)
        if title_match:
            entry.title = title_match.group(1).strip()

        # Extract journal - pattern: after [J], extract journal and metadata
        # Format: 期刊名,年,卷(期):页码 或 期刊名,年,(期):页码
        journal_match = re.search(r'\[(?:J|OL|J\/OL)\]\.([^,]+),(\d{4})', text)
        if journal_match:
            entry.journal = journal_match.group(1).strip()
            entry.year = journal_match.group(2)

        # Extract year if not already extracted (look for ,YYYY pattern)
        if not entry.year:
            year_match = re.search(r',(\d{4})', text)
            if year_match:
                entry.year = year_match.group(1)

        # Extract volume, issue, and pages
        # Pattern 1: 期刊,年,卷(期):页码  e.g., 新闻大学,2015,23(4):100-105
        # Pattern 2: 期刊,年,(期):页码  e.g., 新闻大学,2015,(01):100-105
        # Pattern 3: 期刊,年,卷,期:页码  e.g., 新闻大学,2015,23,4:100-105

        # Try pattern: ,年份,卷(期):页码
        vol_issue_match = re.search(rf',{entry.year},(\d+)\((\d+)\):(\d+)-(\d+)' if entry.year else r',(\d+)\((\d+)\):(\d+)-(\d+)', text)
        if vol_issue_match:
            if entry.year:
                entry.volume = vol_issue_match.group(1)
                entry.number = vol_issue_match.group(2)
                entry.pages = f"{vol_issue_match.group(3)}--{vol_issue_match.group(4)}"
            else:
                entry.volume = vol_issue_match.group(1)
                entry.number = vol_issue_match.group(2)
                entry.pages = f"{vol_issue_match.group(3)}--{vol_issue_match.group(4)}"

        # Try pattern: ,年份,(期):页码  e.g., ,2015,(01):100-105
        if not entry.pages:
            issue_only_match = re.search(rf',{entry.year},\((\d+)\):(\d+)-(\d+)' if entry.year else r',\((\d+)\):(\d+)-(\d+)', text)
            if issue_only_match:
                if entry.year:
                    entry.number = issue_only_match.group(1)
                    entry.pages = f"{issue_only_match.group(2)}--{issue_only_match.group(3)}"
                else:
                    entry.number = issue_only_match.group(1)
                    entry.pages = f"{issue_only_match.group(2)}--{issue_only_match.group(3)}"

        # Try pattern: ,年份,卷,期:页码  e.g., ,2015,23,4:100-105
        if not entry.pages:
            vol_num_match = re.search(rf',{entry.year},(\d+),(\d+):(\d+)-(\d+)' if entry.year else r',(\d+),(\d+):(\d+)-(\d+)', text)
            if vol_num_match:
                if entry.year:
                    entry.volume = vol_num_match.group(1)
                    entry.number = vol_num_match.group(2)
                    entry.pages = f"{vol_num_match.group(3)}--{vol_num_match.group(4)}"
                else:
                    entry.volume = vol_num_match.group(1)
                    entry.number = vol_num_match.group(2)
                    entry.pages = f"{vol_num_match.group(3)}--{vol_num_match.group(4)}"

        # Final fallback: just look for pages after colon
        if not entry.pages:
            pages_match = re.search(r':(\d+)-(\d+)', text)
            if pages_match:
                entry.pages = f"{pages_match.group(1)}--{pages_match.group(2)}"

        # Extract DOI
        doi_match = re.search(r'(10\.\d{4,}/[^\s]+)', text)
        if doi_match:
            entry.doi = doi_match.group(1)

        # Extract URL
        url_match = re.search(r'(https?://[^\s]+)', text)
        if url_match:
            entry.url = url_match.group(1)

        # 更新 citation key：基于作者和年份生成
        if entry.author:
            # 解析作者列表
            authors_list = [a.strip() for a in entry.author.split(' and ')]
            # 生成更好的 citation key
            entry.citation_key = self._generate_citation_key(authors_list, entry.year)

        return entry
