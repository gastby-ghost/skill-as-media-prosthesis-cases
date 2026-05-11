#!/usr/bin/env python3
"""Generate an interactive HTML downloader page from merged-papers.yaml."""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from pathlib import Path
from typing import Any

import yaml

from shared.models.paper import PaperMetadata
from shared.services.paper_download_html import (
    ColumnDef,
    FilterDef,
    PaperEntry,
    StatDef,
    WorkbenchConfig,
    generate_paper_workbench,
)


# ── YAML 数据加载 ───────────────────────────────────────────

def load_papers(path: Path) -> list[dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or []

    if isinstance(data, list):
        return [item for item in data if isinstance(item, dict)]
    if isinstance(data, dict) and isinstance(data.get("papers"), list):
        return [item for item in data["papers"] if isinstance(item, dict)]
    return []


def get_field(entry: dict[str, Any], key: str, default: str = "") -> str:
    detail = entry.get("detail", {}) if isinstance(entry.get("detail"), dict) else {}
    value = entry.get(key)
    if value in (None, ""):
        value = detail.get(key, default)
    return str(value or default)


def build_pdf_url(url: str) -> str:
    if not url:
        return ""
    if "semanticscholar.org/paper/" in url and "format=pdf" not in url:
        return url + ("&format=pdf" if "?" in url else "?format=pdf")
    return url


def truncate(text: str, limit: int = 200) -> str:
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    return text[: limit - 3] + "..."


def paper_uid(title: str, url: str) -> str:
    content = f"{title}|{url}"
    return hashlib.md5(content.encode("utf-8")).hexdigest()[:12]


# ── Materials 状态扫描 ──────────────────────────────────────

def _normalize_title_for_match(title: str) -> str:
    title = (title or "").strip().lower()
    title = re.sub(r"[^\w\s]", "", title, flags=re.UNICODE)
    return " ".join(title.split())


def _extract_doi_from_md(content: str) -> str | None:
    m = re.search(r"\*\*DOI\*\*:\s*(.+)$", content, re.MULTILINE)
    if m:
        doi = m.group(1).strip()
        if doi and doi.lower() not in ("", "无", "none", "n/a"):
            return doi.lower()
    return None


def _registry_to_status(registry: dict, materials_dir: Path) -> dict[str, dict[str, Any]]:
    """从入库注册表构建 materials 状态映射（替代文件系统扫描）。"""
    status_map: dict[str, dict[str, Any]] = {}
    for paper in registry.get("papers", []):
        bibkey = paper.get("bibkey", "")
        status_entry = {
            "bibkey": bibkey,
            "materials_path": f"materials/{bibkey}",
            "has_content": paper.get("has_content_md", False),
            "has_pdf": paper.get("has_pdf", False),
            "has_metadata": True,
        }
        # Map by title
        title = paper.get("title", "")
        if title:
            normalized = _normalize_title_for_match(title)
            if normalized and normalized not in status_map:
                status_map[normalized] = status_entry
        # Map by DOI
        doi = paper.get("doi", "")
        if doi:
            doi_key = f"doi:{doi.strip().lower()}"
            if doi_key not in status_map:
                status_map[doi_key] = status_entry
    return status_map


def build_materials_status(materials_dir: Path) -> dict[str, dict[str, Any]]:
    """Build materials status map. Tries ingestion registry first, falls back to filesystem scan."""
    # 优先从入库注册表读取
    registry_path = materials_dir.parent / "planning" / "ingestion-registry.json"
    if registry_path.exists():
        try:
            registry = json.loads(registry_path.read_text(encoding="utf-8"))
            if registry.get("papers"):
                return _registry_to_status(registry, materials_dir)
        except Exception:
            pass

    # 回退：文件系统扫描
    status_map: dict[str, dict[str, Any]] = {}
    if not materials_dir.exists():
        return status_map

    for md_path in sorted(materials_dir.glob("*/metadata.md")):
        bibkey = md_path.parent.name
        paper_dir = md_path.parent

        try:
            content = md_path.read_text(encoding="utf-8")
        except Exception:
            continue

        m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        if not m:
            continue
        title = m.group(1).strip()
        normalized = _normalize_title_for_match(title)
        if not normalized:
            continue

        status_entry = {
            "bibkey": bibkey,
            "materials_path": str(paper_dir.relative_to(materials_dir.parent)),
            "has_content": (paper_dir / "content.md").exists(),
            "has_pdf": any(paper_dir.glob("*.pdf")),
            "has_metadata": True,
        }

        if normalized not in status_map:
            status_map[normalized] = status_entry

        doi = _extract_doi_from_md(content)
        if doi:
            doi_key = f"doi:{doi}"
            if doi_key not in status_map:
                status_map[doi_key] = status_entry

    return status_map


# ── 材料列渲染器 (页面特有) ─────────────────────────────────

def _render_materials_cell(entry: PaperEntry) -> str:
    """渲染 Materials 状态列。"""
    mat_code = entry.extra.get("_mat_code", "missing")
    bibkey = html.escape(str(entry.extra.get("mat_bibkey", "")))
    relpath = html.escape(str(entry.extra.get("mat_relpath", "")))

    if mat_code == "processed":
        return (
            f'<a href="../materials/{bibkey}/content.md" class="mat-badge mat-processed" '
            f'title="{relpath}">已整理</a>'
        )
    elif mat_code == "pdf-only":
        return (
            f'<a href="../materials/{bibkey}/" class="mat-badge mat-pdf-only" '
            f'title="仅有 PDF">仅PDF</a>'
        )
    elif mat_code == "initialized":
        return '<span class="mat-badge mat-initialized">已入库</span>'
    else:
        return '<span class="mat-badge mat-missing">未入库</span>'


# ── 数据规范化 ──────────────────────────────────────────────

def normalize_papers(
    entries: list[dict[str, Any]],
    materials_status: dict[str, dict[str, Any]] | None = None,
) -> tuple[list[PaperEntry], dict[str, int]]:
    """将 YAML 条目转换为 PaperEntry 列表，返回统计信息。"""
    papers: list[PaperEntry] = []
    initialized_count = 0
    processed_bibkeys: set[str] = set()

    for index, entry in enumerate(entries, start=1):
        title = get_field(entry, "title", "未命名论文")
        journal = get_field(entry, "journal", "未知期刊")
        grade = get_field(entry, "grade", "未评估")
        url = get_field(entry, "url")
        year = get_field(entry, "year")
        abstract = get_field(entry, "abstract")
        doi = (entry.get("doi") or entry.get("detail", {}).get("doi", "") if isinstance(entry.get("detail"), dict) else "")

        uid = entry.get("_uid") or paper_uid(title, url)

        lifecycle = entry.get("lifecycle") or {}
        initialized = bool(lifecycle.get("initialized", False))
        materials_path = lifecycle.get("materials_path", "")
        if initialized:
            initialized_count += 1

        # Materials 状态匹配
        mat_status = None
        if materials_status:
            normalized = _normalize_title_for_match(title)
            mat_status = materials_status.get(normalized)
            if mat_status is None:
                doi_clean = (doi or "").strip().lower()
                if doi_clean:
                    mat_status = materials_status.get(f"doi:{doi_clean}")

        mat_code = "missing"
        mat_bibkey = ""
        mat_relpath = ""
        if mat_status:
            if mat_status.get("has_content"):
                mat_code = "processed"
                mat_bibkey = mat_status.get("bibkey", "")
                mat_relpath = mat_status.get("materials_path", "")
                if mat_bibkey:
                    processed_bibkeys.add(mat_bibkey)
            elif mat_status.get("has_pdf"):
                mat_code = "pdf-only"
                mat_bibkey = mat_status.get("bibkey", "")
                mat_relpath = mat_status.get("materials_path", "")
        elif initialized:
            mat_code = "initialized"

        paper = PaperMetadata(
            index=index,
            title=title,
            authors=[],
            year=year,
            journal=journal,
            abstract=truncate(abstract, 220),
            url=build_pdf_url(url),
            grade=grade or "未评估",
            doi=doi if doi else None,
        )

        papers.append(PaperEntry(
            uid=uid,
            paper=paper,
            extra={
                "_idx": index,
                "_mat_code": mat_code,
                "mat_bibkey": mat_bibkey,
                "mat_relpath": mat_relpath,
                "initialized": initialized,
                "materials_path": materials_path,
            },
        ))

    stats = {
        "total": len(papers),
        "initialized": initialized_count,
        "pending": len(papers) - initialized_count,
        "processed": len(processed_bibkeys),
    }
    return papers, stats


# ── 入口 ────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="从 merged-papers.yaml 生成下载 HTML 页面")
    parser.add_argument("-i", "--input", required=True, help="输入 YAML 文件路径")
    parser.add_argument("-o", "--output", help="输出 HTML 文件路径，默认与输入同目录同名加 -download.html")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve() if args.output else input_path.with_name(f"{input_path.stem}-download.html")

    if not input_path.exists():
        print(f"错误: 输入文件不存在: {input_path}")
        return 1

    materials_dir = input_path.parent.parent / "materials"
    entries, stats = normalize_papers(
        load_papers(input_path),
        materials_status=build_materials_status(materials_dir),
    )

    config = WorkbenchConfig(
        title="论文下载助手",
        subtitle=str(input_path),
        theme="purple",
        columns=[
            ColumnDef(header="序号", width="4%", render="index"),
            ColumnDef(header="标题", width="35%", render="title"),
            ColumnDef(header="期刊", width="14%", render=lambda e: html.escape(e.paper.journal)),
            ColumnDef(header="年份", width="7%", render="year"),
            ColumnDef(header="等级", width="7%", render="grade_badge"),
            ColumnDef(header="Materials", width="11%", render=_render_materials_cell),
        ],
        stats=[
            StatDef(label="总论文数", value=str(stats["total"])),
            StatDef(label="已入库", value=str(stats["initialized"]),
                     style="background: linear-gradient(135deg, #339af0 0%, #1c7ed6 100%)"),
            StatDef(label="待入库", value=str(stats["pending"]),
                     style="background: linear-gradient(135deg, #ff6b6b 0%, #e03131 100%)"),
            StatDef(label="已整理", value=str(stats["processed"]),
                     style="background: linear-gradient(135deg, #51cf66 0%, #2b8a3e 100%)"),
        ],
        filters=[
            FilterDef(id="grade-filter", label="等级", options=[
                ("全部", "全部"), ("P0", "P0"), ("P1", "P1"), ("P2", "P2"), ("P3", "P3"), ("未评估", "未评估"),
            ]),
            FilterDef(id="mat-filter", label="入库状态", options=[
                ("全部", "全部"), ("processed", "已整理"), ("pdf-only", "仅PDF"),
                ("initialized", "已入库"), ("missing", "未入库"),
            ]),
        ],
        init_filter=("mat-filter", "missing"),
    )

    generate_paper_workbench(entries, config, output_path)

    print(f"输入文件: {input_path}")
    print(f"输出文件: {output_path}")
    print(f"总论文数: {len(entries)}")
    print(f"已整理(唯一): {stats['processed']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
