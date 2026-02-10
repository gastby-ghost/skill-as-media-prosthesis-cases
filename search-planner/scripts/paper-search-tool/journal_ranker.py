#!/usr/bin/env python3
"""
期刊分区信息查询模块
支持 JCR 分区和中科院分区查询
"""
import csv
import os
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from functools import lru_cache


@dataclass
class JCRInfo:
    """JCR 分区信息"""
    journal: str
    issn: str = ""
    eissn: str = ""
    category: str = ""
    impact_factor: float = 0.0
    quartile: str = ""
    rank: str = ""

    def to_dict(self) -> dict:
        return {
            "journal": self.journal,
            "issn": self.issn,
            "eissn": self.eissn,
            "category": self.category,
            "impact_factor": self.impact_factor,
            "quartile": self.quartile,
            "rank": self.rank
        }


@dataclass
class CASInfo:
    """中科院分区信息"""
    journal: str
    year: str
    issn: str = ""
    is_review: bool = False
    is_oa: bool = False
    database: str = ""  # SCIE/SSCI/ESCI/AHCI
    main_category: str = ""  # 大类
    main_zone: str = ""  # 大类分区 (1-4)
    is_top: bool = False
    sub_categories: List[Tuple[str, str]] = None  # [(小类名, 分区), ...]

    def __post_init__(self):
        if self.sub_categories is None:
            self.sub_categories = []

    def to_dict(self) -> dict:
        return {
            "journal": self.journal,
            "year": self.year,
            "issn": self.issn,
            "is_review": self.is_review,
            "is_oa": self.is_oa,
            "database": self.database,
            "main_category": self.main_category,
            "main_zone": self.main_zone,
            "is_top": self.is_top,
            "sub_categories": [{"category": cat, "zone": zone} for cat, zone in self.sub_categories]
        }


