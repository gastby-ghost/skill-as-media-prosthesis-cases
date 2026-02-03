import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger()


class JSONStorage:
    """JSON-based storage for citation results"""

    def __init__(self, filepath: str = "citations.json"):
        self.filepath = filepath
        self.data: List[Dict[str, Any]] = []

    def save(self, data: List[Dict[str, Any]], append: bool = True):
        """Save data to JSON file

        Args:
            data: List of citation records
            append: If True, append to existing data; if False, replace
        """
        if append and os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    existing = json.load(f)
                    if isinstance(existing, list):
                        self.data = existing
            except Exception as e:
                logger.warning(f"Could not load existing data: {e}")

        self.data.extend(data)

        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(data)} citations to {self.filepath}")
        except Exception as e:
            logger.error(f"Failed to save: {e}")
            raise

    def load(self) -> List[Dict[str, Any]]:
        """Load data from JSON file

        Returns:
            List of citation records
        """
        if not os.path.exists(self.filepath):
            logger.warning(f"File not found: {self.filepath}")
            return []

        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    self.data = data
                    return data
                else:
                    logger.warning(f"Invalid JSON format in {self.filepath}")
                    return []
        except Exception as e:
            logger.error(f"Failed to load: {e}")
            return []

    def append(self, citation: Dict[str, Any]):
        """Append a single citation to storage

        Args:
            citation: Citation record to append
        """
        self.save([citation], append=True)

    def get_by_title(self, title: str) -> Optional[Dict[str, Any]]:
        """Find citation by title

        Args:
            title: Title to search for

        Returns:
            Citation record or None
        """
        for item in self.data:
            if item.get("title", "").lower() == title.lower():
                return item
        return None

    def export_bibtex(self, output_path: str = "citations.bib"):
        """Export all citations as BibTeX file

        Args:
            output_path: Path for output BibTeX file
        """
        bibtex_entries = []
        for item in self.data:
            if "bibtex" in item:
                bibtex_entries.append(item["bibtex"])

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("\n\n".join(bibtex_entries))

        logger.info(f"Exported {len(bibtex_entries)} BibTeX entries to {output_path}")