class JournalRanker:
    """期刊分区信息查询器"""

    def __init__(self, data_dir: Optional[str] = None):
        """
        初始化期刊分区查询器

        :param data_dir: ShowJCR 数据目录路径
        """
        if data_dir is None:
            # 默认路径：scripts/ShowJCR/中科院分区表及JCR原始数据文件/
            current_dir = os.path.dirname(os.path.abspath(__file__))
            data_dir = os.path.join(
                current_dir,
                "ShowJCR",
                "中科院分区表及JCR原始数据文件"
            )

        self.data_dir = data_dir
        self._jcr_data: Dict[str, JCRInfo] = {}
        self._cas_data: Dict[str, CASInfo] = {}

        # 自动加载最新数据（已禁用：数据文件不存在）
        # self.load_jcr_data(year="2024")
        # self.load_cas_data(year="2025")

    def _normalize_journal_name(self, journal: str) -> str:
        """标准化期刊名称（用于匹配）"""
        return journal.strip().upper()

    def load_jcr_data(self, year: str = "2024") -> int:
        """
        加载 JCR 分区数据

        :param year: 年份 (2022-2024)
        :return: 加载的记录数
        """
        filename = os.path.join(self.data_dir, f"JCR{year}-UTF8.csv")
        if not os.path.exists(filename):
            print(f"    警告: JCR{year} 数据文件不存在: {filename}")
            return 0

        count = 0
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                journal = row.get('Journal', '')
                if not journal:
                    continue

                # 解析影响因子
                if_str = row.get(f'IF({year})', '0')
                try:
                    impact_factor = float(if_str) if if_str else 0.0
                except ValueError:
                    impact_factor = 0.0

                info = JCRInfo(
                    journal=journal,
                    issn=row.get('ISSN', ''),
                    eissn=row.get('eISSN', ''),
                    category=row.get('Category', ''),
                    impact_factor=impact_factor,
                    quartile=row.get(f'IF Quartile({year})', ''),
                    rank=row.get(f'IF Rank({year})', '')
                )

                key = self._normalize_journal_name(journal)
                self._jcr_data[key] = info
                count += 1

        print(f"    已加载 JCR{year} 数据: {count} 条记录")
        return count

    def load_cas_data(self, year: str = "2025") -> int:
        """
        加载中科院分区数据

        :param year: 年份 (2022-2025)
        :return: 加载的记录数
        """
        filename = os.path.join(self.data_dir, f"FQBJCR{year}-UTF8.csv")
        if not os.path.exists(filename):
            print(f"    警告: 中科院分区{year} 数据文件不存在: {filename}")
            return 0

        count = 0
        with open(filename, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                journal = row.get('Journal', '')
                if not journal:
                    continue

                # 解析小类分区信息
                sub_categories = []
                for i in range(1, 7):
                    cat_key = f'小类{i}'
                    zone_key = f'小类{i}分区'
                    category = row.get(cat_key, '').strip()
                    zone = row.get(zone_key, '').strip()
                    if category and zone:
                        # 提取分区数字 (如 "3 [168/436]" -> "3")
                        zone_num = zone.split()[0] if zone else ""
                        sub_categories.append((category, zone_num))

                # 解析大类分区 (如 "3 [168/495]" -> "3")
                main_zone_raw = row.get('大类分区', '')
                main_zone = main_zone_raw.split()[0] if main_zone_raw else ''

                info = CASInfo(
                    journal=journal,
                    year=row.get('年份', year),
                    issn=row.get('ISSN/EISSN', ''),
                    is_review=row.get('Review', '') == '是',
                    is_oa=row.get('Open Access', '') == '是',
                    database=row.get('Web of Science', ''),
                    main_category=row.get('大类', ''),
                    main_zone=main_zone,
                    is_top=row.get('Top', '') == '是',
                    sub_categories=sub_categories
                )

                key = self._normalize_journal_name(journal)
                self._cas_data[key] = info
                count += 1

        print(f"    已加载中科院分区{year} 数据: {count} 条记录")
        return count

    @lru_cache(maxsize=1024)
    def get_jcr_info(self, journal: str) -> Optional[JCRInfo]:
        """
        查询期刊的 JCR 分区信息

        :param journal: 期刊名称
        :return: JCRInfo 对象，如果未找到则返回 None
        """
        key = self._normalize_journal_name(journal)
        return self._jcr_data.get(key)

    @lru_cache(maxsize=1024)
    def get_cas_info(self, journal: str) -> Optional[CASInfo]:
        """
        查询期刊的中科院分区信息

        :param journal: 期刊名称
        :return: CASInfo 对象，如果未找到则返回 None
        """
        key = self._normalize_journal_name(journal)
        return self._cas_data.get(key)

    def get_journal_info(self, journal: str) -> dict:
        """
        获取期刊的完整分区信息（JCR + 中科院）

        :param journal: 期刊名称
        :return: 包含 JCR 和中科院信息的字典
        """
        return {
            "journal": journal,
            "jcr": self.get_jcr_info(journal).to_dict() if self.get_jcr_info(journal) else None,
            "cas": self.get_cas_info(journal).to_dict() if self.get_cas_info(journal) else None
        }


# 便捷函数
_ranker_instance: Optional[JournalRanker] = None


def get_ranker(data_dir: Optional[str] = None) -> JournalRanker:
    """获取单例 JournalRanker 实例"""
    global _ranker_instance
    if _ranker_instance is None:
        _ranker_instance = JournalRanker(data_dir)
    return _ranker_instance


def get_journal_ranking(journal: str, data_dir: Optional[str] = None) -> dict:
    """
    查询期刊分区信息的便捷函数

    :param journal: 期刊名称
    :param data_dir: ShowJCR 数据目录路径
    :return: 包含 JCR 和中科院信息的字典
    """
    ranker = get_ranker(data_dir)
    return ranker.get_journal_info(journal)


if __name__ == '__main__':
    # 测试代码
    import sys

    if len(sys.argv) < 2:
        print("用法: python journal_ranker.py <期刊名称>")
        print("示例: python journal_ranker.py 'Nature'")
        print("示例: python journal_ranker.py 'Nature Reviews Physics'")
        sys.exit(1)

    journal_name = ' '.join(sys.argv[1:])
    print(f"查询期刊分区信息: {journal_name}\n")

    info = get_journal_ranking(journal_name)

    print("=== JCR 分区信息 ===")
    if info['jcr']:
        jcr = info['jcr']
        print(f"期刊: {jcr['journal']}")
        print(f"ISSN: {jcr['issn']}")
        print(f"类别: {jcr['category']}")
        print(f"影响因子: {jcr['impact_factor']}")
        print(f"分区: {jcr['quartile']}")
        print(f"排名: {jcr['rank']}")
    else:
        print("未找到 JCR 信息")

    print("\n=== 中科院分区信息 ===")
    if info['cas']:
        cas = info['cas']
        print(f"期刊: {cas['journal']}")
        print(f"年份: {cas['year']}")
        print(f"ISSN: {cas['issn']}")
        print(f"数据库: {cas['database']}")
        print(f"大类: {cas['main_category']}")
        print(f"大类分区: {cas['main_zone']}区")
        print(f"Top期刊: {'是' if cas['is_top'] else '否'}")
        print(f"综述期刊: {'是' if cas['is_review'] else '否'}")
        print(f"开放获取: {'是' if cas['is_oa'] else '否'}")
        if cas['sub_categories']:
            print("小类分区:")
            for sub in cas['sub_categories']:
                print(f"  - {sub['category']}: {sub['zone']}区")
    else:
        print("未找到中科院分区信息")
